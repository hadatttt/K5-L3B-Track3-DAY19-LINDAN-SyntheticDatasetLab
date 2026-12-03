"""Verifier: trả về (ok, code, detail).

Kiểm theo thứ tự, dừng ở lỗi đầu tiên:
  1. PARSE   output là đúng một object JSON (cho phép bọc trong ```json ... ```),
             không có chữ thừa, không trùng key, không NaN/Infinity.
  2. TYPE    không có số thực (mọi số trong schema là integer; jsonschema coi 2.0 là integer
             nên phải chặn riêng).
  3. SCHEMA  hợp lệ theo JSON schema (additionalProperties=false, pattern, enum...).
  4. TOTAL   total khớp tổng quantity*unit_price của chính các items trong output.
  5. VALUE   từng trường khớp đáp án ẩn (items so như multiset theo sku, không xét thứ tự).

Bước 4-5 là thứ làm verifier không bị lừa bởi JSON "đúng format nhưng sai nội dung".
"""
import json
import re

from jsonschema import Draft202012Validator

FENCE = re.compile(r"^```(?:json)?\s*\n(.*)\n```$", re.S)


class _Reject(Exception):
    pass


def _no_dupes(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise _Reject(f"trùng key: {sorted(k for k in set(keys) if keys.count(k) > 1)}")
    return dict(pairs)


def _bad_const(c):
    raise _Reject(f"hằng số không hợp lệ: {c}")


def parse(output):
    s = (output or "").strip()
    m = FENCE.match(s)
    if m:
        s = m.group(1).strip()
    if not s:
        raise _Reject("output rỗng")
    obj = json.loads(s, object_pairs_hook=_no_dupes, parse_constant=_bad_const)
    if not isinstance(obj, dict):
        raise _Reject(f"cần object, nhận {type(obj).__name__}")
    return obj


def _floats(x, path="$"):
    if isinstance(x, float):
        yield path
    elif isinstance(x, dict):
        for k, v in x.items():
            yield from _floats(v, f"{path}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _floats(v, f"{path}[{i}]")


def _norm_items(items):
    return sorted((i["sku"], i["quantity"], i["unit_price"]) for i in items)


def verify(task, output):
    try:
        obj = parse(output)
    except _Reject as e:
        return False, "PARSE", str(e)
    except json.JSONDecodeError as e:
        return False, "PARSE", f"JSON lỗi: {e.msg} (dòng {e.lineno}, cột {e.colno})"

    floats = list(_floats(obj))
    if floats:
        return False, "TYPE", f"số thực ở {floats[0]}"

    errors = sorted(Draft202012Validator(task["schema"]).iter_errors(obj), key=lambda e: list(e.path))
    if errors:
        e = errors[0]
        where = "$" + "".join(f"[{p}]" if isinstance(p, int) else f".{p}" for p in e.path)
        return False, "SCHEMA", f"{where}: {e.message[:120]}"

    calc = sum(i["quantity"] * i["unit_price"] for i in obj["items"])
    if obj["total"] != calc:
        return False, "TOTAL", f"total={obj['total']} nhưng tổng items={calc}"

    ans = task["answer"]
    for key in ("order_id", "order_date", "payment_method"):
        if obj[key] != ans[key]:
            return False, "VALUE", f"{key}={obj[key]!r}, đúng là {ans[key]!r}"
    if obj["customer"]["phone"] != ans["customer"]["phone"]:
        return False, "VALUE", "customer.phone sai"
    if " ".join(obj["customer"]["name"].split()) != ans["customer"]["name"]:
        return False, "VALUE", f"customer.name={obj['customer']['name']!r}"
    got, want = _norm_items(obj["items"]), _norm_items(ans["items"])
    if got != want:
        extra = {s for s, *_ in got} - {s for s, *_ in want}
        missing = {s for s, *_ in want} - {s for s, *_ in got}
        if extra:
            return False, "VALUE", f"items thừa {sorted(extra)} (món đã huỷ?)"
        if missing:
            return False, "VALUE", f"items thiếu {sorted(missing)}"
        return False, "VALUE", "items sai quantity/unit_price"
    return True, "OK", "khớp schema và đáp án"

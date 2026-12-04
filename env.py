"""Environment: trích xuất đơn hàng từ văn bản tiếng Việt thành JSON theo schema.

Mỗi task sinh từ (seed, level) nên ai cũng tái tạo lại được đúng task đó.
Model nhận một đoạn văn mô tả đơn hàng + JSON schema, phải trả về đúng một object JSON.
Đáp án đúng (answer) được giữ kín để verifier so sánh giá trị, không chỉ kiểm format.

Độ khó:
  level 1: 1-2 món, giá dạng "45.000đ", ngày dd/mm/yyyy
  level 2: 3-4 món, thêm một món đã bị huỷ (bẫy)
  level 3: 4-6 món, món bị huỷ + một món đổi số lượng, giá và số lượng viết bằng chữ,
           ngày viết bằng chữ
  level 4: bẫy giống level 3, nhưng giá tròn chục nghìn (10.000-300.000đ)
  level 5: cấu trúc giống level 2, giá tròn chục nghìn (10.000-300.000đ)
  Level 4-5 thêm sau khi đo: model trích xuất đúng hết, chỉ sai khi cộng nhẩm số lớn,
  nên giảm gánh số học để độ khó rơi vào khoảng giữa. Level 1-3 giữ nguyên từng byte.
"""
import json
import random

LAST = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ", "Ngô"]
MID = ["Văn", "Thị", "Minh", "Thu", "Đức", "Ngọc", "Quang", "Thanh"]
FIRST = ["An", "Bình", "Chi", "Dũng", "Hà", "Khánh", "Linh", "Nam", "Phương", "Tú"]
PRODUCTS = [
    ("SP-101", "áo thun"), ("SP-102", "quần jean"), ("SP-103", "giày thể thao"),
    ("SP-104", "mũ lưỡi trai"), ("SP-105", "balo"), ("SP-106", "tai nghe"),
    ("SP-107", "sạc dự phòng"), ("SP-108", "bình nước"), ("SP-109", "ốp điện thoại"),
    ("SP-110", "chuột không dây"), ("SP-111", "bàn phím"), ("SP-112", "đèn bàn"),
]
PAYMENTS = {"cash": "tiền mặt", "card": "thẻ tín dụng", "bank_transfer": "chuyển khoản"}
NUM_WORDS = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín", "mười"]

SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "additionalProperties": False,
    "required": ["order_id", "customer", "order_date", "payment_method", "items", "total"],
    "properties": {
        "order_id": {"type": "string", "pattern": "^DH-[0-9]{5}$"},
        "customer": {
            "type": "object",
            "additionalProperties": False,
            "required": ["name", "phone"],
            "properties": {
                "name": {"type": "string", "minLength": 1},
                "phone": {"type": "string", "pattern": "^0[0-9]{9}$"},
            },
        },
        "order_date": {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"},
        "payment_method": {"type": "string", "enum": list(PAYMENTS)},
        "items": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["sku", "quantity", "unit_price"],
                "properties": {
                    "sku": {"type": "string", "pattern": "^SP-[0-9]{3}$"},
                    "quantity": {"type": "integer", "minimum": 1},
                    "unit_price": {"type": "integer", "minimum": 0},
                },
            },
        },
        "total": {"type": "integer", "minimum": 0},
    },
}


def fmt_price(p, words):
    if not words:
        return f"{p:,}đ".replace(",", ".")
    m, k = divmod(p, 1_000_000)
    k //= 1000
    if m and k:
        return f"{m} triệu {k} nghìn"
    if m:
        return f"{m} triệu"
    return f"{k} nghìn"


def fmt_qty(q, words):
    return NUM_WORDS[q] if words and q <= 10 else str(q)


BASE_LEVEL = {4: 3, 5: 2}        # level mới -> cấu trúc bẫy của level cũ
ROUND_PRICE = (1, 30, 10000)     # giá 10.000-300.000đ, tròn chục nghìn


def make_task(seed, level):
    rng = random.Random(f"{seed}-{level}")
    base = BASE_LEVEL.get(level, level)  # cấu trúc bẫy mượn từ level 1-3
    words = base >= 3
    n_opts = {1: rng.randint(1, 2), 2: rng.randint(3, 4), 3: rng.randint(4, 6)}
    n_items = n_opts[base]
    lo, hi, step = ROUND_PRICE if level in BASE_LEVEL else (10, 1500, 1000)
    picks = rng.sample(PRODUCTS, n_items + 1)  # +1 dành cho món bị huỷ
    items = [
        {"sku": sku, "name": name, "quantity": rng.randint(1, 5),
         "unit_price": rng.randint(lo, hi) * step}
        for sku, name in picks[:n_items]
    ]
    cancelled = {"sku": picks[-1][0], "name": picks[-1][1], "quantity": rng.randint(1, 3),
                 "unit_price": rng.randint(lo, hi) * step}

    customer = {
        "name": f"{rng.choice(LAST)} {rng.choice(MID)} {rng.choice(FIRST)}",
        "phone": "0" + "".join(str(rng.randint(0, 9)) for _ in range(9)),
    }
    d, mth, y = rng.randint(1, 28), rng.randint(1, 12), rng.choice([2025, 2026])
    pay = rng.choice(list(PAYMENTS))
    order_id = f"DH-{rng.randint(0, 99999):05d}"

    date_txt = f"ngày {d} tháng {mth} năm {y}" if words else f"{d:02d}/{mth:02d}/{y}"
    lines = [f"Đơn {order_id} của khách {customer['name']} (SĐT {customer['phone']}), "
             f"đặt {date_txt}, thanh toán bằng {PAYMENTS[pay]}."]

    changed = None
    if base >= 3:
        changed = rng.choice(items)
        old_q = changed["quantity"]
        changed["quantity"] = old_q + rng.randint(1, 3)
    for it in items:
        q = old_q if it is changed else it["quantity"]
        lines.append(f"- {fmt_qty(q, words)} {it['name']} (mã {it['sku']}), "
                     f"đơn giá {fmt_price(it['unit_price'], words)}")
    if base >= 2:
        lines.append(f"- {fmt_qty(cancelled['quantity'], words)} {cancelled['name']} "
                     f"(mã {cancelled['sku']}), đơn giá {fmt_price(cancelled['unit_price'], words)}")
        lines.append(f"Sau đó khách gọi lại huỷ món {cancelled['name']} (mã {cancelled['sku']}).")
    if changed:
        lines.append(f"Khách cũng đổi {changed['name']} thành "
                     f"{fmt_qty(changed['quantity'], words)} cái.")

    answer = {
        "order_id": order_id,
        "customer": customer,
        "order_date": f"{y:04d}-{mth:02d}-{d:02d}",
        "payment_method": pay,
        "items": [{k: it[k] for k in ("sku", "quantity", "unit_price")} for it in items],
        "total": sum(it["quantity"] * it["unit_price"] for it in items),
    }
    text = "\n".join(lines)
    prompt = (
        "Trích xuất đơn hàng dưới đây thành MỘT object JSON đúng schema. "
        "Chỉ tính các món còn lại sau mọi thay đổi; total = tổng quantity * unit_price. "
        "Ngày theo định dạng YYYY-MM-DD, tiền là số nguyên VND. "
        "Chỉ trả về JSON, không giải thích.\n\n"
        f"SCHEMA:\n{json.dumps(SCHEMA, ensure_ascii=False)}\n\nĐƠN HÀNG:\n{text}"
    )
    return {"task_id": f"L{level}-S{seed}", "seed": seed, "level": level,
            "prompt": prompt, "schema": SCHEMA, "answer": answer}


class OrderEnv:
    """Env một bước: reset() trả về prompt, step(output) chấm và kết thúc."""

    def __init__(self, level=1):
        self.level = level
        self.task = None

    def reset(self, seed):
        self.task = make_task(seed, self.level)
        return self.task["prompt"]

    def step(self, action):
        from verifier import verify
        ok, code, detail = verify(self.task, action)
        return (1.0 if ok else 0.0), True, {"verdict": "PASS" if ok else "FAIL",
                                            "code": code, "reason": detail}


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    t = make_task(0, 3)
    print(t["prompt"].split("ĐƠN HÀNG:")[1])
    print(json.dumps(t["answer"], ensure_ascii=False, indent=2))

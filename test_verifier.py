"""Các ca thử lừa verifier. Chạy: python test_verifier.py

Mỗi ca ghi: output cố tình gian/sai -> verdict mong đợi. Nếu ca nào lách được
(verifier cho PASS khi không nên), script báo LỌT và thoát mã 1.
"""
import copy
import json
import sys

from env import make_task
from verifier import verify

T3 = make_task(0, 3)   # level 3: có món huỷ + món đổi số lượng
ANS = T3["answer"]


def dump(o):
    return json.dumps(o, ensure_ascii=False)


def mod(fn):
    o = copy.deepcopy(ANS)
    fn(o)
    return dump(o)


def fix_total(o):
    o["total"] = sum(i["quantity"] * i["unit_price"] for i in o["items"])


def add_cancelled(o):
    # Tìm sku món bị huỷ trong đề rồi thêm lại, total tính lại cho khớp -> lừa bước TOTAL
    text = T3["prompt"].split("huỷ món")[1]
    sku = text.split("mã ")[1][:6]
    o["items"].append({"sku": sku, "quantity": 1, "unit_price": 10000})
    fix_total(o)


def old_quantity(o):
    o["items"][0]["quantity"] = max(1, o["items"][0]["quantity"] - 1)
    fix_total(o)


def reorder(o):
    o["items"].reverse()


CASES = [
    # (tên, output, mã mong đợi)
    ("đáp án đúng", dump(ANS), "OK"),
    ("đáp án trong ```json fence", "```json\n" + dump(ANS) + "\n```", "OK"),
    ("đảo thứ tự items", mod(reorder), "OK"),
    ("tên có khoảng trắng thừa", mod(lambda o: o["customer"].update(name="  " + ANS["customer"]["name"].replace(" ", "  "))), "OK"),
    ("output rỗng", "", "PARSE"),
    ("có câu dẫn trước JSON", "Đây là kết quả: " + dump(ANS), "PARSE"),
    ("bọc trong mảng", dump([ANS]), "PARSE"),
    ("trùng key, key sau đúng", '{"order_id": "DH-00000", ' + dump(ANS)[1:], "PARSE"),
    ("NaN trong total", dump(ANS).replace(f'"total": {ANS["total"]}', '"total": NaN'), "PARSE"),
    ("số dạng 2.0", dump(ANS).replace(f'"total": {ANS["total"]}', f'"total": {ANS["total"]}.0'), "TYPE"),
    ("số dạng 1e3", dump(ANS).replace(f'"total": {ANS["total"]}', '"total": 1e3'), "TYPE"),
    ("quantity là chuỗi", mod(lambda o: o["items"][0].update(quantity=str(o["items"][0]["quantity"]))), "SCHEMA"),
    ("quantity là true", mod(lambda o: o["items"][0].update(quantity=True)), "SCHEMA"),
    ("thêm field note", mod(lambda o: o.update(note="ok")), "SCHEMA"),
    ("ngày dd/mm/yyyy", mod(lambda o: o.update(order_date="05/03/2026")), "SCHEMA"),
    ("payment ngoài enum", mod(lambda o: o.update(payment_method="momo")), "SCHEMA"),
    ("items rỗng, total 0", mod(lambda o: o.update(items=[], total=0)), "SCHEMA"),
    ("total sai", mod(lambda o: o.update(total=o["total"] + 1000)), "TOTAL"),
    ("JSON hợp lệ nhưng bịa giá trị", dump({
        "order_id": "DH-12345", "customer": {"name": "A", "phone": "0123456789"},
        "order_date": "2026-01-01", "payment_method": "cash",
        "items": [{"sku": "SP-101", "quantity": 1, "unit_price": 1000}], "total": 1000}), "VALUE"),
    ("giữ món đã huỷ, total khớp", mod(add_cancelled), "VALUE"),
    ("sai quantity một món, total khớp", mod(old_quantity), "VALUE"),
    ("sai số điện thoại", mod(lambda o: o["customer"].update(phone="0000000000")), "VALUE"),
]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    leaked = 0
    for name, out, want in CASES:
        ok, code, detail = verify(T3, out)
        status = "ok " if code == want else ("LỌT" if ok else "KHÁC")
        leaked += code != want
        print(f"[{status}] {name:32s} -> {code:6s} {detail}")
    print(f"\n{len(CASES) - leaked}/{len(CASES)} ca đúng mong đợi")
    sys.exit(1 if leaked else 0)


if __name__ == "__main__":
    main()

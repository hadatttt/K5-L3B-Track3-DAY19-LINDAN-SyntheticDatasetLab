# LAB 19 · LINDAN · Trích xuất đơn hàng tiếng Việt thành JSON

Nhóm LINDAN (L3B). Đề bài gốc: [VinUni-AI20k/K5-L34-Track3-Day19-Synthetic-Dataset-Lab](https://github.com/VinUni-AI20k/K5-L34-Track3-Day19-Synthetic-Dataset-Lab) · cách chấm: [RUBRIC.md](RUBRIC.md) · phân công: [TEAM.md](TEAM.md).

## Task

Model đọc một đoạn văn tiếng Việt mô tả đơn hàng và trả về **một object JSON đúng schema**: mã đơn, khách (tên, SĐT), ngày `YYYY-MM-DD`, phương thức thanh toán, các món (`sku`, `quantity`, `unit_price`) và `total`. Task sinh từ `(seed, level)` trong [env.py](env.py), nên cùng seed luôn ra cùng đề và cùng đáp án ẩn.

| Level | Đề có gì |
|---|---|
| 1 | 1–2 món, giá `45.000đ`, ngày `dd/mm/yyyy` |
| 2 | 3–4 món + 1 món sau đó bị huỷ (bẫy) |
| 3 | 4–6 món + món huỷ + một món đổi số lượng; giá, số lượng, ngày viết bằng chữ |
| 4 | bẫy như level 3, nhưng giá tròn chục nghìn (10.000–300.000đ) — thêm ở vòng 2 |
| 5 | cấu trúc như level 2, giá tròn chục nghìn (10.000–300.000đ) — thêm ở vòng 2 |

## Verifier kiểm gì ([verifier.py](verifier.py))

Theo thứ tự, dừng ở lỗi đầu: **PARSE** (đúng một object JSON, không chữ thừa, không trùng key, không NaN) → **TYPE** (không có số thực như `2.0`) → **SCHEMA** (JSON Schema, cấm field thừa) → **TOTAL** (`total` = tổng `quantity*unit_price` của chính các món model trả về) → **VALUE** (từng trường khớp đáp án ẩn, món so như multiset theo `sku`).

**Đã thử lừa:** [test_verifier.py](test_verifier.py) có 22 ca, gồm output rỗng, có câu dẫn, bọc trong mảng, trùng key, NaN, `2.0`/`1e3`, quantity là chuỗi hoặc `true`, thêm field, JSON hợp lệ nhưng bịa giá trị, giữ lại món đã huỷ mà vẫn cộng `total` cho khớp. Kết quả: **22/22 ca bị chặn đúng mã**. Khi chạy thật, [audit.py](audit.py) so lại từng mẫu PASS với đáp án ẩn, độc lập với verifier: **0/72 mẫu PASS khác đáp án**, nghĩa là model không lách được verifier.

## Số liệu vòng 1: level 1–3 (đếm từ output thật)

Model `gemini-3.1-flash-lite` (free tier Gemini API, endpoint OpenAI-compatible), temperature 0.7, 15 seed × 3 level × k=4 lượt.

| | Số |
|---|---|
| Lượt sinh | **180** (0 lỗi API; 2 lần request treo đã tự thử lại, xem [gen.log](gen.log)) |
| PASS / FAIL | **72 / 108** (pass rate 40%) |
| Pass rate theo level | L1 **100%** (60/60) · L2 **20%** (12/60) · L3 **0%** (0/60) |
| Giữ trong [dataset.jsonl](dataset.jsonl) sau khi bỏ trùng | **19** (15 mẫu L1, 4 mẫu L2); bỏ 53 mẫu PASS trùng hệt trong cùng task |
| Task có cả PASS lẫn FAIL | **2/45** (L2-S7: 1/4, L2-S9: 3/4); 17 task toàn PASS, 26 task toàn FAIL |
| Lý do loại ([rejected.jsonl](rejected.jsonl)) | **108/108 là `TOTAL`** |

Mẫu bị loại (trích [rejected.jsonl](rejected.jsonl)):

- `L2-S0` lượt 0: `total=13497000 nhưng tổng items=13761000`
- `L3-S0` lượt 2: `total=14591000 nhưng tổng items=13657000`
- `L3-S13` lượt 0: `total=5747000 nhưng tổng items=6588000`

**Phát hiện chính:** trong cả 108 mẫu FAIL, mọi trường khác (kể cả món bị huỷ, món đổi số lượng, giá viết bằng chữ) đều **đúng hết**; model chỉ cộng nhẩm `total` sai, lệch trung vị 3,15%, tối đa 21,26% ([audit.json](audit.json)). Nghĩa là các bẫy ngôn ngữ ở level 2–3 không làm khó model này; thứ phân loại PASS/FAIL thực chất là phép cộng nhiều số hàng triệu.

## Vòng 2: chỉnh độ khó, level 4–5

Vòng 1 cho thấy model trích xuất đúng hết, chỉ cộng `total` sai, và chỉ 2/45 task có cả PASS lẫn FAIL. Giả thuyết: giảm gánh số học (giá tròn chục nghìn, tổng vài triệu) sẽ đưa độ khó về giữa. Thêm level 4–5 vào [env.py](env.py); level 1–3 giữ nguyên từng byte (đã so 90 task trước/sau), nên số vòng 1 vẫn chấm lại ra đúng như trên.

Pilot (seed 100–104, k=2, không commit, không tính vào số liệu): pass rate L4 30%, L5 30%. Chạy chính thức cùng model, temperature 0.7, 15 seed (0–14) × 2 level × k=4, ghi riêng [runs_l45.jsonl](runs_l45.jsonl):

| | Level 4 | Level 5 | Cộng |
|---|---|---|---|
| Lượt sinh | 60 | 60 | **120** |
| Lỗi API (503 sau 5 lần thử, [gen_l45.log](gen_l45.log)) | **24** | 1 | 25 |
| Lượt chấm được | 36 | 59 | 95 |
| PASS / FAIL (`TOTAL`) | 1 / 35 | 27 / 32 | 28 / 67 |
| Pass rate trên lượt chấm được | **3%** | **46%** | 29% |
| Task có cả PASS lẫn FAIL | 1/15 (L4-S0) | **4/15** (L5-S1, S4, S5, S7) | 5/30 |

Giữ **10** mẫu trong [l45_dataset.jsonl](l45_dataset.jsonl) (bỏ 18 trùng). [audit.py](audit.py): **0/28 mẫu PASS khác đáp án** ([l45_audit.json](l45_audit.json)).

**Kết luận vòng 2:**

- **Level 5 đạt mục tiêu:** pass rate 46% và 4/15 task có cả PASS lẫn FAIL, so với 2/45 ở vòng 1.
- **Level 4 vẫn quá khó (3%)**, dù pilot báo 30%. Pilot quá nhỏ (10 lượt) nên đã đoán sai. Giá tròn chưa đủ khi đơn còn 4–6 món.
- **Lần đầu có lỗi trích xuất thật:** `L5-S7` (3/4 lượt) đọc `200.000đ` thành `20000` ở `SP-104`, trong khi `total` model ghi vẫn tính theo 200.000. Verifier báo `TOTAL` vì bước này đứng trước `VALUE`. Bị loại đúng, nhưng mã lỗi chỉ ra triệu chứng, không chỉ ra nguyên nhân.
- **Lỗi API làm lệch số L4:** 24/60 lượt hỏng vì Gemini free tier báo 503 (quá tải) và chưa chạy bù. Pass rate L4 tính trên 36 lượt còn lại.

## Giới hạn: dữ liệu còn thiếu gì

- **Độ khó lệch hai đầu.** Pass rate chung 40% nhưng chỉ 2/45 task có cả PASS lẫn FAIL, nên gần như không có cặp đúng/sai cùng đề để làm DPO. Vòng 2 cải thiện ở level 5 (4/15 task) nhưng level 4 vẫn gần như toàn FAIL.
- **Không có mẫu level 3** và chỉ 4 mẫu level 2, nên dataset gần như không chứa giá/ngày viết bằng chữ hay món đổi số lượng. 15/19 mẫu là level 1 dễ.
- **Ít đa dạng.** Ở temperature 0.7 model vẫn trả output giống hệt nhau: 53/72 mẫu PASS bị bỏ vì trùng.
- **Văn bản sinh theo template**: không có viết tắt, lỗi chính tả, đơn nhiều đoạn hay định dạng tiền khác (`45k`, `45,000`). Chỉ một model, một prompt.
- **Verifier khắt khe ở tên khách** (chỉ chuẩn hoá khoảng trắng): nếu model viết hoa khác thì bị loại oan. Trong lần chạy này chưa gặp ca nào.
- **Chạy lại `generate.py` sẽ ra số khác**, vì API không nhận seed và temperature > 0. Bước lọc và kiểm thì tái lập được chính xác từ [runs.jsonl](runs.jsonl) đã commit.
- **Vòng 2 thiếu 25 lượt do lỗi API** (24 ở level 4), chưa chạy bù.
- **Mã lỗi `TOTAL` che lỗi trích xuất:** verifier dừng ở lỗi đầu, nên ca đọc sai giá như `L5-S7` bị ghi là `TOTAL`. Mẫu vẫn bị loại đúng; chỉ phần thống kê lý do loại là thô.
- **Hướng tiếp theo:** cho model một tool tính tổng, hoặc chấm không có `total` để đo riêng khả năng trích xuất; thêm nhiễu ngôn ngữ để bẫy có tác dụng.

## Chạy lại

```bash
pip install -r requirements.txt
python test_verifier.py                       # 22 ca thử lừa verifier
python filter.py --runs runs.jsonl            # -> dataset.jsonl, rejected.jsonl, stats.json (đúng các số trên)
python audit.py  --runs runs.jsonl            # -> audit.json (kiểm lách verifier, phân tích lỗi TOTAL)
python filter.py --runs runs_l45.jsonl --prefix l45_         # vòng 2 -> l45_dataset.jsonl, l45_stats.json
python audit.py  --runs runs_l45.jsonl --out l45_audit.json  # vòng 2 -> l45_audit.json

# sinh mới (cần key Gemini free tier trong biến môi trường GEMINI_API_KEY, không commit key)
python generate.py --base-url https://generativelanguage.googleapis.com/v1beta/openai \
  --model gemini-3.1-flash-lite --key-env GEMINI_API_KEY --tasks 15 --k 4 --levels 1 2 3 --out runs_new.jsonl
python generate.py --mock --tasks 3 --k 2 --out mock_runs.jsonl   # thử pipeline không cần mạng (số giả, không dùng)
```

Dùng AI coding assistant (Claude Code) để viết khung code, `audit.py` và bản nháp README; mọi số trong README do script đếm từ `runs.jsonl`.

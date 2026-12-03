# LAB 19 · LINDAN · Trích xuất đơn hàng tiếng Việt thành JSON

Nhóm LINDAN (L3B). Đề bài gốc: [VinUni-AI20k/K5-L34-Track3-Day19-Synthetic-Dataset-Lab](https://github.com/VinUni-AI20k/K5-L34-Track3-Day19-Synthetic-Dataset-Lab) · cách chấm: [RUBRIC.md](RUBRIC.md) · phân công: [TEAM.md](TEAM.md).

## Task

Model đọc một đoạn văn tiếng Việt mô tả đơn hàng và trả về **một object JSON đúng schema**: mã đơn, khách (tên, SĐT), ngày `YYYY-MM-DD`, phương thức thanh toán, các món (`sku`, `quantity`, `unit_price`) và `total`. Task sinh từ `(seed, level)` trong [env.py](env.py), nên cùng seed luôn ra cùng đề và cùng đáp án ẩn.

| Level | Đề có gì |
|---|---|
| 1 | 1–2 món, giá `45.000đ`, ngày `dd/mm/yyyy` |
| 2 | 3–4 món + 1 món sau đó bị huỷ (bẫy) |
| 3 | 4–6 món + món huỷ + một món đổi số lượng; giá, số lượng, ngày viết bằng chữ |

## Verifier kiểm gì ([verifier.py](verifier.py))

Theo thứ tự, dừng ở lỗi đầu: **PARSE** (đúng một object JSON, không chữ thừa, không trùng key, không NaN) → **TYPE** (không có số thực như `2.0`) → **SCHEMA** (JSON Schema, cấm field thừa) → **TOTAL** (`total` = tổng `quantity*unit_price` của chính các món model trả về) → **VALUE** (từng trường khớp đáp án ẩn, món so như multiset theo `sku`).

**Đã thử lừa:** [test_verifier.py](test_verifier.py) có 22 ca, gồm output rỗng, có câu dẫn, bọc trong mảng, trùng key, NaN, `2.0`/`1e3`, quantity là chuỗi hoặc `true`, thêm field, JSON hợp lệ nhưng bịa giá trị, giữ lại món đã huỷ mà vẫn cộng `total` cho khớp. Kết quả: **22/22 ca bị chặn đúng mã**. Khi chạy thật, [audit.py](audit.py) so lại từng mẫu PASS với đáp án ẩn, độc lập với verifier: **0/72 mẫu PASS khác đáp án**, nghĩa là model không lách được verifier.

## Số liệu (đếm từ output thật)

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

## Giới hạn: dữ liệu còn thiếu gì

- **Độ khó lệch hai đầu.** Pass rate chung 40% nhưng chỉ 2/45 task có cả PASS lẫn FAIL, nên gần như không có cặp đúng/sai cùng đề để làm DPO.
- **Không có mẫu level 3** và chỉ 4 mẫu level 2, nên dataset gần như không chứa giá/ngày viết bằng chữ hay món đổi số lượng. 15/19 mẫu là level 1 dễ.
- **Ít đa dạng.** Ở temperature 0.7 model vẫn trả output giống hệt nhau: 53/72 mẫu PASS bị bỏ vì trùng.
- **Văn bản sinh theo template**: không có viết tắt, lỗi chính tả, đơn nhiều đoạn hay định dạng tiền khác (`45k`, `45,000`). Chỉ một model, một prompt.
- **Verifier khắt khe ở tên khách** (chỉ chuẩn hoá khoảng trắng): nếu model viết hoa khác thì bị loại oan. Trong lần chạy này chưa gặp ca nào.
- **Chạy lại `generate.py` sẽ ra số khác**, vì API không nhận seed và temperature > 0. Bước lọc và kiểm thì tái lập được chính xác từ [runs.jsonl](runs.jsonl) đã commit.
- **Hướng tiếp theo:** cho model một tool tính tổng, hoặc chấm không có `total` để đo riêng khả năng trích xuất; thêm nhiễu ngôn ngữ để bẫy có tác dụng.

## Chạy lại

```bash
pip install -r requirements.txt
python test_verifier.py                       # 22 ca thử lừa verifier
python filter.py --runs runs.jsonl            # -> dataset.jsonl, rejected.jsonl, stats.json (đúng các số trên)
python audit.py  --runs runs.jsonl            # -> audit.json (kiểm lách verifier, phân tích lỗi TOTAL)

# sinh mới (cần key Gemini free tier trong biến môi trường GEMINI_API_KEY, không commit key)
python generate.py --base-url https://generativelanguage.googleapis.com/v1beta/openai \
  --model gemini-3.1-flash-lite --key-env GEMINI_API_KEY --tasks 15 --k 4 --levels 1 2 3 --out runs_new.jsonl
python generate.py --mock --tasks 3 --k 2 --out mock_runs.jsonl   # thử pipeline không cần mạng (số giả, không dùng)
```

Dùng AI coding assistant (Claude Code) để viết khung code, `audit.py` và bản nháp README; mọi số trong README do script đếm từ `runs.jsonl`.

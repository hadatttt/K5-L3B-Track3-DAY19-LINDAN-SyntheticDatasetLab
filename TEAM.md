# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): LINDAN
- Lớp: L3B
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): https://github.com/hadatttt/K5-L3B-Track3-DAY19-LINDAN-SyntheticDatasetLab
- Task nhóm chọn: Trích xuất đơn hàng tiếng Việt thành JSON theo schema (verifier kiểm schema + giá trị khớp đáp án ẩn)

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Hà Văn Khánh Đạt | 2A202604074 | Environment + Verifier |
|   2 |           |      | Dataset + README |
|   3 |           |      |     |

## Phân công chi tiết

**Làm chung (~10 phút đầu):** chọn task và chốt format một mẫu dữ liệu (ví dụ `{prompt, output, verdict, reason}`). Task nên có pass rate khoảng 30–70% và chấm được bằng code.

| | Người 1: Environment + Verifier | Người 2: Dataset + README |
|---|---|---|
| Code | `env.py`: sinh task (có seed), `reset` / `step` | `generate.py`: gọi model miễn phí, chạy k lượt mỗi task |
| | `verifier.py`: trả PASS/FAIL kèm lý do | `filter.py`: chạy verifier, giữ PASS, ghi FAIL kèm lý do |
| Lừa verifier | Viết 1–2 ca cố lừa (rỗng, sai format, hard-code…), ghi kết quả và cách vá | Báo lại nếu model lách được verifier khi chạy thật |
| Output | `test_verifier.py` | `dataset.jsonl`, `stats.json` (số sinh / giữ / loại, pass rate) |
| Tài liệu | Mục cá nhân trong TEAM.md | README một trang (số liệu, mẫu bị loại, giới hạn, lệnh chạy lại) + mục cá nhân |

**Thứ tự để không phải chờ nhau:**

1. Người 1 xong một verifier đơn giản trước (~30 phút).
2. Trong lúc đó, Người 2 viết code gọi model, dùng tạm một verifier giả.
3. Ghép verifier thật vào, chạy toàn bộ, chỉ đếm số từ output thật.
4. 15 phút cuối: cùng điền TEAM.md và rà README, nộp 12:45–13:00.

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## HoVaTen-MSSV

### Phần việc phụ trách

Phần 1 (environment, verifier) hay phần 2 (sinh, chấm, lọc), và file nào.

### Đóng góp cụ thể

Task làm gì và verifier kiểm điều kiện nào. Ca đã thử lừa: verifier chấm gì, vá thế nào nếu lách được. Nếu phụ trách dataset: sinh bao nhiêu, giữ bao nhiêu, vì sao loại. Nếu dùng AI coding assistant, ghi một dòng ở đây và trong README.

### Bằng chứng

Đường dẫn file hoặc mã commit. Một lệnh hoặc một lần chạy người khác tính lại được (số sinh, số giữ, số loại). Phần chưa chạy: ghi đúng tình trạng trong mục này và trong README.

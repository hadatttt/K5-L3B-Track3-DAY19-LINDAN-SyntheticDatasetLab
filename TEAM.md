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
|   2 | Phan Đào Minh Quân | <MSSV> | Dataset + README |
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

## PhanDaoMinhQuan-<MSSV>

### Phần việc phụ trách

Phần 2 (sinh, chấm, lọc) và README: chạy [generate.py](generate.py) với model thật, [filter.py](filter.py), viết [audit.py](audit.py), [README.md](README.md). Output: [runs.jsonl](runs.jsonl), [dataset.jsonl](dataset.jsonl), [rejected.jsonl](rejected.jsonl), [stats.json](stats.json), [audit.json](audit.json), [gen.log](gen.log).

### Đóng góp cụ thể

- Chọn model miễn phí `gemini-3.1-flash-lite` (free tier Gemini API). Các model cũ hơn như `gemini-2.0/2.5-flash` trả 404 với tài khoản mới, nên đã cập nhật ví dụ trong `generate.py`.
- Chạy pilot 3 task × 3 level × 2 lượt trước để đo pass rate (L1 100%, L2 33%, L3 0%) rồi mới chạy lớn. Pilot không tính vào số liệu.
- Sửa `generate.py`: lần chạy đầu có một request bị treo hết timeout 120 s và bị ghi thành `API_ERROR`. Đã thêm thử lại khi gặp timeout, mất mạng hoặc 5xx, giảm timeout xuống 60 s, ghi thêm thời gian mỗi lượt, rồi xoá lần chạy dở và **chạy lại từ đầu**.
- Lần chạy chính thức: **sinh 180 lượt (15 seed × 3 level × k=4), PASS 72, FAIL 108, giữ 19** sau khi bỏ 53 mẫu trùng. Loại vì `TOTAL` cả 108 lượt; 0 lỗi API.
- **Báo lại về việc model lách verifier:** viết `audit.py` để so từng mẫu PASS với đáp án ẩn, độc lập với verifier: 0/72 khác đáp án, tức model không lách được. Audit cũng cho thấy cả 108 mẫu FAIL đều đúng mọi trường khác và chỉ cộng `total` sai (lệch trung vị 3,15%). Nghĩa là bẫy món huỷ/đổi số lượng không làm khó model này. Đã ghi phát hiện này và các giới hạn vào README.
- Dùng AI coding assistant (Claude Code) để viết `audit.py`, sửa `generate.py` và soạn README.

### Bằng chứng

```bash
python filter.py --runs runs.jsonl   # in ra stats.json: runs_total 180, pass 72, fail 108, kept_after_dedupe 19
python audit.py  --runs runs.jsonl   # in ra audit.json: leaked 0, total_fail_with_all_other_fields_correct 108
```

Chạy lại `generate.py` sẽ cho số khác (API không nhận seed, temperature 0.7). Các số trên tính lại được chính xác từ `runs.jsonl` đã commit.

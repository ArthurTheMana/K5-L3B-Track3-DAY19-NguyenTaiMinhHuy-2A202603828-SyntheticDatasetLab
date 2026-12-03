# Team

LAB 19 · Dataset từ environment của bạn.

## Thông tin nhóm

- Tên nhóm: NguyenTaiMinhHuy
- Lớp: L3B
- Hình thức thực hiện: Cá nhân (1 thành viên)
- Nơi nộp: [GitHub Repository](https://github.com/ArthurTheMana/K5-L3B-Track3-DAY19-NguyenTaiMinhHuy-2A202603828-SyntheticDatasetLab)
- Task nhóm chọn: SQL Synthetic Dataset Generator.

## Thành viên

| STT | Họ và tên | MSSV | Vai |
| --: | --- | --- | --- |
| 1 | Nguyễn Tài Minh Huy | 2A202603828 | Environment, Verifier, Dataset và README |
| 2 | | | |
| 3 | | | |

## Cá nhân

## NguyenTaiMinhHuy-2A202603828

### Phần việc phụ trách

Thực hiện cả hai phần của Lab:

- Environment và Verifier.
- Sinh, chấm và lọc Synthetic Dataset.
- Tích hợp OpenRouter API.
- Unit Tests, Red Team Tests và Controlled Negative Samples.
- Evaluation, Failure Analysis và Documentation.

Các file chính:

- `src/environment.py`
- `src/tasks.py`
- `src/verifier.py`
- `src/generator.py`
- `src/metrics.py`
- `run.py`
- `run_negative_samples.py`
- `tests/`
- `README.md`

### Đóng góp cụ thể

Xây dựng SQLite Environment với 15 SQL Tasks, bao gồm 10 tasks cơ bản và 5 tasks nâng cao.

Verifier thực thi candidate SQL và reference SQL trên ba biến thể database, so sánh kết quả để xác định PASS hoặc FAIL.

Thực hiện thử nghiệm hardcoded answer `SELECT 10`. Verifier phát hiện câu trả lời sai khi số lượng sản phẩm thay đổi từ 10 thành 11.

Kết quả kiểm thử:

- 33/33 Automated Tests PASS.
- 8/8 Red Team Tests PASS.
- 15/15 Controlled Negative Samples được loại bỏ chính xác.
- 15/15 SQL Tasks có ít nhất một kết quả được chấp nhận từ Live LLM.

Kết quả các Live LLM Experiments đã hoàn thành, không bao gồm Experiment 05 bị gián đoạn và Smoke Test riêng:

- 88 generation attempts.
- 60 accepted records.
- 0 LLM-generated rejected records.
- 28 generation errors.
- End-to-end success rate: 68.18%.

Primary Dataset gồm 20 accepted records từ Experiment 02.

Các cải tiến được thực hiện:

- Retry with exponential backoff.
- Null content handling.
- Circuit Breaker.
- Configurable token budget.
- Free và Paid Model Integration.

**Sử dụng AI Coding Assistant:** Sử dụng ChatGPT để hỗ trợ thiết kế kiến trúc, viết và cải tiến code, xây dựng test cases, phân tích lỗi và soạn thảo tài liệu. Các kết quả thực nghiệm được chạy và kiểm tra trên máy tính cá nhân.

### Bằng chứng

- `evidence/pytest.txt`
- `evidence/experiment_01/`
- `evidence/experiment_02/`
- `evidence/experiment_03_rate_limited/`
- `evidence/controlled_negative_samples/`
- `evidence/experiment_05_advanced/`
- `evidence/experiment_06_paid/`
- `evidence/experiment_07_token_budget/`
- Implementation commit: `d6cda35`

Lệnh kiểm tra:

```powershell
python -m pytest -v
python -m src.metrics
python run_negative_samples.py
```

Lệnh `python -m src.metrics` tính lại số liệu của Primary Dataset. Kết quả từng experiment được lưu trong các thư mục Evidence tương ứng.

### Giới hạn và phần chưa hoàn thành

- Chưa thu được SQL sai tự nhiên do LLM sinh ra.
- Mixed task rate bằng 0%.
- Experiment 05 bị gián đoạn do HTTP 429.
- Circuit Breaker mới được xác nhận trực tiếp bằng Mock Tests.
- Verifier chưa chứng minh tính tương đương SQL trên mọi database.
- Dataset chưa được loại bỏ trùng lặp.
- Chưa đo đầy đủ token usage và chi phí API thực tế.

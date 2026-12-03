# LAB 19 - SQL Synthetic Dataset Generator

**Name:** Nguyễn Tài Minh Huy - 2A202603828
**Track:** L3B - Track 3
**Date:** 03/12/2026
- **Submission Type:** Individual

## 1. Ý tưởng và mục tiêu

Xây dựng một hệ thống sinh dữ liệu SQL tổng hợp (Synthetic Dataset) từ câu hỏi ngôn ngữ tự nhiên.

LLM sinh câu lệnh SQL dựa trên câu hỏi và cấu trúc cơ sở dữ liệu. Verifier thực thi câu lệnh và so sánh kết quả với đáp án tham chiếu để quyết định giữ lại hay loại bỏ dữ liệu.

Mục tiêu là tạo dữ liệu có thể kiểm chứng bằng code, thay vì chỉ dựa vào đánh giá của LLM.

## 2. Environment

- Python 3.13.17.
- SQLite 3.50.4, in-memory database.
- OpenRouter API.
- Model: `liquid/lfm-3-1.7b:free`.
- Temperature: 0.8.
- Pytest 9.2.0.
- 15 SQL Tasks: 10 cơ bản và 5 nâng cao.

## 3. Kiến trúc hệ thống

Task → LLM → SQL Candidate → SQLite Environment → Verifier → Accepted / Rejected Dataset.

Lỗi sinh dữ liệu được lưu riêng trong `errors.jsonl`.

## 4. Verifier

Verifier so sánh kết quả thực thi của candidate SQL với reference SQL trên ba biến thể database.

Các biện pháp kiểm soát:

- Chỉ cho phép truy vấn đọc dữ liệu.
- Giới hạn các bảng và hàm SQL được phép sử dụng.
- Giới hạn số bước thực thi truy vấn.
- So sánh kết quả có xét số lần xuất hiện của các dòng trùng lặp.
- Kiểm tra nhiều database variants để hạn chế hardcoded answers.

Reference SQL không được cung cấp cho LLM trong quá trình sinh dữ liệu.

## 5. Red Team và kiểm thử

Nhóm đã kiểm tra các trường hợp:

- Hardcoded answers.
- Truy vấn sai điều kiện.
- Truy vấn thay đổi database.
- Truy vấn bảng ngoài phạm vi cho phép.
- Thực thi nhiều SQL statements.
- Thử thay đổi read-only configuration.
- Controlled Negative Samples cho toàn bộ 15 tasks.

Kết quả:

| Test Category | Passed |
|---|---:|
| Environment | 3/3 |
| Verifier | 19/19 |
| Red Team | 8/8 |
| Mock Runner | 3/3 |
| Total | 33/33 |

Thời gian chạy toàn bộ tests: 0.48 giây.

Controlled Negative Samples:

- Total samples: 15.
- Correctly rejected: 15.
- False accepts: 0.
- Detection rate: 100%.

Các mẫu này được thiết kế thủ công, không phải dữ liệu do LLM sinh ra.

## 6. Live LLM Experiments

| Metric | Exp. 01 | Exp. 02 | Exp. 03 |
|---|---:|---:|---:|
| Attempts | 20 | 20 | 30 |
| Accepted | 13 | 20 | 14 |
| Rejected | 0 | 0 | 0 |
| Generation errors | 7 | 0 | 16 |
| Verifier pass rate | 100% | 100% | 100% |
| End-to-end success rate | 65% | 100% | 46.67% |
| Mixed task rate | 0% | 0% | 0% |

Tổng cộng 70 lượt sinh dữ liệu ở cấp độ dataset:

- 47 accepted records.
- 0 LLM-generated rejected records.
- 23 generation errors.

Số lượng API requests thực tế có thể lớn hơn do retry. Các accepted records có thể chứa nội dung trùng lặp.

Công thức:

- Verifier pass rate = accepted / verified.
- End-to-end success rate = accepted / attempted.
- Mixed task rate = số task có cả PASS và FAIL / số task có output được kiểm chứng.

Generation errors không được tính là SQL bị Verifier loại bỏ.

### 6.1. Primary Dataset Selection

Experiment 02 được lựa chọn làm bộ dữ liệu chính (Primary Dataset) để bàn giao vì toàn bộ 20 lượt sinh dữ liệu đều thành công.

Thư mục dataset/ hiện chứa 20 accepted records, 0 rejected records và 0 generation errors.

Toàn bộ kết quả của Experiment 01 và Experiment 03 vẫn được lưu riêng trong thư mục evidence/ để phục vụ việc kiểm tra, tái tính toán số liệu và phân tích lỗi.

Các Controlled Negative Samples được lưu riêng, không được tính là dữ liệu do LLM sinh ra.

### 6.2. Advanced Live LLM Experiments

Do OpenRouter Free API liên tục trả về HTTP 429, nhóm chuyển sang phiên bản trả phí của cùng model `liquid/lfm-3-1.7b`.

| Metric | Experiment 06 | Experiment 07 |
|---|---:|---:|
| Task Set | T11–T15 | T12 |
| Max Output Tokens | 1024 | 4096 |
| Attempts | 15 | 3 |
| Accepted | 10 | 3 |
| Rejected | 0 | 0 |
| Generation Errors | 5 | 0 |
| End-to-End Success Rate | 66.67% | 100% |

Experiment 06 không gặp lỗi HTTP 429 nhưng có 5 generation errors với finish_reason=length.

Task T12 không sinh được SQL hợp lệ trong cả ba lượt thử với token budget 1024.

Experiment 07 tăng token budget từ 1024 lên 4096, giữ nguyên model, temperature và verifier. Kết quả T12 đạt 3/3 PASS.

Kết hợp Experiment 06 và Experiment 07, toàn bộ năm Advanced Tasks đã có ít nhất một SQL output được Verifier chấp nhận.

### 6.3. Overall Experiment Results

Không tính Experiment 05 bị gián đoạn, Smoke Test riêng và Controlled Negative Samples, tổng kết các Live LLM Experiments đã hoàn thành:

- Total generation attempts: 88.
- Accepted records: 60.
- Rejected records: 0.
- Generation errors: 28.
- Overall end-to-end success rate: 68.18%.
- Verifier pass rate: 100%.
- Live SQL task coverage: 15/15.

Các accepted records có thể chứa dữ liệu trùng lặp. Primary Dataset vẫn sử dụng 20 accepted records từ Experiment 02. Các Advanced Dataset được lưu riêng trong thư mục evidence.

## 7. Failure Analysis và cải tiến

Experiment 01 gặp hai loại lỗi:

- HTTP 429 Too Many Requests.
- Null response content.

Generator V2 bổ sung:

- Retry with exponential backoff.
- Request pacing.
- Null content handling.
- Tăng giới hạn output tokens.
- Tăng request timeout.

End-to-end success rate quan sát được tăng từ 65% lên 100% trong Experiment 02.

Experiment 03 tiếp tục gặp HTTP 429 liên tục. Lần chạy này sử dụng 10 tasks cơ bản thay vì tập Advanced Tasks dự kiến.

Sau đó, nhóm bổ sung cơ chế Circuit Breaker để dừng chương trình khi có ba lỗi HTTP 429 liên tiếp sau retry.

Mock tests xác nhận:

- Circuit Breaker dừng đúng ngưỡng.
- Bộ đếm được reset khi sinh SQL thành công.
- Runner chọn đúng Advanced Tasks T11–T15.

### Generator V3 – Configurable Token Budget

Generator V3 cho phép cấu hình giới hạn output tokens thông qua biến môi trường MAX_OUTPUT_TOKENS.

Việc tăng token budget từ 1024 lên 4096 giúp T12 cải thiện từ 0/3 lên 3/3 successful generations trong thử nghiệm thực tế.

Kết quả này ủng hộ giả thuyết rằng token budget ban đầu chưa đủ cho quá trình sinh câu trả lời của model. Tuy nhiên, số lượng thử nghiệm còn nhỏ và chưa đủ để khẳng định quan hệ nhân quả một cách chắc chắn.

Sau khi nâng cấp Generator V3, toàn bộ 33 regression tests vẫn PASS.

## 8. Giới hạn

- Chưa thu được SQL sai tự nhiên do LLM sinh ra.
- Mixed task rate hiện bằng 0%.
- Verifier chỉ kiểm tra trên ba database variants, chưa chứng minh tính tương đương SQL trong mọi trường hợp.
- Controlled Negative Samples được thiết kế thủ công và chưa đại diện đầy đủ cho lỗi tự nhiên của LLM.
- OpenRouter Free API gặp giới hạn request. Nguyên nhân quota hoặc provider cụ thể chưa được xác nhận.
- Circuit Breaker đã được kiểm thử bằng Mock API nhưng chưa được xác nhận kích hoạt trong một lần chạy Live API sau khi triển khai.
- Logic retry của Generator chưa có unit tests riêng.
- Toàn bộ 15 tasks đã có kết quả PASS từ Live LLM, nhưng số lượng thử nghiệm cho từng task còn nhỏ.
- Token Budget Improvement mới được đánh giá trên T12 với ba lượt thử cho mỗi cấu hình.
- Chưa thu thập đầy đủ token usage và chi phí API thực tế.
- Dataset chưa được deduplicate hoặc sử dụng để fine-tuning.

## 9. Hướng dẫn chạy

Tạo virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Chạy offline tests:

```powershell
python -m pytest -v
python run_negative_samples.py
```

Cấu hình Live LLM:

```powershell
$env:OPENROUTER_API_KEY = Read-Host "API Key" -MaskInput
$env:OPENROUTER_MODEL = "liquid/lfm-3-1.7b:free" (Bỏ free nếu dùng paid)
$env:TASK_SET = "advanced"
$env:ATTEMPTS_PER_TASK = "3"
```

Sinh dữ liệu và tính metrics:

```powershell
python -u run.py
python -m src.metrics
```
Paid Model và token budget:

```powershell
$env:OPENROUTER_MODEL = "liquid/lfm-3-1.7b"
$env:MAX_OUTPUT_TOKENS = "4096"
```

Lưu ý: Sao lưu dataset hiện tại trước khi chạy lại vì chương trình sẽ ghi đè các file kết quả.

## 10. Evidence

- `evidence/pytest.txt`
- `evidence/experiment_01/`
- `evidence/experiment_02/`
- `evidence/experiment_03_rate_limited/`
- `evidence/controlled_negative_samples/`
- `evidence/negative_samples.txt`
- `evidence/experiment_05_advanced/`
- `evidence/experiment_06_paid/`
- `evidence/experiment_07_token_budget/`

Các experiment được lưu riêng để có thể kiểm tra và tính lại số liệu.

## 11. Kết luận

Lab đã xây dựng được một pipeline sinh và lọc dữ liệu SQL bằng LLM kết hợp với deterministic verifier.

Kết quả thực nghiệm cho thấy verifier có thể kiểm tra SQL trên nhiều biến thể database, phát hiện hardcoded answers và loại bỏ các mẫu sai được thiết kế có chủ đích.

Các lỗi API cũng cho thấy tầm quan trọng của retry, rate limiting và cơ chế dừng khi lỗi liên tục trong quá trình xây dựng hệ thống AI.

## AI Coding Assistant Disclosure

Sử dụng ChatGPT để hỗ trợ thiết kế, kiểm thử, phân tích lỗi và soạn thảo tài liệu.

Các kết quả thực nghiệm được chạy và kiểm tra trên máy tính cá nhân.

## References

- [Original Lab Instructions](LAB_INSTRUCTIONS.md)
- [Grading Rubric](RUBRIC.md)
- [Python SQLite3](https://docs.python.org/3/library/sqlite3.html)
- [SQLite Authorizer](https://www.sqlite.org/c3ref/set_authorizer.html)
- [OpenRouter](https://openrouter.ai/)
- [Pytest](https://docs.pytest.org/)
- [Circuit Breaker Pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)
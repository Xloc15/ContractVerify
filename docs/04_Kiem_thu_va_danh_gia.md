# ContractVerify — Kiểm thử và đánh giá

## 1. Kiểm thử tự động

| Phần | Công cụ | Quy mô |
|---|---|---|
| Backend | pytest | 567 test (unit theo module, integration luồng HTTP đầy đủ, vay và thuê nhà) |
| Chất lượng code | ruff (lint + format), import-linter (quy tắc phụ thuộc giữa module) | Toàn backend |
| Frontend | Vitest + Testing Library; `tsc` + Vite build | Tải lên, giới hạn tệp, nén ảnh, kiểm tra số liệu, báo cáo, XAI, chat, lịch sử, thuê nhà |

Test không gọi AI thật (client giả lập) và không dùng CSDL thật (SQLite trong bộ nhớ), chạy offline.

## 2. Bộ hợp đồng mẫu có đáp án

12 case trong `backend/tests/fixtures/cases/`, mỗi case gồm ảnh, đáp án trích xuất, phân loại, số
liệu đã xác nhận và đáp án phân tích:

| Case | Tình huống | Case | Tình huống |
|---|---|---|---|
| case01_clean | Hợp đồng sạch | case07_refundable_unclear | Khoản cọc không rõ hoàn lại |
| case02_deduction | Khấu trừ phí hồ sơ | case08_third_party_fee | Phí bên thứ ba |
| case03_daily | Lãi theo ngày | case09_unfavorable_terms | Điều khoản bất lợi |
| case04_missing | Thiếu thông tin | case10_app_daily_fraud | App vay góp ngày |
| case05_outside | Ngoài phạm vi | case11_needs_verification | Cần xác minh bên cho vay |
| case06_near_cap_above | Sát trên ngưỡng 20% | case12_unaccounted | Khoản tiền chưa giải thích |

## 3. Kết quả đo phần phân tích (`evaluation/run.py`)

Trên 12 case, từ số liệu đã xác nhận:

| Chỉ số | Kết quả | Mục tiêu |
|---|---|---|
| Kết luận đúng | 12/12 (100%) | — |
| Phát hiện bẫy (recall) | 13/13 (100%) | ≥ 85% |
| Báo oan trên hợp đồng sạch | 0 | ≤ 10% |
| Hạ mức đúng khi chưa đủ căn cứ | 100% | — |
| Phát hiện điều khoản có căn cứ trong kho (grounding) | 90% | ≥ 90% |
| Sai số tính toán | 0 (khớp đến đồng, lãi suất khớp 2 chữ số thập phân) | 0 |

> Số đo này kiểm phần code phân tích trên bộ mẫu tự xây dựng; chưa phải đo độ chính xác trên ảnh
> chụp hợp đồng thật quy mô lớn.

## 4. Chạy thật với dịch vụ AI

| Phép đo | Kết quả |
|---|---|
| Hợp đồng vay 3 trang, PDF có chữ | Đọc xong ~5 giây; ~17k token cả đọc và rà soát |
| Hợp đồng vay 3 trang, ảnh chụp | Đọc xong ~10 giây; ~22k token |
| Rà soát điều khoản | ~2 giây (chạy nền trong lúc người dùng kiểm tra số liệu) |
| Hợp đồng thuê nhà mẫu 2 trang có cài bẫy | Trích đúng 11/11 trường có trong văn bản; phát hiện 6/6 bẫy cài sẵn và 3 quy tắc; ~4,7k token |
| Khi Gemini quá tải, chuyển dự phòng Fosta | 100–140 giây/lượt |

Thời gian từng bước của một phiên xem tại `GET /api/sessions/{id}/timings`.

## 5. Script đánh giá

| Script | Đo gì |
|---|---|
| `evaluation/run.py` | Kết luận, recall bẫy, báo oan, hạ mức, grounding |
| `evaluation/run_extraction.py` | Độ đúng từng trường trích xuất |
| `evaluation/run_latency.py` | p50/p95 thời gian từng bước qua luồng HTTP (offline hoặc AI thật) |
| `scripts/check_llm.py`, `scripts/list_models.py` | Kiểm tra key và mô hình khả dụng |

Quy trình chuẩn bị bộ ảnh chụp đánh giá: `evaluation/PHOTO_TEST_PROTOCOL.md`. Không dùng hợp đồng thật
của người quen; repo chặn commit ảnh/PDF ngoài thư mục mẫu giả lập.

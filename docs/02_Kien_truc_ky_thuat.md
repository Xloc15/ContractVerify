# ContractVerify — Kiến trúc kỹ thuật

## 1. Tổng thể

**Modular monolith**: backend là một ứng dụng FastAPI chia module theo luồng xử lý; frontend là một
ứng dụng React riêng. Các module không gọi nhau; thứ tự chạy do `pipeline` điều phối. Quy tắc phụ
thuộc được `import-linter` kiểm tự động.

```
Trình duyệt ──HTTPS──► web (Caddy: HTTPS, file tĩnh React, proxy /api)
                          └──► backend (FastAPI, 1 worker) ──► Postgres (lịch sử, tài khoản)
                                   └──► dịch vụ AI (Gemini; dự phòng Fosta)
```

## 2. Luồng xử lý hợp đồng vay

```
Tải ảnh/PDF ──► 0. ingest          kiểm tra, chuẩn hoá ảnh, đọc lớp chữ PDF            (code)
                1. extraction      đọc trang: PDF có chữ → dùng chữ; ảnh → AI đọc       (VISION_LLM)
                                   rồi trích số liệu + dòng nguồn                       (TEXT_LLM)
                2. classify        loại hợp đồng, loại bên cho vay, phạm vi luật        (code)
                      │
                      ├──────────► 4b. clause_analysis  rà soát điều khoản bất lợi      (TEXT_LLM + kho luật)
                      ▼                                  chạy nền song song
Màn Kiểm tra ─► 3. confirm         người dùng đối chiếu / sửa số liệu                  (code + người dùng)
                4a. rule_engine    dòng tiền, lãi suất thực, so ngưỡng luật             (code thuần)
                5. aggregate       gộp, kiểm chứng từng phát hiện, kết luận tổng        (code)
                6. explain         lời giải thích từ template                           (code; LLM tuỳ chọn)
                7. output_guard    kiểm lần cuối mọi con số, trích dẫn, cụm từ cấm     (code)
                      ▼
                 Màn Kết quả ──► chat: trợ lý hỏi đáp theo hợp đồng                     (TEXT_LLM + code kiểm)
```

| Module | Bản chất | Input → Output |
|---|---|---|
| `ingest` | Code (PyMuPDF, Pillow, OpenCV) | Tệp tải lên → `PageSet` (ảnh chuẩn hoá, lớp chữ PDF, cảnh báo mờ/lóa) |
| `extraction` | LLM + hậu xử lý code | `PageSet` → `ExtractionResult` (mỗi trường có `value`, `status`, `raw_text`, `evidence`; `money_items`; `clauses`) |
| `classify` | Code (bảng quyết định) | Trích xuất + lựa chọn người dùng → `Classification` (`in_scope` / `needs_verification` / `out_of_scope`) |
| `confirm` | Code + người dùng | Trích xuất + chỉnh sửa → `ConfirmedLoanInfo` (bất biến, có `version` + `hash`) |
| `rule_engine` | Code thuần | `ConfirmedLoanInfo` → `CalculationResult` + `Finding[]` |
| `clause_analysis` | LLM + truy xuất bằng code | Điều khoản + `Classification` → `Finding[]` |
| `aggregate` | Code | Hai nhánh `Finding[]` → `AggregatedResult` (phát hiện không qua kiểm chứng bị hạ mức, không bị xoá) |
| `explain` | Template (LLM tuỳ chọn) | → `ReportDraft` |
| `output_guard` | Code | → `Report` (đoạn lỗi bị thay bằng template an toàn) |
| `chat` | LLM + code kiểm | Câu hỏi + báo cáo + điều khoản → câu trả lời có trích dẫn |
| `rental` | Plugin hợp đồng thuê nhà | Dùng chung bước đọc trang, báo cáo, chat, lịch sử; có trường, quy tắc, bẫy riêng |

**Chạy nền**: `clause_analysis` khởi động ngay sau `classify` (chỉ khi trong phạm vi), song song với
lúc người dùng kiểm tra số liệu. Người dùng sửa số liệu → chạy lại từ `rule_engine` (toàn code, rất
nhanh); chỉ chạy lại `clause_analysis` khi đổi loại bên cho vay.

**Hợp đồng thuê nhà ở** (`modules/rental`): người dùng chọn `contract_type`; backend kiểm chéo bằng
từ khoá và cảnh báo nếu lệch. Trích 12 trường (tiền thuê, cọc, thời hạn, số ngày báo trước, thời hạn
hoàn cọc, điều kiện mất cọc, tăng giá, điện nước…); số tiền/ngày không khớp câu trích bị đánh dấu
cần đối chiếu thay vì bỏ đi.

## 3. Nguyên tắc phân vai AI và code

| Thành phần | Được giao | Không giao |
|---|---|---|
| Vision LLM | Đọc chữ (kể cả viết tay), bảng, bố cục | Tính toán, kết luận pháp lý |
| Text LLM | Trích trường, gợi ý bản chất khoản tiền, phân loại điều khoản, chỉ ra **dòng nguồn** | Tự tính tiền, tự nhớ luật, tự viết số hiệu điều luật, quyết định khoản nào tính vào lãi |
| Kho luật (RAG) | Lọc theo phạm vi và chủ đề, đưa đoạn luật vào ngữ cảnh; LLM chỉ được chọn `chunk_id` trong danh sách cấp | Bảo đảm đúng chỉ vì tìm được đoạn có nghĩa gần |
| Code | Dòng tiền, lãi suất, so ngưỡng, quyết định chi phí vay, cắt câu trích nguyên văn, kiểm mọi con số và trích dẫn | Diễn giải tình huống mơ hồ |

Hệ quả:

- `rule_engine` **chỉ nhận** dữ liệu đã được người dùng xác nhận.
- Câu trích hiển thị luôn do code cắt từ văn bản hợp đồng; AI chỉ trả số dòng.
- `aggregate` và `output_guard` chặn mọi trích dẫn ngoài kho, mọi con số không có trong tập số cho
  phép của báo cáo. Chatbot dùng chung bộ kiểm số này; câu trả lời không kiểm chứng được bị thay
  và gắn nhãn.
- Nội dung hợp đồng được coi là dữ liệu không đáng tin, không phải chỉ dẫn (chống prompt injection).

## 4. Tính lãi suất

| Đại lượng | Dùng để | Cách tính |
|---|---|---|
| `legal_rate` | So ngưỡng 20% và 100%/năm | Lãi đơn/năm trên **dư nợ bình quân theo ngày**, bắt đầu từ tiền thực nhận; mỗi khoản trả phân bổ vào chi phí trước rồi vào gốc |
| `economic_rate` | Giải thích chi phí thực | IRR theo ngày thực (XIRR), giải bằng chia đôi khoảng trên `Decimal` |

Tách hai đại lượng để kết luận không phụ thuộc quy ước tính. Vùng xám ±10% quanh ngưỡng chỉ được
hạ ❌ xuống ⚠️, không hạ ⚠️ xuống ✅. Chi tiết ngưỡng: [03_Tri_thuc_phap_ly_va_quy_tac.md](03_Tri_thuc_phap_ly_va_quy_tac.md).

Quy ước dữ liệu: tiền là `int` đơn vị đồng; tỷ lệ là `Decimal` (`0.2` = 20%); **cấm `float` cho tiền**.

## 5. Quản lý dịch vụ AI

| Biến | Dùng cho |
|---|---|
| `VISION_LLM` | Đọc ảnh từng trang (PDF có lớp chữ hợp lệ thì không gọi) |
| `TEXT_LLM` | Trích số liệu, rà soát điều khoản, hợp đồng thuê, trợ lý hỏi đáp |

- Mỗi chuỗi tối đa 3 mô hình theo thứ tự ưu tiên; mặc định Gemini flash-lite đứng đầu, Fosta dự phòng cuối.
- Quá tải (502/503): chờ 3 giây rồi 8 giây, thử lại cùng bên. Hết lượt (429), sai key, mất kết nối,
  quá thời gian: chuyển bên tiếp theo và tạm bỏ qua bên lỗi.
- Hỗ trợ sẵn: Gemini, Fosta, OpenRouter, Mistral, Anthropic, DeepSeek, OpenAI, Groq và mọi bên có API
  tương thích OpenAI.
- Mỗi lượt gọi được ghi thời gian, token, bước (`request` / `response` / `validate`); không ghi key
  hay nội dung hợp đồng.
- Token cho hợp đồng vay 3 trang (đọc + rà soát): PDF có chữ ~17k, ảnh chụp ~22k; hợp đồng thuê PDF ~5k.
- Chế độ chạy: `real` (thật) · `fake` + `fixture` (giả lập, không cần key, cho test và demo offline) · `replay`.

## 6. Dữ liệu, tài khoản, bảo mật

| Thành phần | Thiết kế |
|---|---|
| Phiên phân tích | Trong RAM + thư mục tạm, tự xoá sau 30 phút; nút xoá ngay |
| Tài khoản | Google OAuth phía server (lần đầu đăng nhập = đăng ký); cookie HttpOnly chỉ chứa token ngẫu nhiên, CSDL lưu sha256; email chỉ lưu hash |
| Phân quyền | Phiên của người đã đăng nhập chỉ chính họ mở được; sai chủ trả 404 |
| Lịch sử | Lưu chủ động có đồng ý riêng; lưu báo cáo, số liệu đã xác nhận, trích xuất đã che PII; **không lưu ảnh**; mã hoá cột (Fernet); tự xoá sau 90 ngày |
| CSDL | SQLAlchemy + Alembic; SQLite khi dev (tự tạo), Postgres khi chạy thật; migration tự chạy khi khởi động |
| Dữ liệu cá nhân | Che CCCD, số điện thoại trước khi gửi AI, lưu và ghi log |

## 7. Frontend

React 18 + TypeScript + Vite, React Router. Màn hình: Trang chủ, Tải lên, Kiểm tra số liệu (vay),
Kiểm tra số liệu (thuê nhà), Kết quả, Lịch sử, Chi tiết lịch sử. Thành phần dùng chung: trình xem
tài liệu gốc (chuyển trang, zoom, tô vùng nguồn), khung tiến độ, thẻ phát hiện, bong bóng trợ lý,
menu tài khoản. Toàn bộ chữ hiển thị tiếng Việt nằm trong `i18n/`; type API sinh tự động từ OpenAPI.
Thiết kế desktop-first (1280–1440px), vẫn dùng được trên màn hẹp; tông nâu – trắng ngà – đen, màu
ngữ nghĩa theo mức rủi ro (đỏ chỉ dùng cho rủi ro cao).

## 8. Cấu trúc repo

```
backend/app/
  api/          route HTTP (phiên, xác nhận, báo cáo, chat, đăng nhập, lịch sử, thuê nhà)
  contracts/    Pydantic model dữ liệu giữa các module
  modules/      ingest, extraction, classify, confirm, rule_engine, clause_analysis,
                aggregate, explain, output_guard, chat, rental
  pipeline/     điều phối, phiên làm việc, dựng LLM client
  platform/     llm/, knowledge/, storage/, db/, auth/, observability/
backend/tests/  test + 12 case hợp đồng mẫu có đáp án
frontend/src/   screens/, components/, api/, i18n/, content/
knowledge/      kho luật, bẫy, quy tắc, template câu chữ, thuật ngữ
evaluation/     script đo độ chính xác và thời gian
deploy/         Dockerfile, Caddyfile, script cài đặt / deploy / sao lưu
```

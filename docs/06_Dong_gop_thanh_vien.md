# ContractVerify — Đóng góp của thành viên

Nhóm 2 người, chia việc theo **ranh giới dữ liệu** thay vì frontend/backend; mỗi người làm cả
backend lẫn giao diện của phần mình:

- **Hưng:** từ ảnh → **dữ liệu đáng tin cậy** (đọc, trích xuất, phân loại, xác nhận).
- **Lộc:** từ dữ liệu đáng tin cậy → **kết luận** (tính toán, phân tích, kho luật, báo cáo) và khung hệ thống.

Hai phần gặp nhau ở các object bàn giao `Classification`, `ExtractionResult.clauses`,
`ConfirmedLoanInfo` và bộ 12 hợp đồng mẫu có đáp án.

---

## Lộc - Software Engineering

**Khung hệ thống và thiết kế**
- Đặc tả bài toán, kiến trúc modular monolith, data contracts, thiết kế giao diện, quy ước nhóm.
- Khởi tạo repo; `pipeline` (điều phối module, phiên làm việc, chạy nền), API, lưu phiên trong RAM có TTL,
  nạp và kiểm chéo kho tri thức, quy tắc phụ thuộc giữa module (import-linter).

**Phân tích và kết luận**
- `rule_engine`: dòng tiền, `legal_rate` (lãi đơn trên dư nợ bình quân), `economic_rate` (XIRR bằng
  chia đôi khoảng trên `Decimal`), vùng xám, các kiểm tra lãi phạt, phí, khoản chưa rõ.
- `clause_analysis` (rà soát điều khoản bằng LLM + kho luật đã lọc, chạy nền), `aggregate` (gộp,
  kiểm chứng, kết luận tổng), `explain` (template), `output_guard` (kiểm số, trích dẫn, cụm từ cấm).
- Kho tri thức pháp lý: quy tắc, danh mục bẫy T01–T14, đoạn luật, template câu chữ, thuật ngữ; cổng
  kiểm duyệt pháp lý (chỉ quy tắc đã được người có chuyên môn duyệt mới phát ⚖️).

**Tích hợp AI và độ tin cậy**
- Lớp LLM đa nhà cung cấp: chuỗi tối đa 3 mô hình, thử lại khi quá tải, chuyển dự phòng, đo token và
  thời gian từng lượt; chẩn đoán và sửa các lỗi khiến chạy thật thất bại; giảm 38–53% token.
- Đo thời gian từng bước, khung tiến độ thật khi đọc hợp đồng, XAI (vết đánh giá, khoản bị loại,
  nguồn dữ liệu báo cáo), script đánh giá kết luận / recall / báo oan / grounding / độ trễ.

**Tính năng mở rộng**
- Trợ lý hỏi đáp theo từng hợp đồng (kiểm nguồn và con số bằng code).
- Đăng nhập Google, CSDL (SQLAlchemy + Alembic, mã hoá cột), lịch sử phân tích tự xoá sau 90 ngày.
- Hợp đồng thuê nhà ở theo kiến trúc plugin `contract_type`: trích trường, quy tắc RR01–RR05, bẫy
  TR01–TR08, căn cứ nguyên văn Luật Nhà ở 2023 và BLDS 2015.

**Giao diện và triển khai**
- Khung ứng dụng, màn Kết quả, bong bóng trợ lý, lịch sử, màn kiểm tra hợp đồng thuê; cải thiện UI/UX
  và hiệu ứng các màn Tải lên / Kiểm tra số liệu / Kết quả.
- Deploy lên https://constractverify.online: Docker Compose, Caddy (HTTPS), Postgres, sao lưu tự động.

---

## Hưng - Computer Vision

**Tiếp nhận và đọc hợp đồng**
- `ingest`: nhận ảnh/PDF, chuyển PDF thành ảnh và đọc lớp chữ, xoay theo EXIF, đọc HEIC, nén ảnh,
  kiểm tra độ nét (Laplacian) và lóa, giới hạn số trang và dung lượng.
- `extraction`: prompt Vision LLM, parse theo schema, hậu xử lý số tiền tiếng Việt ("10tr",
  "mười triệu đồng", "2.000đ/triệu/ngày"), so số với chữ, quét số tiền chưa được giải thích,
  danh sách trường thiếu, che CCCD và số điện thoại.
- Đọc theo từng trang (Vision theo trang) kèm nguồn gốc từng giá trị (XAI đầu vào); khôi phục khi
  AI trả sai schema hoặc thiếu bằng chứng; xử lý timeout và cảnh báo lóa.

**Phân loại và xác nhận**
- `classify`: bảng quyết định loại hợp đồng, loại bên cho vay, phạm vi áp dụng luật.
- `confirm`: kiểm tra chéo phía server, suy ra tiền thực nhận khi thiếu, mở rộng lịch trả, tạo
  `ConfirmedLoanInfo` có version + hash, lịch sử xác nhận; bắt buộc duyệt các trường then chốt và
  quyết định cho mọi khoản tiền chưa giải thích.
- Tri thức phần đầu vào: từ điển tên khoản tiền, đơn vị tiền, mẫu dữ liệu cá nhân, phạm vi, câu hiển thị.

**Giao diện**
- Màn Tải lên (kéo thả, sắp thứ tự, chọn loại bên cho vay, nén ảnh phía trình duyệt) và màn Kiểm tra
  số liệu (chia đôi bản gốc – số liệu, trình xem tài liệu có zoom và tô vùng nguồn, trình sửa nháp).
- Nhận diện thương hiệu **CVfy**, trang chủ tương tác, tông màu workspace, hiệu ứng, bố cục câu trích
  và phần giải thích.

**Dữ liệu và kiểm thử**
- Bộ hợp đồng mẫu, đáp án trích xuất, quy trình chụp ảnh đánh giá; kiểm thử và sửa lỗi trên các
  mẫu hợp đồng thật nhiều trang; cấu hình chuỗi dự phòng nhà cung cấp và kiểm tra kết nối.

---

## Làm chung

- Chốt data contracts, chữ ký hàm giữa các module, bộ fixture có đáp án ngày đầu.
- Review chéo mọi thay đổi ở `contracts/` và `pipeline/`.
- Kiểm thử thật trên hợp đồng mẫu, sửa lỗi theo kết quả đánh giá.

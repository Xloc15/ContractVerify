# ContractVerify (CVfy) — Tổng quan sản phẩm

> Trợ lý AI đọc và phân tích **hợp đồng vay** và **hợp đồng thuê nhà ở** trước khi ký.
> Chủ đề dự thi: **Chống lừa đảo** (chính), **Trợ lý AI** (phụ).
> Sản phẩm trực tuyến: **https://constractverify.online**

**Thông điệp:** *Kẻ cho vay có thể đổi tên gọi khoản tiền, nhưng không giấu được dòng tiền thật.*

---

## 1. Vấn đề

Tín dụng đen và cho vay nặng lãi hiếm khi ghi thẳng mức lãi cao. Chúng dùng các thủ đoạn:

| Thủ đoạn | Ví dụ |
|---|---|
| Khấu trừ trước khi giải ngân | Giấy ghi vay 10 triệu, người vay thực nhận 8 triệu |
| Phí trá hình | "Phí hồ sơ", "phí tư vấn", "phí bảo hiểm", "tiền giữ chỗ" |
| Gộp lãi vào gốc | Số tiền trên giấy đã cộng sẵn tiền lãi |
| Lãi theo ngày / góp ngày | "2.000đ/triệu/ngày" che giấu mức lãi năm hàng trăm phần trăm |
| Phạt chồng phạt | Lãi chậm trả cao kèm phạt vi phạm trên cùng một khoản |
| Đòi nợ xâm phạm riêng tư | Liên hệ người thân, giữ CCCD bản gốc |

Người vay thường đang cần tiền gấp, không tự tính được lãi suất thực và chỉ phát hiện ra bẫy khi
đã ký. Với hợp đồng thuê nhà, rủi ro thường nằm ở tiền cọc, điều kiện mất cọc, quyền đơn phương
lấy lại nhà hay tăng giá của chủ nhà.

## 2. Người dùng

| Vai trò | Nhu cầu |
|---|---|
| Cá nhân sắp ký hợp đồng vay dân sự, vay cầm đồ, vay qua app, giấy vay tay; người đi thuê nhà | Biết nhanh có nên ký không, vì sao, cần hỏi lại điều gì |
| Tư vấn viên trợ giúp pháp lý, bảo vệ người tiêu dùng; chuyên viên compliance fintech | Giảm thời gian đọc và tra cứu, tập trung vào ca cần phán đoán |

Góc nhìn *Future Workspace*: AI làm phần đọc, trích xuất, tính toán, tra cứu lặp lại; **con người
xác nhận số liệu và quyết định** (human-in-the-loop).

## 3. Giải pháp

Người dùng tải ảnh hoặc PDF hợp đồng lên web, đi qua 3 bước **Tải lên → Kiểm tra số liệu → Kết quả**:

1. **Đọc hợp đồng**: PDF có lớp chữ thì dùng chữ có sẵn; ảnh chụp thì AI đọc từng trang. AI trích
   số liệu kèm **câu trích nguyên văn** và trang nguồn.
2. **Người dùng đối chiếu**: màn Kiểm tra số liệu đặt bản gốc cạnh từng giá trị; người dùng xác nhận
   hoặc sửa. Hệ thống chỉ tính trên dữ liệu đã được xác nhận.
3. **Tính toán bằng code**: lãi suất thực của khoản vay (kể cả phần lãi ngụy trang thành phí, khấu
   trừ trước giải ngân), so với ngưỡng luật; với hợp đồng thuê: cọc bằng mấy tháng tiền thuê, thời
   hạn báo trước, thời hạn hoàn cọc.
4. **Rà soát điều khoản**: AI đối chiếu điều khoản với danh mục bẫy và kho luật đã lọc, chạy nền song
   song trong lúc người dùng kiểm tra số liệu.
5. **Báo cáo dễ hiểu**: kết luận một câu, số liệu chính, từng điểm cần chú ý kèm giải thích – câu
   trích – căn cứ luật, câu hỏi nên hỏi lại bên kia.
6. **Trợ lý hỏi đáp** về chính hợp đồng đó; mọi câu trả lời được code kiểm nguồn và con số.

### Kết luận và loại phát hiện

| Kết luận tổng | Ý nghĩa |
|---|---|
| ✅ An toàn | Không thấy dấu hiệu bất thường trong phạm vi rà soát |
| ⚠️ Cần cân nhắc | Có điều khoản bất lợi hoặc vượt ngưỡng cần làm rõ |
| ❌ Rủi ro cao | Dấu hiệu tín dụng đen / cho vay lãi nặng |
| ❓ Chưa đủ căn cứ | Thiếu dữ liệu, ngoài phạm vi, hoặc cần xác minh |

| Loại phát hiện | Cách trình bày |
|---|---|
| ⚖️ Rủi ro pháp lý | Điều khoản + căn cứ + mức độ chắc chắn |
| ⚠️ Điều khoản bất lợi | Tác động + câu hỏi cần làm rõ |
| 🚨 Dấu hiệu tín dụng đen / lừa đảo | Cảnh báo mạnh + khuyến nghị hành động; không kết luận có tội |

## 4. Tính năng chính

| Nhóm | Tính năng |
|---|---|
| Tải lên | Ảnh JPG/PNG/HEIC hoặc PDF; kéo thả, chọn tệp, dán ảnh; sắp xếp trang; tối đa 10 tệp / 10 trang / 30 MB; cảnh báo ảnh mờ, lóa |
| Loại hợp đồng | Hợp đồng vay tiền (chọn loại bên cho vay) · Hợp đồng thuê nhà ở |
| Tiến độ | Khung tiến độ thật: đang đọc trang nào, bước nào, thời gian từng bước, có chuyển dịch vụ dự phòng không |
| Kiểm tra số liệu | Bản gốc cạnh từng giá trị; tích xanh = có trong hợp đồng / đã xác nhận, cam = cần đối chiếu, xám = hợp đồng không ghi; xác nhận bản chất từng khoản tiền |
| Kết quả | Kết luận, số liệu chính ("gấp X lần mức cho phép"), điểm cần chú ý kèm câu trích và căn cứ, câu hỏi nên hỏi lại, phạm vi rà soát |
| Trợ lý hỏi đáp | Bong bóng "Hỏi về hợp đồng này"; câu gợi ý; trả lời kèm nguồn mở được (câu gốc, đoạn luật, thuật ngữ) |
| Tài khoản, lịch sử | Đăng nhập Google (không bắt buộc); lưu chủ động có đồng ý riêng; mã hoá; không lưu ảnh; tự xoá sau 90 ngày |
| Quyền riêng tư | Phiên khách tự xoá sau 30 phút; nút "Xóa dữ liệu phiên này"; che CCCD, số điện thoại trước khi gửi AI và ghi log |

## 5. Điểm khác biệt

- **Nhìn bản chất kinh tế, không đọc theo câu chữ**: mọi khoản bên vay trả cho bên cho vay, không
  hoàn lại, không phát sinh do vi phạm đều được tính vào chi phí vay, dù mang tên gì.
- **Cái gì đo đếm được thì code làm**: AI chỉ đọc, phân loại và diễn đạt; mọi phép tính dùng `Decimal`.
- **Giải thích được (XAI)**: mỗi con số truy ngược được về câu trong hợp đồng; mỗi căn cứ truy ngược
  được về đoạn luật trong kho; câu trích do code cắt nguyên văn, không do AI viết lại.
- **Không báo oan**: phân loại hợp đồng trước khi áp luật (không áp trần 20%/năm cho tổ chức tín
  dụng); vùng xám quanh ngưỡng; quy tắc chưa được người có chuyên môn luật duyệt chỉ được cảnh báo ⚠️.
- **Chống lỗi dịch vụ AI**: chuỗi tối đa 3 mô hình, tự thử lại khi quá tải, tự chuyển bên dự phòng.

## 6. Phạm vi và giới hạn

| Trong phạm vi | Ngoài phạm vi (dừng sớm, báo ❓ kèm lý do) |
|---|---|
| Hợp đồng vay dân sự tiếng Việt: giữa cá nhân, cầm đồ, giấy vay tay, app vay không phải tổ chức tín dụng | Hợp đồng của tổ chức tín dụng / công ty tài chính (luật chuyên ngành) |
| Hợp đồng thuê nhà ở | Đặt cọc mua bán nhà đất (hướng phát triển) |
| Ảnh, PDF; có thể có chữ viết tay | Tệp Word (lưu thành PDF rồi tải lên) |

- Kho luật đã trỏ nguồn chính thức nhưng **chưa được người có chuyên môn luật duyệt**; vì vậy các
  quy tắc giữ `verified: false`, mức cảnh báo được giới hạn và báo cáo ghi rõ điều này.
- ContractVerify là **công cụ cảnh báo sớm**, không thay thế luật sư hay cơ quan có thẩm quyền.

## 7. Hướng phát triển

- Hợp đồng đặt cọc mua nhà đất (cùng khuôn plugin theo loại hợp đồng).
- Người có chuyên môn luật duyệt kho luật để nâng mức kết luận; quản lý hiệu lực văn bản.
- Hiển thị các bước đánh giá của từng phát hiện; câu phản thực tế ("nếu… thì…").
- Phát hiện tẩy xoá, sửa số trên ảnh.
- Mạng lưới cảnh báo chung về mẫu hợp đồng bẫy; dashboard rà soát hàng loạt cho compliance.

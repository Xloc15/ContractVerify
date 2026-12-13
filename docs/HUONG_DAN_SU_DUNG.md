# ContractVerify (CVfy) — Hướng dẫn sử dụng

**Trợ lý AI đọc hợp đồng vay và hợp đồng thuê nhà trước khi ký:** tính lãi suất thực (kể cả phí trá
hình, khấu trừ trước), chỉ ra điều khoản bất lợi, dấu hiệu tín dụng đen, kèm căn cứ luật.

| | |
|---|---|
| **Link sản phẩm** | **https://constractverify.online** (dùng trên trình duyệt máy tính: Chrome, Edge) |
| **Tài khoản** | **Không cần đăng nhập** để phân tích và hỏi trợ lý. Đăng nhập Google (bất kỳ tài khoản nào) chỉ cần để lưu lịch sử |
| **Hợp đồng để thử** | Ảnh/PDF hợp đồng vay hoặc thuê nhà tiếng Việt; mẫu có sẵn trong mã nguồn: `backend/tests/contract_test/` |

## Các bước

1. **Bắt đầu** — Mở link, bấm **Bắt đầu kiểm tra**.
2. **Tải lên** — Kéo thả, chọn tệp hoặc dán ảnh (JPG, PNG, HEIC, PDF; tối đa 10 trang / 30 MB), sắp
   đúng thứ tự trang. Chọn **Loại hợp đồng**: *Hợp đồng vay tiền* (chọn thêm loại bên cho vay) hoặc
   *Hợp đồng thuê nhà ở*. Tick đồng ý gửi tệp, bấm **Phân tích hợp đồng**.
3. **Chờ đọc** — Khung tiến độ cho biết hệ thống đang đọc trang nào, ở bước nào. PDF có chữ khoảng
   5–20 giây, ảnh chụp lâu hơn. Không tải lại trang trong lúc chờ.
4. **Kiểm tra số liệu** — Đối chiếu từng giá trị với bản gốc bên trái (bấm vào giá trị để xem câu
   trích và trang nguồn). Tích xanh = có trong hợp đồng / đã xác nhận · cam = cần đối chiếu lại ·
   xám = hợp đồng không ghi. Sửa nếu sai, xác nhận bản chất các khoản tiền, rồi bấm **Xem báo cáo**.
5. **Xem kết quả** — Kết luận (✅ An toàn · ⚠️ Cần cân nhắc · ❌ Rủi ro cao · ❓ Chưa đủ căn cứ), số
   liệu chính (lãi suất thực, "gấp X lần mức cho phép"), các điểm cần chú ý kèm giải thích – câu
   trích – căn cứ luật, và câu hỏi nên hỏi lại bên kia.
6. **Hỏi trợ lý** — Bấm bong bóng **Hỏi về hợp đồng này** ở góc phải, chọn câu gợi ý hoặc tự hỏi.
   Mỗi câu trả lời có nguồn mở được (câu trong hợp đồng, điều luật).
7. **Lưu hoặc xoá** — Đăng nhập Google, tick đồng ý → **Lưu vào lịch sử** (xem lại ở mục Lịch sử,
   tự xoá sau 90 ngày, không lưu ảnh). Hoặc bấm **Xóa dữ liệu phiên này**; phiên khách tự xoá sau 30 phút.

## Lưu ý

- Nếu dịch vụ AI quá tải, hệ thống tự thử lại và chuyển dự phòng; việc đọc có thể mất vài phút.
- Hợp đồng của ngân hàng / công ty tài chính nằm ngoài phạm vi (luật chuyên ngành), hệ thống báo ❓.
- ContractVerify là **công cụ cảnh báo sớm**, không thay thế luật sư hay cơ quan có thẩm quyền.

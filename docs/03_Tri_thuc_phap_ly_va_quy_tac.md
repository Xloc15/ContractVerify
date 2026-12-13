# ContractVerify — Tri thức pháp lý, quy tắc và danh mục bẫy

Toàn bộ tri thức là dữ liệu (YAML/JSON) trong `knowledge/`, nạp và kiểm chéo lúc khởi động: mọi
`chunk_id` được tham chiếu phải tồn tại và đúng phạm vi; mọi mã có thể sinh ra phải có câu hiển thị.
Thiếu là backend không khởi động.

## 1. Kho văn bản pháp luật (`legal_chunks.jsonl`, 33 đoạn)

| Văn bản | Phần dùng | Phạm vi |
|---|---|---|
| Bộ luật Dân sự 2015 (91/2015/QH13) | Điều 463, 466, 468, 470, 418 | Hợp đồng vay |
| Bộ luật Hình sự 2015 sửa đổi 2017 | Điều 201 (cho vay lãi nặng) | Hợp đồng vay |
| Nghị quyết 01/2021/NQ-HĐTP | Hướng dẫn Điều 201, cách tính thu lợi bất chính | Hợp đồng vay |
| Nghị quyết 01/2019/NQ-HĐTP | Lãi, lãi suất, phạt vi phạm | Hợp đồng vay |
| Luật Bảo vệ quyền lợi người tiêu dùng 2023 | Điều 23, 25 (hợp đồng theo mẫu) | Hợp đồng vay |
| Luật Nhà ở 2023 (27/2023/QH15) | Điều 163, 164, 170–173 — **nguyên văn** | Thuê nhà ở |
| Bộ luật Dân sự 2015 | Điều 328, 418, 428, 472, 474, 477–479, 481, 482 — **nguyên văn** | Thuê nhà ở |

Mỗi đoạn tương ứng một điều/khoản, có metadata `pham_vi`, `chu_de`, `url_nguon` trỏ văn bản chính
thức. Truy xuất: lọc metadata theo loại hợp đồng và chủ đề, rồi đưa toàn bộ đoạn còn lại vào ngữ
cảnh (kho nhỏ nên không cần tìm kiếm vector).

## 2. Cổng kiểm duyệt pháp lý

- Mỗi quy tắc có cờ `verified`. **Chỉ quy tắc `verified: true` mới được phát ⚖️ rủi ro pháp lý**;
  chưa duyệt chỉ được phát ⚠️ kèm câu hỏi cần làm rõ.
- AI chỉ được đặt trạng thái `approve_pending_human`; `verified_by` phải là người có chuyên môn
  pháp lý, kèm ngày và bằng chứng duyệt.
- Hiện toàn bộ quy tắc giữ `verified: false`. Hợp đồng thuê: mọi phát hiện tối đa ⚠️, kết luận tối
  đa "Cần cân nhắc"; báo cáo ghi rõ điều này.

## 3. Quy tắc hợp đồng vay (code, `rules.yaml`)

| Mã | Nội dung | Căn cứ |
|---|---|---|
| R-RATE-CAP | Trần lãi 20%/năm | BLDS Đ.468 k1 |
| R-CRIMINAL-MULT | Gấp ≥ 5 lần mức tối đa (~100%/năm) là dấu hiệu cho vay lãi nặng | BLHS Đ.201, NQ 01/2021 |
| R-LATE-INTEREST | Lãi trên nợ gốc quá hạn ≤ 150% lãi trong hạn | BLDS Đ.466 k5 |
| R-BREACH-PENALTY | Phạt vi phạm chồng lãi chậm trả, phạt theo ngày | BLDS Đ.418, NQ 01/2019 |
| R-REQUIRED-FIELDS | Thiếu dữ liệu cần để phân tích (quy tắc sản phẩm, không phải căn cứ pháp lý) | `product_rules.yaml` |

**Ngưỡng theo `legal_rate`:**

| `legal_rate` / năm | Vùng | Đóng góp vào kết luận |
|---|---|---|
| ≤ 18% | Trong giới hạn | ✅ |
| 18–20% | Sát ngưỡng dưới | ✅ kèm ghi chú |
| 20–22% | Sát ngưỡng trên | ⚠️ (không bao giờ ✅ khi đã vượt trần) |
| 22–90% | Vượt trần | ⚠️ |
| 90–110% | Sát ngưỡng hình sự | ⚠️ kèm ghi chú cần tư vấn viên |
| ≥ 110% | Mức cho vay lãi nặng | ❌ |
| Không tính được | — | ❓ |

Kết luận về lãi bị giới hạn ở ⚠️ khi hợp đồng cần xác minh loại bên cho vay, hoặc khi kết luận phụ
thuộc giả định chưa chắc (ví dụ khoản cọc không rõ có hoàn lại không).

**Ví dụ:** giấy ghi vay 10 triệu, "phí hồ sơ" 2 triệu trừ ngay khi giải ngân, trả 10,3 triệu sau 92
ngày. Thực nhận 8 triệu, chi phí 2,3 triệu → `legal_rate` ≈ **114%/năm**, gấp ~5,7 lần mức tối đa;
`economic_rate` ≈ 8,88%/tháng. Kết luận ❌.

## 4. Danh mục bẫy hợp đồng vay (T01–T14, `traps.json`)

| Mã | Bẫy | Mã | Bẫy |
|---|---|---|---|
| T01 | Phí trá hình | T08 | Cấm hoặc phạt nặng khi trả trước hạn |
| T02 | Khấu trừ trước khi giải ngân | T09 | Bên cho vay đơn phương thay đổi điều kiện |
| T03 | Xác nhận đã nhận đủ dù thực nhận ít hơn | T10 | Tiền cọc, tiền giữ chỗ không rõ hoàn lại |
| T04 | Không ghi rõ mức lãi | T11 | Biện pháp đòi nợ xâm phạm riêng tư |
| T05 | Lãi theo ngày / góp ngày che giấu lãi năm | T12 | Giữ giấy tờ tuỳ thân bản gốc |
| T06 | Lãi chậm trả quá cao | T13 | Chuyển quyền sở hữu tài sản khi chậm trả |
| T07 | Phạt vi phạm chồng lên lãi chậm trả | T14 | Phí bên thứ ba bắt buộc do bên cho vay chỉ định |

## 5. Hợp đồng thuê nhà ở (`knowledge/rental/`)

**Quy tắc do code kiểm:**

| Mã | Nội dung |
|---|---|
| RR01 | Tiền cọc trên 3 tháng tiền thuê (ngưỡng sản phẩm, không phải quy định pháp luật) |
| RR02 | Chưa ghi khi nào được hoàn cọc |
| RR03 | Bên thuê phải báo trước lâu hơn chủ nhà |
| RR04 | Thời gian báo trước khi trả nhà dài hơn 30 ngày |
| RR05 | Hợp đồng chưa ghi thời hạn thuê |

**Bẫy điều khoản do AI rà soát (TR01–TR08):** chủ nhà lấy lại nhà ngoài trường hợp luật cho phép;
tự ý tăng giá trong thời hạn; mất toàn bộ cọc khi trả nhà sớm dù đã báo trước; bên thuê tự sửa mọi
hư hỏng; cắt điện nước, khoá cửa, giữ đồ để ép trả tiền; giá điện nước, dịch vụ không rõ; hợp đồng
tự chấm dứt khi chủ nhà bán nhà hoặc qua đời; phạt quá mức khi trả nhà sớm.

## 6. Phân loại trước khi áp luật

Code (bảng quyết định) kết hợp lựa chọn của người dùng và tín hiệu trích từ hợp đồng (tên bên cho
vay, mã số doanh nghiệp, giấy phép):

- Không phải hợp đồng vay, hoặc bên cho vay là tổ chức tín dụng / công ty tài chính → dừng sớm, ❓
  "ngoài phạm vi", không tốn lượt gọi AI phân tích.
- Lựa chọn người dùng và nội dung mâu thuẫn → "cần xác minh", chặn kết luận dựa trên trần 20%.

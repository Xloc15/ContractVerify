# ContractVerify — Vận hành và triển khai

## 1. Môi trường chạy thật

- Địa chỉ: **https://constractverify.online**
- Máy chủ: AWS Lightsail Singapore, Ubuntu 24.04, 2 GB RAM / 2 vCPU.
- Docker Compose 3 container:

```
Trình duyệt ──HTTPS──► web (Caddy: HTTPS Let's Encrypt tự gia hạn, file tĩnh React, proxy /api)
                          └──► backend (FastAPI, đúng 1 worker) ──► db (Postgres 16)
```

- Frontend gọi `/api` cùng tên miền nên không cần CORS; cookie đăng nhập hoạt động sẵn.
- Backend chạy **1 worker** vì phiên phân tích nằm trong RAM.
- Chỉ mở cổng 22/80/443; Postgres không mở ra Internet. `/api/dev/*` và đăng nhập thử bị tắt khi
  `APP_ENV` khác `dev`.

## 2. Triển khai

File trong `deploy/` và `docker-compose.prod.yml`:

| File | Việc |
|---|---|
| `server-setup.sh` | Cài Docker, swap 2 GB, tự cập nhật bảo mật |
| `.env.production.example` | Mẫu cấu hình: tên miền, email ACME, mật khẩu Postgres, khoá mã hoá lịch sử, API key, Google OAuth |
| `deploy.sh` | Build và khởi động lại các container |
| `backup.sh` | Sao lưu Postgres (cron 3 giờ sáng, giữ 14 bản) |
| `backend.Dockerfile`, `web.Dockerfile`, `Caddyfile` | Image backend, image web (build React + Caddy) |

Cập nhật phiên bản: merge vào `main`, trên máy chủ chạy `sh deploy/deploy.sh`. Migration CSDL tự
chạy khi backend khởi động.

Google OAuth: thêm `https://constractverify.online` vào *Authorized JavaScript origins*,
`https://constractverify.online/api/auth/google/callback` vào *Authorized redirect URIs*, và
*Publish app* để mọi tài khoản Google đăng nhập được (scope chỉ `openid email profile`).

## 3. Cấu hình chính (`.env`)

| Biến | Ý nghĩa |
|---|---|
| `GEMINI_API_KEY` | Bắt buộc khi chạy thật |
| `FOSTA_API_KEY` | Tuỳ chọn, dự phòng cuối |
| `VISION_LLM`, `TEXT_LLM` | Chuỗi `bên:model`, tối đa 3 mục |
| `EXTRACTION_TRANSPORT` | `vision_pages` (mặc định) |
| `LLM_PROVIDER`, `EXTRACTION_MODE` | `real` / `fake` + `fixture` (giả lập) |
| `DATABASE_URL` | Trống = SQLite `data/`; chạy thật = Postgres |
| `HISTORY_ENCRYPTION_KEY` | Bắt buộc khi `APP_ENV` khác `dev` |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Đăng nhập Google |
| `APP_ENV`, `AUTH_DEV_LOGIN` | `dev` + `true` bật nút đăng nhập thử khi phát triển |

Không bao giờ commit `.env`. Sao lưu `HISTORY_ENCRYPTION_KEY`: mất khoá thì không đọc lại được lịch sử.

## 4. Quan sát và xử lý sự cố

- Log JSON: mã lỗi, nhà cung cấp AI, thời gian, token từng lượt gọi; không ghi key hay nội dung hợp đồng.
- `GET /api/health` → `{"status":"ok"}`; `GET /api/sessions/{id}/timings` → thời gian từng bước.

| Hiện tượng | Xử lý |
|---|---|
| Đọc hợp đồng lâu, nhật ký báo "quá tải" / "chuyển dự phòng" | Gemini quá tải, hệ thống đang thử lại hoặc dùng dự phòng; chờ hoặc thử lại sau |
| `LLM_CHAIN_TOO_LONG` | Chuỗi có hơn 3 mô hình |
| `HISTORY_KEY_MISSING` | Chạy thật mà chưa đặt khoá mã hoá lịch sử |
| `LLM_AUTH_ERROR` / `LLM_ALL_PROVIDERS_FAILED` | Key sai, hoặc mọi bên đều hết hạn mức |
| `502 Bad Gateway` | Backend chưa khởi động xong hoặc lỗi cấu hình: `docker compose ... logs backend` |
| `redirect_uri_mismatch` | Địa chỉ mở app không khớp URI đã khai báo với Google |

## 5. Lưu ý quyền riêng tư

Hợp đồng chứa thông tin cá nhân. Khi phục vụ người dùng thật nên dùng gói Gemini API trả phí (không
dùng dữ liệu để huấn luyện) và cập nhật chính sách quyền riêng tư tương ứng.

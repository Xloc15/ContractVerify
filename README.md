# ContractVerify (CVfy)

Trợ lý AI đọc và phân tích **hợp đồng vay** và **hợp đồng thuê nhà ở** trước khi ký. Người dùng tải ảnh
hoặc PDF hợp đồng lên, hệ thống trích số liệu kèm câu trích nguyên văn, **tính lãi suất thực bằng code**
(kể cả phí trá hình, khấu trừ trước giải ngân), đối chiếu quy định pháp luật, chỉ ra điều khoản bất lợi
và dấu hiệu tín dụng đen, giải thích dễ hiểu và có **trợ lý hỏi đáp** về chính hợp đồng đó.

- **Sản phẩm trực tuyến:** https://constractverify.online 
- **Chủ đề:** Chống lừa đảo, Trợ lý AI 
- **Tài liệu:** [`docs/`](docs/README.md) · Hướng dẫn sử dụng: [`docs/HUONG_DAN_SU_DUNG.md`](docs/HUONG_DAN_SU_DUNG.md)

> ContractVerify là công cụ cảnh báo sớm, không thay thế luật sư hay cơ quan có thẩm quyền.

---

## 1. Cách chạy

### Cách A — Chạy trên máy (dev)

Cần **Python 3.12+**, **Node.js 20+** và một **API key Gemini** (miễn phí tại https://aistudio.google.com/apikey).
Chạy ở thư mục gốc repo:

```bash
# 1. Cài thư viện (lần đầu)
python -m venv .venv
.venv\Scripts\activate                 # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cd frontend && npm install && cd ..

# 2. Cấu hình (lần đầu): mở .env, dán key vào GEMINI_API_KEY=
copy .env.example .env                 # macOS/Linux: cp .env.example .env
```

```bash
# 3. Terminal 1 — backend (http://localhost:8000)
.venv\Scripts\activate
cd backend
python -m uvicorn app.main:app --reload --port 8000 --env-file ../.env
```

```bash
# 4. Terminal 2 — frontend (http://localhost:5173)
cd frontend
npm run dev
```

Mở **http://localhost:5173**. Hợp đồng mẫu để thử: `backend/tests/fixtures/cases/*/images/`.
Không cần dựng CSDL: backend tự tạo SQLite trong `data/`. Muốn thử đăng nhập không cần Google, đặt
`AUTH_DEV_LOGIN=true` trong `.env`.

**Không có API key?** Đặt `LLM_PROVIDER=fake` và `EXTRACTION_MODE=fixture` trong `.env`: hệ thống trả kết
quả soạn sẵn cho các ảnh mẫu hợp đồng vay, không gọi AI.

### Cách B — Docker (giống môi trường chạy thật)

```bash
cp deploy/.env.production.example .env.production    # điền tên miền, mật khẩu, khoá, API key
docker compose --env-file .env.production -f docker-compose.prod.yml up -d --build
```

Gồm 3 container: Caddy (HTTPS + giao diện), FastAPI, Postgres. Chi tiết: [`docs/05_Van_hanh_va_trien_khai.md`](docs/05_Van_hanh_va_trien_khai.md).

### Kiểm thử

```bash
cd backend && python -m pytest                       # 567 test, chạy offline
cd backend && ruff check . && lint-imports            # lint, quy tắc phụ thuộc module
cd frontend && npm test && npm run build              # test giao diện, kiểm tra kiểu + build
python evaluation/run.py                              # đo kết luận, recall bẫy, báo oan, grounding
```

---

## 2. Công nghệ sử dụng

| Phần | Công nghệ |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic, kiến trúc modular monolith (9 module theo luồng + chat + thuê nhà) |
| Xử lý ảnh / PDF | PyMuPDF (đọc lớp chữ, chuyển trang PDF), Pillow + pillow-heif, OpenCV (độ nét, lóa) |
| AI | Vision LLM đọc trang ảnh, Text LLM trích số liệu / rà soát điều khoản / hỏi đáp; RAG trên kho luật đã lọc theo phạm vi; chuỗi dự phòng tối đa 3 mô hình, tự thử lại khi quá tải |
| Tính toán | Python `Decimal`; lãi đơn trên dư nợ bình quân và XIRR (chia đôi khoảng) — toàn bộ bằng code, không do AI |
| Frontend | React 18, TypeScript, Vite, React Router; type API sinh từ OpenAPI |
| Lưu trữ | Phiên tạm trong RAM (30 phút); lịch sử: SQLAlchemy + Alembic, SQLite (dev) / Postgres 16 (chạy thật), mã hoá cột bằng Fernet |
| Đăng nhập | Google OAuth phía server (không lưu mật khẩu, email chỉ lưu hash) |
| Triển khai | Docker Compose, Caddy (HTTPS Let's Encrypt), AWS Lightsail |
| Kiểm thử | pytest, ruff, import-linter, Vitest, Testing Library |

---

## 3. Tài sản có sẵn

| Tài sản | Nguồn | Dùng cho |
|---|---|---|
| Văn bản pháp luật Việt Nam: BLDS 2015, BLHS 2015 (sửa đổi 2017), Luật Nhà ở 2023, Luật BVQLNTD 2023, NQ 01/2019/NQ-HĐTP, NQ 01/2021/NQ-HĐTP | Cổng thông tin Chính phủ (vanban.chinhphu.vn, datafiles.chinhphu.vn) và các trang đăng tải văn bản; đường dẫn từng đoạn trong `knowledge/legal_chunks.jsonl`, `knowledge/SOURCES.md` | Kho luật làm căn cứ trích dẫn |
| Phông chữ Be Vietnam Pro, Source Serif 4 | Google Fonts qua gói `@fontsource` (SIL Open Font License) | Giao diện |
| Bộ icon Lucide | `lucide-react` (ISC License) | Giao diện |
| Ảnh minh hoạ trang chủ (`frontend/public/images/*.jpg`) và logo CVfy | Nhóm cung cấp | Giao diện |

Hợp đồng mẫu trong `backend/tests/contract_test/` do nhóm tự soạn với thông tin giả, không dùng hợp đồng thật.
Danh mục bẫy, quy tắc, template câu chữ trong `knowledge/` do nhóm tự xây dựng.

---

## 4. Thư viện mã nguồn mở

**Backend (Python):** FastAPI (MIT), Uvicorn (BSD), Pydantic (MIT), python-multipart (Apache 2.0),
PyYAML (MIT), Pillow (MIT-CMU), pillow-heif (BSD), opencv-python-headless (Apache 2.0),
PyMuPDF (AGPL-3.0), OpenAI Python SDK (Apache 2.0, dùng làm client cho các API tương thích OpenAI),
httpx (BSD), python-dotenv (BSD), SQLAlchemy (MIT), Alembic (MIT), psycopg (LGPL-3.0),
cryptography (Apache 2.0 / BSD).
Phát triển: pytest (MIT), ruff (MIT), import-linter (BSD).

**Frontend (JavaScript):** React, React DOM (MIT), React Router (MIT), lucide-react (ISC),
@fontsource/be-vietnam-pro, @fontsource/source-serif-4 (OFL).
Phát triển: TypeScript (Apache 2.0), Vite + @vitejs/plugin-react (MIT), Vitest (MIT),
@testing-library/react, @testing-library/jest-dom (MIT), jsdom (MIT), openapi-typescript (MIT).

**Hạ tầng:** Docker, Caddy (Apache 2.0), PostgreSQL (PostgreSQL License).

---

## 5. Công cụ AI đã dùng

| Công cụ | Vai trò |
|---|---|
| **Google Gemini API** (Gemini flash-lite) | Trong sản phẩm: mô hình chính đọc ảnh trang hợp đồng, trích số liệu, rà soát điều khoản, trợ lý hỏi đáp |
| **Fosta API** (mô hình tương thích OpenAI) | Trong sản phẩm: dịch vụ dự phòng khi Gemini quá tải |
| **Claude Code** (Anthropic) | Trong quá trình phát triển: hỗ trợ viết code, review, viết test và tài liệu |

Mọi kết luận về con số và căn cứ pháp lý được tính và kiểm bằng code; AI chỉ đọc, phân loại và diễn đạt.

---

## 6. Cấu trúc thư mục

```
backend/      FastAPI: api/, contracts/, modules/, pipeline/, platform/; tests/ + 12 case mẫu có đáp án
frontend/     React: screens/, components/, api/, i18n/; public/ (logo, ảnh)
knowledge/    kho luật, danh mục bẫy, quy tắc, template, thuật ngữ (YAML/JSON)
evaluation/   script đo độ chính xác và thời gian
deploy/       Dockerfile, Caddyfile, script cài đặt / deploy / sao lưu
scripts/      kiểm tra API key, liệt kê mô hình, sinh dữ liệu
docs/         tài liệu sản phẩm và kỹ thuật
```

Nhóm: **Lộc** (Software Engineering) · **Hưng** (Computer Vision) — xem [`docs/06_Dong_gop_thanh_vien.md`](docs/06_Dong_gop_thanh_vien.md).

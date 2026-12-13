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

## 2. Kiến trúc

Backend là **modular monolith** (FastAPI): các module xử lý không gọi nhau, thứ tự chạy do `pipeline`
điều phối. Chi tiết: [`docs/02_Kien_truc_ky_thuat.md`](docs/02_Kien_truc_ky_thuat.md).

### 2.1. Triển khai

```mermaid
flowchart LR
    U["Trình duyệt"] -- HTTPS --> W
    subgraph Host["Máy chủ (Docker Compose · AWS Lightsail)"]
        W["web<br/>Caddy: HTTPS, file tĩnh React,<br/>proxy /api"] --> B["backend<br/>FastAPI (1 worker)"]
        B --> DB[("db<br/>Postgres 16<br/>lịch sử, tài khoản")]
        B -.-> T[["Phiên tạm<br/>RAM + thư mục tạm, xoá sau 30 phút"]]
    end
    B -- "VISION_LLM / TEXT_LLM" --> AI["Gemini flash-lite<br/>(dự phòng: Fosta)"]
    B -- OAuth --> G["Google OAuth"]
```

### 2.2. Luồng phân tích hợp đồng vay

AI chỉ **đọc** và **phân loại**; mọi con số, lãi suất, ngưỡng luật và kiểm tra trích dẫn đều do code.

```mermaid
flowchart TD
    UP["Tải ảnh / PDF"] --> I["0 · ingest<br/>chuẩn hoá ảnh, đọc lớp chữ PDF<br/><i>code</i>"]
    I --> E["1 · extraction<br/>đọc trang + trích số liệu kèm dòng nguồn<br/><i>VISION_LLM + TEXT_LLM</i>"]
    E --> C["2 · classify<br/>loại hợp đồng, bên cho vay, phạm vi luật<br/><i>code</i>"]
    C -- "chạy nền song song" --> CA["4b · clause_analysis<br/>rà soát điều khoản bất lợi<br/><i>TEXT_LLM + kho luật (RAG)</i>"]
    C --> CF["3 · confirm<br/>người dùng đối chiếu / sửa số liệu<br/><i>màn Kiểm tra</i>"]
    CF --> R["4a · rule_engine<br/>dòng tiền, lãi suất thực, so ngưỡng luật<br/><i>code thuần</i>"]
    R --> A["5 · aggregate<br/>gộp, kiểm chứng phát hiện, kết luận tổng<br/><i>code</i>"]
    CA --> A
    A --> X["6 · explain<br/>lời giải thích từ template<br/><i>code</i>"]
    X --> G["7 · output_guard<br/>kiểm lần cuối con số, trích dẫn, cụm từ cấm<br/><i>code</i>"]
    G --> RP["Màn Kết quả"]
    RP --> CH["chat<br/>hỏi đáp theo hợp đồng<br/><i>TEXT_LLM + code kiểm số</i>"]
    KB[("knowledge/<br/>kho luật, bẫy, quy tắc, template")] -.-> CA
    KB -.-> R
    KB -.-> X
```

Sửa số liệu ở màn Kiểm tra chỉ chạy lại từ `rule_engine` (toàn code, rất nhanh). Hợp đồng thuê nhà
(`modules/rental`) dùng chung bước đọc trang, báo cáo, chat và lịch sử, với trường và quy tắc riêng.

### 2.3. Phân lớp backend và quy tắc phụ thuộc

Các mũi tên là chiều `import` được phép; `import-linter` (`backend/.importlinter`) chặn mọi chiều khác.

```mermaid
flowchart TD
    API["api/<br/>route HTTP"] --> P["pipeline/<br/>điều phối, máy trạng thái phiên"]
    P --> M["modules/<br/>ingest · extraction · classify · confirm · rule_engine<br/>clause_analysis · aggregate · explain · output_guard · chat · rental<br/><b>độc lập, không import lẫn nhau</b>"]
    P --> PL["platform/<br/>llm · knowledge · storage · db · auth · observability"]
    API --> PL
    M --> PL
    API --> CT["contracts/<br/>Pydantic model dữ liệu giữa các lớp"]
    P --> CT
    M --> CT
    PL --> CT
```

Ràng buộc chính: `api` không gọi thẳng `modules`; `modules` không import `pipeline`, `api` hay
`platform.storage`; `platform` chỉ phụ thuộc `contracts`.

---

## 3. Công nghệ sử dụng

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

## 4. Tài sản có sẵn

| Tài sản | Nguồn | Dùng cho |
|---|---|---|
| Văn bản pháp luật Việt Nam: BLDS 2015, BLHS 2015 (sửa đổi 2017), Luật Nhà ở 2023, Luật BVQLNTD 2023, NQ 01/2019/NQ-HĐTP, NQ 01/2021/NQ-HĐTP | Cổng thông tin Chính phủ (vanban.chinhphu.vn, datafiles.chinhphu.vn) và các trang đăng tải văn bản; đường dẫn từng đoạn trong `knowledge/legal_chunks.jsonl`, `knowledge/SOURCES.md` | Kho luật làm căn cứ trích dẫn |
| Phông chữ Be Vietnam Pro, Source Serif 4 | Google Fonts qua gói `@fontsource` (SIL Open Font License) | Giao diện |
| Bộ icon Lucide | `lucide-react` (ISC License) | Giao diện |
| Ảnh minh hoạ trang chủ (`frontend/public/images/*.jpg`) và logo CVfy | Nhóm cung cấp | Giao diện |

Hợp đồng mẫu trong `backend/tests/contract_test/` do nhóm tự soạn với thông tin giả, không dùng hợp đồng thật.
Danh mục bẫy, quy tắc, template câu chữ trong `knowledge/` do nhóm tự xây dựng.

---

## 5. Thư viện mã nguồn mở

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

## 6. Công cụ AI đã dùng

| Công cụ | Vai trò |
|---|---|
| **Google Gemini API** (Gemini flash-lite) | Trong sản phẩm: mô hình chính đọc ảnh trang hợp đồng, trích số liệu, rà soát điều khoản, trợ lý hỏi đáp |
| **Fosta API** (mô hình tương thích OpenAI) | Trong sản phẩm: dịch vụ dự phòng khi Gemini quá tải |
| **Claude Code** (Anthropic) | Trong quá trình phát triển: hỗ trợ viết code, review, viết test và tài liệu |

Mọi kết luận về con số và căn cứ pháp lý được tính và kiểm bằng code; AI chỉ đọc, phân loại và diễn đạt.

---

## 7. Cấu trúc thư mục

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

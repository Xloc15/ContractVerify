"""Cấu hình đọc từ biến môi trường (xem .env.example)."""

import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default)


def _bool(name: str, default: str = "false") -> bool:
    return _env(name, default).strip().lower() in {"1", "true", "yes"}


@dataclass(frozen=True)
class Settings:
    app_env: str = field(default_factory=lambda: _env("APP_ENV", "prod"))
    """dev bật /api/dev/*. Mặc định prod: quên đặt biến thì không lộ endpoint phát triển."""
    llm_provider: str = field(default_factory=lambda: _env("LLM_PROVIDER", "fake"))
    """fake | real | replay. DEMO_MODE=true ép thành replay."""
    llm_backend: str = field(default_factory=lambda: _env("LLM_BACKEND", "openai"))
    """Vendor for real mode only: openai | gemini."""
    gemini_api_key: str = field(default_factory=lambda: _env("GEMINI_API_KEY"))
    gemini_vision_model: str = field(
        default_factory=lambda: _env("GEMINI_VISION_MODEL", "gemini-3.5-flash-lite")
    )
    gemini_text_model: str = field(
        default_factory=lambda: (
            _env("GEMINI_TEXT_MODEL") or _env("GEMINI_VISION_MODEL", "gemini-3.5-flash-lite")
        )
    )
    vision_timeout_s: float = field(default_factory=lambda: float(_env("VISION_TIMEOUT_S", "60")))
    extraction_transport: str = field(
        default_factory=lambda: _env("EXTRACTION_TRANSPORT", "compact")
    )
    """vision_pages | compact | legacy. Old replay caches retain their own format."""
    vision_image_models: str = field(default_factory=lambda: _env("VISION_IMAGE_MODELS"))
    vision_request_budget_s: float = field(
        default_factory=lambda: float(_env("VISION_REQUEST_BUDGET_S", "90"))
    )
    vision_request_max_calls: int = field(
        default_factory=lambda: int(_env("VISION_REQUEST_MAX_CALLS", "0"))
    )
    vision_concurrency: int = field(default_factory=lambda: int(_env("VISION_CONCURRENCY", "2")))
    extraction_mode: str = field(default_factory=lambda: _env("EXTRACTION_MODE", "fixture"))
    """fixture (trả extraction.json theo ảnh fixture) | real (gọi Vision LLM)."""
    demo_mode: bool = field(default_factory=lambda: _bool("DEMO_MODE"))
    session_ttl_min: int = field(default_factory=lambda: int(_env("SESSION_TTL_MIN", "30")))
    # Chuỗi LLM theo thứ tự ưu tiên, dạng "nhà_cung_cấp:model, nhà_cung_cấp:model, ..."
    # Bên đầu hết lượt/lỗi → tự chuyển bên sau (platform/llm/fallback.py).
    vision_llm: str = field(default_factory=lambda: _env("VISION_LLM"))
    """Module extraction (LLM #1, đọc ảnh)."""
    text_llm: str = field(default_factory=lambda: _env("TEXT_LLM"))
    """Module clause_analysis (LLM #2) và explain (LLM #3)."""
    llm_env: dict = field(
        default_factory=lambda: {
            k: v
            for k, v in os.environ.items()
            if k.endswith(("_API_KEY", "_BASE_URL", "_JSON_MODE", "_TIMEOUT_S", "_MAX_TOKENS"))
        }
    )
    """Key/base URL/chế độ JSON của từng nhà cung cấp: GROQ_API_KEY, VISION_GEMINI_API_KEY…"""
    llm_timeout_s: float = field(default_factory=lambda: float(_env("LLM_TIMEOUT_S", "60")))
    """Thời gian chờ tối đa cho một lần gọi API (chưa tính retry)."""
    llm_max_retries: int = field(default_factory=lambda: int(_env("LLM_MAX_RETRIES", "1")))
    """Số lần SDK tự thử lại khi lỗi mạng, timeout, 429, 5xx."""
    explain_use_llm: bool = field(default_factory=lambda: _bool("EXPLAIN_USE_LLM"))
    chat_max_questions: int = field(default_factory=lambda: int(_env("CHAT_MAX_QUESTIONS", "20")))
    """Số câu hỏi tối đa cho chatbot trong một phiên (giới hạn chi phí)."""
    clause_timeout_s: float = field(default_factory=lambda: float(_env("CLAUSE_TIMEOUT_S", "25")))
    knowledge_dir: Path = field(
        default_factory=lambda: Path(_env("KNOWLEDGE_DIR") or REPO_ROOT / "knowledge")
    )
    fixture_dir: Path = field(
        default_factory=lambda: Path(
            _env("FIXTURE_DIR") or REPO_ROOT / "backend/tests/fixtures/cases"
        )
    )
    replay_dir: Path = field(
        default_factory=lambda: Path(_env("REPLAY_DIR") or REPO_ROOT / "demo/cache/llm")
    )
    replay_synthetic_only: bool = field(default_factory=lambda: _bool("REPLAY_SYNTHETIC_ONLY"))
    record_replay: bool = field(default_factory=lambda: _bool("RECORD_REPLAY"))
    session_dir: Path = field(
        default_factory=lambda: Path(
            _env("SESSION_DIR") or Path(tempfile.gettempdir()) / "contractverify-sessions"
        )
    )

    # ── Tài khoản + lịch sử (ADR 0004) ──
    database_url: str = field(
        default_factory=lambda: (
            _env("DATABASE_URL")
            or f"sqlite:///{(REPO_ROOT / 'data' / 'contractverify.db').as_posix()}"
        )
    )
    """SQLite khi dev (file trong data/, đã gitignore); Postgres khi chạy thật:
    postgresql+psycopg://user:pass@host/db"""
    history_encryption_key: str = field(default_factory=lambda: _env("HISTORY_ENCRYPTION_KEY"))
    """Khóa Fernet mã hóa nội dung lịch sử. Trống + APP_ENV=dev → tự tạo file khóa trong data/."""
    history_retention_days: int = field(
        default_factory=lambda: int(_env("HISTORY_RETENTION_DAYS", "90"))
    )
    google_client_id: str = field(default_factory=lambda: _env("GOOGLE_CLIENT_ID"))
    google_client_secret: str = field(default_factory=lambda: _env("GOOGLE_CLIENT_SECRET"))
    google_redirect_uri: str = field(
        default_factory=lambda: _env(
            "GOOGLE_REDIRECT_URI", "http://localhost:5173/api/auth/google/callback"
        )
    )
    """Phải khớp "Authorized redirect URI" trong Google Cloud Console. Đi qua proxy của Vite để
    cookie đăng nhập nằm cùng origin với giao diện."""
    auth_dev_login: bool = field(default_factory=lambda: _bool("AUTH_DEV_LOGIN"))
    """Nút đăng nhập thử không cần Google; chỉ có hiệu lực khi APP_ENV=dev."""
    login_days: int = field(default_factory=lambda: int(_env("LOGIN_DAYS", "30")))

    @property
    def google_enabled(self) -> bool:
        return bool(self.google_client_id and self.google_client_secret)

    @property
    def dev_login_enabled(self) -> bool:
        return self.app_env == "dev" and self.auth_dev_login

    @property
    def provider(self) -> str:
        return "replay" if self.demo_mode else self.llm_provider


settings = Settings()

"""Điểm vào FastAPI. Router của từng phần được include tại đây (Phan_cong.md §4)."""

import asyncio
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from fastapi import FastAPI

from app.api.auth import auth_middleware
from app.api.routes.auth import router as auth_router
from app.api.routes.chat import router as chat_router
from app.api.routes.dev import router as dev_router
from app.api.routes.history import router as history_router
from app.api.routes.hung import router as hung_router
from app.api.routes.rental import router as rental_router
from app.api.routes.report import router as report_router
from app.api.routes.sessions import router as sessions_router
from app.config import Settings, settings
from app.pipeline.factory import build_pipeline
from app.platform.auth.google import GoogleOAuth
from app.platform.db import Database, resolve_key
from app.platform.observability.logging import setup as setup_logging


def build_database(config: Settings) -> Database:
    """CSDL tài khoản/lịch sử: chạy migration và dọn bản ghi quá hạn ngay khi khởi động."""
    key_file = Path(config.database_url.split("///", 1)[-1]).with_suffix(".key")
    if not config.database_url.startswith("sqlite") or ":memory:" in config.database_url:
        key_file = config.session_dir / "history.key"
    db = Database(
        config.database_url,
        resolve_key(config.history_encryption_key, config.app_env, key_file),
        retention_days=config.history_retention_days,
        login_days=config.login_days,
    )
    db.migrate()
    db.purge_expired()
    return db


def create_app(config: Settings = settings) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        setup_logging()
        pipeline = build_pipeline(config)  # knowledge sai → lỗi ngay, app không khởi động
        app.state.settings = config
        app.state.pipeline = pipeline
        app.state.intake_pipeline = pipeline  # port cho route của Hưng (contracts/intake_api.py)
        app.state.db = build_database(config)
        app.state.google = (
            GoogleOAuth(
                config.google_client_id, config.google_client_secret, config.google_redirect_uri
            )
            if config.google_enabled
            else None
        )

        async def expire_sessions():
            ticks = 0
            while True:
                await asyncio.sleep(10)
                await asyncio.to_thread(pipeline.store.purge_expired)
                ticks += 1
                if ticks % 360 == 0:  # mỗi giờ: xóa lịch sử quá hạn (mặc định 90 ngày)
                    await asyncio.to_thread(app.state.db.purge_expired)

        sweeper = asyncio.create_task(expire_sessions())
        try:
            yield
        finally:
            sweeper.cancel()
            with suppress(asyncio.CancelledError):
                await sweeper
            pipeline.executor.shutdown(wait=False, cancel_futures=True)
            pipeline.store.close()
            app.state.db.close()
            del app.state.pipeline, app.state.intake_pipeline, app.state.settings, app.state.db

    app = FastAPI(title="ContractVerify", version="0.1.0", lifespan=lifespan)
    app.include_router(sessions_router)
    app.include_router(hung_router)
    app.include_router(report_router)
    app.include_router(chat_router)
    app.include_router(auth_router)
    app.include_router(history_router)
    app.include_router(rental_router)
    app.middleware("http")(auth_middleware)
    if config.app_env == "dev":
        app.include_router(dev_router)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "env": config.app_env}

    return app


app = create_app()

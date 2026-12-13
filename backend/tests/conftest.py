import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from app.contracts.extraction import ExtractionResult
from app.platform.knowledge.loader import load_knowledge

# Importing app.main constructs its default session store. Keep test collection
# away from the running local application's uploads, including create_app defaults.
_test_sessions = TemporaryDirectory(prefix="contractverify-pytest-")
os.environ["SESSION_DIR"] = _test_sessions.name
# Tài khoản/lịch sử: CSDL trong bộ nhớ + khóa riêng cho test, không đụng data/ của máy dev.
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["HISTORY_ENCRYPTION_KEY"] = "VGVzdEtleUZvckNvbnN0cmFjdFZlcmlmeVB5dGVzdDE="

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def kb():
    """KnowledgeBase thật qua loader (gồm kiểm tra chéo), `kb.intake` như trước."""
    return load_knowledge(ROOT / "knowledge")


@pytest.fixture
def extracted():
    path = Path(__file__).parent / "fixtures/cases/case01_clean/extraction.json"
    return ExtractionResult.model_validate(json.loads(path.read_text(encoding="utf-8")))


@pytest.fixture(scope="session")
def pipeline_fixture(kb, tmp_path_factory):
    """Pipeline thật với FixtureCatalog + FakeLLM (không cần API key)."""
    from concurrent.futures import ThreadPoolExecutor

    from app.pipeline.fixtures import FixtureCatalog
    from app.pipeline.orchestrator import Pipeline
    from app.platform.storage.sessions import SessionStore

    executor = ThreadPoolExecutor(max_workers=2)
    yield Pipeline(
        kb=kb,
        store=SessionStore(tmp_path_factory.mktemp("sessions"), 30),
        executor=executor,
        catalog=FixtureCatalog(Path(__file__).parent / "fixtures/cases"),
    )
    executor.shutdown()

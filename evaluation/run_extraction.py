"""Standalone Hưng evaluation harness; not an application pipeline.
Run with backend/.venv/Scripts/python evaluation/run_extraction.py --mode replay.
Real mode uses the selected vendor key/model; see docs/05_Van_hanh_va_trien_khai.md.
"""

import argparse
import json
import os
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
# ruff: noqa: E402
from extraction_metrics import compare

from app.config import Settings
from app.contracts.extraction import ExtractionResult
from app.contracts.ingest import UploadedFile
from app.modules.extraction.service import run as extract
from app.modules.ingest.service import run as ingest
from app.pipeline.factory import llm_chain
from app.platform.knowledge.loader import load_knowledge


def main():
    # Terminal Windows mặc định không phải UTF-8: in tiếng Việt không bị lỗi mã hoá.
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["real", "replay"], default="replay")
    parser.add_argument(
        "--case", help="Run only this case folder (recommended for first real call)"
    )
    parser.add_argument("--backend", choices=["openai", "gemini"], default=None)
    parser.add_argument("--env-file", type=Path, default=ROOT / ".env")
    parser.add_argument("--dataset", type=Path, default=ROOT / "backend/tests/fixtures/cases")
    parser.add_argument("--output", type=Path, default=ROOT / "evaluation/results/extraction.json")
    args = parser.parse_args()
    load_dotenv(args.env_file, override=False)

    kb = load_knowledge(ROOT / "knowledge")
    client = None
    if args.mode == "real":
        config = Settings()
        if args.backend:
            model = (
                config.gemini_vision_model
                if args.backend == "gemini"
                else os.getenv("OPENAI_VISION_MODEL", "")
            )
            vendor = "gemini_native" if args.backend == "gemini" else "openai"
            env = dict(config.llm_env)
            if vendor == "openai" and not env.get("OPENAI_API_KEY"):
                env["OPENAI_API_KEY"] = os.getenv("LLM_API_KEY", "")
            config = replace(config, vision_llm=f"{vendor}:{model}", llm_env=env)
        client = llm_chain(config, "vision")
        if client is None:
            raise SystemExit("Chưa cấu hình VISION_LLM / API key")
    report = {
        "mode": args.mode,
        "backend": "configured-chain" if client else "replay",
        "model": client.model if client else "authored-replay",
        "is_real_accuracy_measurement": args.mode == "real",
        "cases": [],
    }
    for folder in sorted(args.dataset.iterdir()):
        if args.case and folder.name != args.case:
            continue
        if not (folder / "extraction.json").exists():
            continue
        expected = ExtractionResult.model_validate_json(
            (folder / "extraction.json").read_text(encoding="utf-8")
        )
        started = time.perf_counter()
        try:

            class ReplayClient:
                model = "authored-replay"

                def __init__(self, folder):
                    self.folder = folder

                def complete(self, *, response_model, **kwargs):
                    return response_model.model_validate_json(
                        (self.folder / "vision.json").read_text(encoding="utf-8")
                    )

            with tempfile.TemporaryDirectory(prefix="contractverify-evaluation-") as temporary:
                uploads = []
                for i, image in enumerate(sorted((folder / "images").iterdir())):
                    target = Path(temporary) / f"{i}{image.suffix}"
                    target.write_bytes(image.read_bytes())
                    uploads.append(UploadedFile(path=str(target), name=target.name))
                pages = ingest(uploads, list(range(len(uploads))))
                actual = extract(pages, client or ReplayClient(folder), kb)
            report["cases"].append(
                {
                    "case": folder.name,
                    "seconds": time.perf_counter() - started,
                    **compare(actual, expected),
                }
            )
        except Exception as exc:
            # Avoid logging response bodies, images, credentials or contract text.
            report["cases"].append(
                {"case": folder.name, "error": getattr(exc, "code", type(exc).__name__)}
            )
    if not report["cases"]:
        raise SystemExit("No evaluation cases found")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if any("error" in result for result in report["cases"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()

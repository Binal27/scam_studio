from __future__ import annotations
import json
import shutil
from pathlib import Path


def package_outputs(output_dir: str | Path = "outputs") -> str:
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    archive = root / "enfoldai_scam_awareness_bundle"
    result = shutil.make_archive(str(archive), "zip", root_dir=root)
    return result


def create_summary(analysis, adapted, output_dir: str | Path = "outputs") -> str:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "analysis_summary.json"
    payload = {
        "scam_analysis": analysis.model_dump(),
        "content": adapted.model_dump(),
        "brand": "EnfoldAI",
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(path)

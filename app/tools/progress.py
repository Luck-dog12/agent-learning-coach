"""进度的读取只在这一层发生。"""

import json
from pathlib import Path

from app.schemas import LearningProgress

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROGRESS_FILE = PROJECT_ROOT / "data" / "progress.json"


def load_progress() -> LearningProgress:
    """读取 JSON，并在返回前用 Pydantic 验证。"""
    raw_data = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
    return LearningProgress.model_validate(raw_data)


def get_progress_for_agent() -> dict:
    """只导出 Agent 回答所需字段，不暴露未来可能新增的私人字段。"""
    progress = load_progress()
    return progress.model_dump()
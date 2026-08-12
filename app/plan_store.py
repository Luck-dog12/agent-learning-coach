"""计划保存层：只接收 approved 草稿。"""

import json
from pathlib import Path

from app.schemas import LearningPlanDraft, PlanStatus

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PLAN_FILE = PROJECT_ROOT / "data" / "approved_plan.json"


def save_approved_plan(draft: LearningPlanDraft) -> None:
    if draft.status != PlanStatus.APPROVED:
        raise ValueError("计划未获用户确认，拒绝保存")

    # model_dump(mode="json") 会将 Enum 转换为可写入 JSON 的字符串。
    PLAN_FILE.write_text(
        json.dumps(draft.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

DRAFT_FILE = PROJECT_ROOT / "data" / "pending_draft.json"


def save_pending_draft(draft: LearningPlanDraft) -> None:
    if draft.status != PlanStatus.WAITING_FOR_APPROVAL:
        raise ValueError("只有等待确认的草稿可暂存")
    DRAFT_FILE.write_text(draft.model_dump_json(indent=2), encoding="utf-8")


def load_pending_draft() -> LearningPlanDraft | None:
    if not DRAFT_FILE.exists():
        return None
    return LearningPlanDraft.model_validate_json(DRAFT_FILE.read_text(encoding="utf-8"))
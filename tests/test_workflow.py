import pytest

from app.schemas import LearningPlanDraft, PlanStatus
from app.workflow import approve_draft, submit_draft


def make_draft() -> LearningPlanDraft:
    return LearningPlanDraft(
        goal="测试状态机",
        steps=["创建草稿", "提交确认"],
        estimated_minutes=20,
        learner_request="测试",
    )


def test_draft_must_wait_before_approval() -> None:
    with pytest.raises(ValueError, match="等待确认"):
        approve_draft(make_draft())


def test_normal_state_transition() -> None:
    waiting = submit_draft(make_draft())
    assert waiting.status == PlanStatus.WAITING_FOR_APPROVAL
    approved = approve_draft(waiting)
    assert approved.status == PlanStatus.APPROVED
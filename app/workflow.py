"""第 17 天：最小状态机。这里没有模型调用，先把业务流程写确定。"""

from app.schemas import LearningPlanDraft, PlanStatus
from app.plan_store import save_approved_plan

def save_draft(draft: LearningPlanDraft) -> LearningPlanDraft:
    """批准后才允许真正产生写入副作用。"""
    save_approved_plan(draft)
    return draft.model_copy(update={"status": PlanStatus.SAVED})

def submit_draft(draft: LearningPlanDraft) -> LearningPlanDraft:
    """草稿生成后必须等待用户批准，不能直接保存。"""
    if draft.status != PlanStatus.DRAFT:
        raise ValueError("只有 draft 状态可以提交审批")
    return draft.model_copy(update={"status": PlanStatus.WAITING_FOR_APPROVAL})


def approve_draft(draft: LearningPlanDraft) -> LearningPlanDraft:
    """用户明确确认后，状态才变为 approved；真正保存放到下一天。"""
    if draft.status != PlanStatus.WAITING_FOR_APPROVAL:
        raise ValueError("只有等待确认的草稿可以批准")
    return draft.model_copy(update={"status": PlanStatus.APPROVED})



if __name__ == "__main__":
    draft = LearningPlanDraft(
        goal="完成第 17 天 Workflow",
        steps=["定义状态", "运行状态转换"],
        estimated_minutes=30,
        learner_request="我每天学习 30 分钟",
    )
    waiting = submit_draft(draft)
    print(waiting.status)  # waiting_for_approval
    approved = approve_draft(waiting)
    print(approved.status)  # approved
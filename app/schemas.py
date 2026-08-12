"""系统内流动的数据结构都在这里定义。"""

from pydantic import BaseModel, Field, field_validator
from enum import Enum

class LearningProgress(BaseModel):
    learner_name: str = Field(min_length=1, max_length=30)
    current_day: int = Field(ge=1, le=25)#ge大于等于，le小于等于
    completed_days: list[int] = Field(default_factory=list)#默认空列表，()常用的推荐写法
    next_task: str = Field(min_length=1, max_length=200)

    @field_validator("completed_days")
    @classmethod
    def completed_days_must_be_valid(cls, days: list[int]) -> list[int]:
        # 进度应为正数、去重并排序，避免 JSON 中出现 [3, 3, -1]。
        if any(day < 1 or day > 25 for day in days):#days即为传入的completed_days列表
            raise ValueError("completed_days 只能包含 1 到 25 之间的天数")
        return sorted(set(days))


class DailyPlan(BaseModel):
    goal: str = Field(min_length=1, max_length=120)
    steps: list[str] = Field(min_length=2, max_length=3)
    estimated_minutes: int = Field(ge=10, le=60)

class PlanStatus(str, Enum):
    DRAFT = "draft"
    WAITING_FOR_APPROVAL = "waiting_for_approval"
    APPROVED = "approved"
    SAVED = "saved"
    CANCELLED = "cancelled"


class LearningPlanDraft(DailyPlan):
    status: PlanStatus = PlanStatus.DRAFT
    learner_request: str = Field(min_length=1, max_length=500)
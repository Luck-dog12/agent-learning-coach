"""只生成和验证草稿；它不知道文件如何保存。"""

import json

from app.client import create_client
from app.config import get_settings
from app.schemas import LearningPlanDraft


def generate_plan_draft(learner_request: str) -> LearningPlanDraft:
    client = create_client()
    settings = get_settings()
    prompt = """
你是学习计划助手。只返回 json 对象，不要 Markdown。
字段：goal（字符串）、steps（2-3 条字符串）、estimated_minutes（10-60 整数）。
计划必须只覆盖一天能完成的任务。
"""
    response = client.chat.completions.create(
        model=settings.model,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": learner_request},
        ],
        response_format={"type": "json_object"},
    )
    raw_plan = json.loads(response.choices[0].message.content or "{}")

    # 模型只提供前三个字段；状态由业务代码指定为 DRAFT。
    return LearningPlanDraft.model_validate(
        {**raw_plan, "learner_request": learner_request}
    )
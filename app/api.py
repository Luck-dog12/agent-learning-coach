"""第 22 天：只暴露两个安全、清晰的 HTTP 接口。"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.agent import answer
from app.plan_generator import generate_plan_draft
from app.workflow import submit_draft

api = FastAPI(title="学习教练 Agent")


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)


class PlanRequest(BaseModel):
    learner_request: str = Field(min_length=1, max_length=500)


@api.post("/chat")
def chat(request: QuestionRequest) -> dict:
    # Agent 内部仍保持工具白名单；API 不会赋予它额外权限。
    return {"answer": answer(request.question)}


@api.post("/plans/draft")
def create_plan_draft(request: PlanRequest) -> dict:
    try:
        draft = submit_draft(generate_plan_draft(request.learner_request))
    except Exception as error:
        # 真实项目会按错误类型细分；此处先不给客户端暴露堆栈信息。
        raise HTTPException(status_code=400, detail=f"无法生成草稿：{error}") from error
    return draft.model_dump(mode="json")
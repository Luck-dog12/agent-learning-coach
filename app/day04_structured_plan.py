import json
import os

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError#L利用pydantic定义好表格的格式和填写要求，让AI严格按照这个表格返回数据

load_dotenv()


class DailyPlan(BaseModel):
    """我们期望的计划形状；模型的任意文本都不能绕过这层检查。"""

    goal: str = Field(description="今天唯一的学习目标")
    steps: list[str] = Field(description="2 到 3 条可执行步骤")
    estimated_minutes: int = Field(description="预计分钟数，范围 10 到 60")


client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url=os.environ["DEEPSEEK_API_BASE_URL"]
)

# DeepSeek 的 JSON 模式要求提示词中明确出现 json，并说明需要的字段。
system_prompt = """
你是学习计划助手。请只返回一个 json 对象，不要 Markdown，不要解释文字。
json 对象必须包含：goal（字符串）、steps（字符串数组，2 到 3 项）、estimated_minutes（10 到 60 的整数）。
"""

response = client.chat.completions.create(
    model=os.getenv("DEEPSEEK_MODEL"),
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": "我每天有 30 分钟，今天想学习 Agent 的工具调用。"},
    ],
    # 让服务端确保内容是合法 JSON；字段是否合理仍由 Pydantic 负责检查。
    #response_format={"type": "json_object"},
)

raw_json = response.choices[0].message.content or "{}"
print("模型原始 JSON：", raw_json)

try:
    # json.loads 把文本转 Python 字典；DailyPlan 再检查类型和必填字段。
    plan = DailyPlan.model_validate(json.loads(raw_json))
except (json.JSONDecodeError, ValidationError) as error:
    print("计划不合格，不能进入后续流程：", error)
else:
    print("\\n验证通过的计划：")
    print(f"目标：{plan.goal}")
    print(f"步骤：{'；'.join(plan.steps)}")
    print(f"预计：{plan.estimated_minutes} 分钟")
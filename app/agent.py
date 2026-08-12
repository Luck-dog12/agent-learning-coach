"""Agent 循环只负责模型和工具之间的消息往返。"""
from app.observability import log_event, new_run_id
from app.client import create_client
from app.config import get_settings
from app.tools.registry import TOOL_SCHEMAS, call_tool

SYSTEM_PROMPT = """用户询问课程知识时，先调用 search_knowledge。只根据工具返回的资料回答；
没有资料时明确说“当前知识库没有足够证据”，不要编造。引用资料时在结尾写“来源：文件名”。"""

def answer(user_text: str) -> str:
    run_id = new_run_id()
    log_event(run_id, "agent_started", user_length=len(user_text))
    settings = get_settings()
    client = create_client()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_text},
    ]

    for _ in range(settings.max_tool_rounds):
        response = client.chat.completions.create(
            model=settings.model,
            messages=messages,
            tools=TOOL_SCHEMAS,
            tool_choice="auto",
        )
        assistant_message = response.choices[0].message
        if not assistant_message.tool_calls:
           log_event(run_id, "agent_finished", status="success")
           return assistant_message.content or "模型没有返回答案。"

        messages.append(assistant_message)
        for tool_call in assistant_message.tool_calls:
            log_event(run_id, "tool_requested", tool_name=tool_call.function.name)
            result = call_tool(tool_call.function.name, tool_call.function.arguments)
            log_event(run_id, "tool_finished", tool_name=tool_call.function.name, result_length=len(result))
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                }
            )

    return "工具调用超过上限，已停止。"
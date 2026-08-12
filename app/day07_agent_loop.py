"""第 7 天：手写一个最小、安全的 DeepSeek Agent 循环。"""

import os

from dotenv import load_dotenv
from openai import OpenAI

from day06_tool_schema import TOOLS, execute_tool

load_dotenv()

client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url=os.environ["DEEPSEEK_API_BASE_URL"],
)
MODEL = os.getenv("DEEPSEEK_MODEL")
MAX_TOOL_ROUNDS = 3  # 防止模型反复请求工具而形成无限循环。

SYSTEM_PROMPT = """
你是学习教练。用户问学习进度、完成内容或下一步任务和询问谁在学习时，必须调用 get_learning_progress。
其他问题直接回答。你没有删除文件、运行命令、联网或修改学习进度的权限。
"""
user_text = input("请输入:")

def run_agent(user_text: str) -> str:
    """运行一次 Agent，并返回最终面向用户的答案。"""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_text},
    ]

    # 每一轮要么得到最终文本，要么得到一个或多个 tool_calls。
    for round_number in range(1, MAX_TOOL_ROUNDS + 1):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",  # 由模型在“直接回答”和“请求工具”之间选择。
        )
        assistant_message = response.choices[0].message

        # 模型没有请求工具，说明它给出了最终答案，循环结束。
        if not assistant_message.tool_calls:
            return assistant_message.content or "模型没有给出文字答案。"

        # 把“模型请求调用工具”的这条消息保存进历史，下一次模型调用必须能看到它。
        messages.append(assistant_message)

        for tool_call in assistant_message.tool_calls:
            tool_name = tool_call.function.name
            raw_arguments = tool_call.function.arguments
            print(f"第 {round_number} 轮，模型请求调用工具：{tool_name}，参数：{raw_arguments}")
            # 这里才真正执行本地函数；execute_tool 会再次进行白名单和参数校验。
            tool_result = execute_tool(tool_name, raw_arguments)

            # tool_call_id 必须和模型请求中的 id 对上，模型才知道这是哪个调用的结果。
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result,
                }
            )

    return "工具调用次数超过上限，已安全停止。请换一种问法。"


if __name__ == "__main__":
    print(run_agent(user_text))
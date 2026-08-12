import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def ask_deepseek(system_prompt: str, user_prompt: str) -> str:
    """发送一轮独立对话，并只返回最终文本。

    这个函数不保存历史，所以每次调用都是新的、互不记得的会话。
    第 3 天会专门处理多轮对话历史。
    """
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError("没有读取到 DEEPSEEK_API_KEY。请先完成第 1 天的 .env 配置。")

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com",
    )
    response = client.chat.completions.create(
        model=os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash"),
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.choices[0].message.content or "（模型没有返回文字）"


if __name__ == "__main__":
    question = "解释什么是 Agent。"

    # 实验 A：让模型用面向初学者的短回答。
    beginner_answer = ask_deepseek(
        "只返回一个包含 10 个字以内的标题。",
        question,
    )
    print("实验 A（初学者版本）：")
    print(beginner_answer)

    #实验 B：同一个问题，只改变 system prompt，观察输出目标如何不同。
    engineer_answer = ask_deepseek(
        "你是资深 AI 工程师。用中文说明 Agent 的组成，并列出一个技术风险。",
        question,
    )
    print("\\n实验 B（工程师版本）：")
    print(engineer_answer)
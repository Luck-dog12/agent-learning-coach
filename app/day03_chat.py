import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url=os.environ.get("DEEPSEEK_API_BASE_URL")
)
model_name = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash")

# 这份列表会在循环中不断增长，所以模型能看到同一轮对话之前的内容。
messages = [
    {
        "role": "system",
        "content": "你是 Agent 开发教练。回答不超过 120 个中文字符；不知道时明确说不知道。",
    }
]

while True:
    user_text = input("你:").strip()

    # 把退出命令在本地处理，别浪费一次模型请求。
    if user_text.lower() == "exit":
        print("学习会话结束。")
        break
    if not user_text:
        print("请输入一个问题。")
        continue

    # 先把用户消息保存到历史中，再发给模型。
    messages.append({"role": "user", "content": user_text})
    response = client.chat.completions.create(model=model_name, messages=messages)
    assistant_text = response.choices[0].message.content or "（模型没有返回文字）"

    print(f"教练：{assistant_text}")

    # 关键：把模型回答也追加到历史，否则下一轮模型看不到自己的上一次回答。
    messages.append({"role": "assistant", "content": assistant_text})
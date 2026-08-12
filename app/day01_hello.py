import os

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, AuthenticationError, OpenAI

# 1) 读取项目根目录的 .env，使 DEEPSEEK_API_KEY 可被 os.getenv 获取。
load_dotenv()

# 2) 获取密钥；不存在时在发网络请求前停止，避免得到难懂的认证报错。
api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    raise RuntimeError("没有读取到 DEEPSEEK_API_KEY。请检查项目根目录的 .env 文件。")

# 3) 模型名也由 .env 管理。以后换模型时不必修改 Python 代码。
model_name = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash")

# 4) 这是修复 401 的关键：DeepSeek Key 和 DeepSeek 的 base_url 必须配对使用。
client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com",
)

# 5) messages 就是本次给模型的上下文。system 约束角色，user 提供问题。
messages = [
    {
        "role": "system",
        "content": "你是一位耐心的 Agent 开发教练，用中文且不超过三句话回答。",
    },
    {
        "role": "user",
        "content": "我是初学者。请解释什么是 Agent，并给我一个今天能完成的小练习。",
    },
]

try:
    # 6) 这行才真正向 DeepSeek 发出网络请求。
    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        stream=False,
    )
except AuthenticationError:
    # 401 会进入这里；提示原因但绝不打印密钥。
    raise SystemExit(
        "认证失败（401）。请确认 Key 来自 DeepSeek API 平台，"
        "并确认 base_url 是 https://api.deepseek.com。"
    )
except APIConnectionError as error:
    raise SystemExit(f"无法连接 DeepSeek API。请检查网络或代理设置：{error}")
except APIStatusError as error:
    # 例如模型不存在、限流或账户问题。状态码有助于定位，但不输出敏感信息。
    raise SystemExit(f"DeepSeek 返回 HTTP {error.status_code}：{error}")

# 7) 从响应中取得模型最终文字；content 为空时也给出可理解的提示。
answer = response.choices[0].message.content or "（模型没有返回文字答案）"
print("模型回答：")
print(answer)
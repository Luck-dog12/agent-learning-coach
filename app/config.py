"""所有运行配置只从这里读取。"""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    # frozen=True 让程序运行期间不能意外修改配置。
    deepseek_api_key: str
    model: str
    max_tool_rounds: int


def get_settings() -> Settings:
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError("缺少 DEEPSEEK_API_KEY，请检查 .env。")

    return Settings(
        deepseek_api_key=api_key,
        model=os.getenv("DEEPSEEK_MODEL"),
        max_tool_rounds=int(os.getenv("MAX_TOOL_ROUNDS", "3")),
    )
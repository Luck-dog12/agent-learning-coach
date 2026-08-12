"""只负责创建 DeepSeek 客户端，业务代码不直接读取环境变量。"""

from openai import OpenAI

from app.config import get_settings


def create_client() -> OpenAI:
    settings = get_settings()
    return OpenAI(
        api_key=settings.deepseek_api_key,
        base_url="https://api.deepseek.com",
    )
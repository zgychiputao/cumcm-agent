import os

from openai import AsyncOpenAI
from agents.models.openai_chatcompletions import OpenAIChatCompletionsModel


def create_deepseek_model():
    api_key = os.getenv("DEEPSEEK_API_KEY")

    if not api_key:
        raise RuntimeError(
            "没有找到 DEEPSEEK_API_KEY，请检查 .env 文件。"
        )

    client = AsyncOpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com",
    )

    model = OpenAIChatCompletionsModel(
        model="deepseek-chat",
        openai_client=client,
    )

    return model
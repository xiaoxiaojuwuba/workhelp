
from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI


def create_llm(config: dict, streaming: bool = False) -> BaseChatModel:
    api_key = config.get("api_key", "")
    if not api_key:
        raise ValueError(
            "未找到 API 密钥。请设置环境变量 MODEL_API_KEY 或在配置文件中填写 api_key。"
        )

    base_url = config.get("base_url", "https://api.openai.com/v1")
    model = config.get("model", "gpt-4")

    return ChatOpenAI(
        model=model,
        api_key=api_key,
        base_url=base_url,
        temperature=config.get("temperature", 0.7),
        max_tokens=config.get("max_tokens", 4096),
        streaming=streaming,
    )

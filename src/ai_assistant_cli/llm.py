from collections.abc import Generator

from openai import OpenAI


def get_client(config: dict) -> OpenAI:
    """创建 OpenAI 兼容客户端。"""
    api_key = config.get("api_key", "")
    if not api_key:
        raise ValueError(
            "未找到 API 密钥。请设置环境变量 MODEL_API_KEY 或在配置文件中填写 api_key。"
        )

    base_url = config.get("base_url", "https://api.openai.com/v1")

    return OpenAI(
        api_key=api_key,
        base_url=base_url,
    )


def get_response(prompt: str, config: dict, system_prompt: str | None = None) -> str:
    """从 AI 模型获取响应。"""
    client = get_client(config)
    model = config.get("model", "gpt-4")

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=config.get("max_tokens", 4096),
        temperature=config.get("temperature", 0.7),
    )

    return response.choices[0].message.content


def stream_response(
    prompt: str,
    config: dict,
    system_prompt: str | None = None
) -> Generator[str, None, None]:
    """流式获取 AI 模型响应。"""
    client = get_client(config)
    model = config.get("model", "gpt-4")

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    stream = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=config.get("max_tokens", 4096),
        temperature=config.get("temperature", 0.7),
        stream=True,
    )

    for chunk in stream:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content

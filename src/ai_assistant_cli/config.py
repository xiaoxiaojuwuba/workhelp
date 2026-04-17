import json
import os
from pathlib import Path

import yaml

DEFAULT_CONFIG_LOCATIONS = [
    Path.cwd() / ".workh.json",
    Path.cwd() / ".workh.yaml",
    Path.home() / ".config" / "workh" / "config.json",
    Path.home() / ".config" / "workh" / "config.yaml",
    Path.home() / ".workh.json",
]

DEFAULT_CONFIG = {
    "base_url": os.environ.get("MODEL_BASE_URL", "https://api.openai.com/v1"),
    "model": os.environ.get("MODEL_NAME", "gpt-4"),
    "api_key": os.environ.get("MODEL_API_KEY", ""),
    "theme": "default",
    "max_tokens": 4096,
    "temperature": 0.7,
    "history_file": str(Path.home() / ".workh" / "history.json"),
}


def load_config(config_path: str | None = None) -> dict:
    """从配置文件或环境变量加载配置。"""
    config = DEFAULT_CONFIG.copy()

    if config_path:
        path = Path(config_path)
        if path.exists():
            config.update(_read_config_file(path))
            return _merge_env_config(config)
        else:
            raise FileNotFoundError(f"配置文件不存在: {config_path}")

    for location in DEFAULT_CONFIG_LOCATIONS:
        if location.exists():
            config.update(_read_config_file(location))
            return _merge_env_config(config)

    return _merge_env_config(config)


def _merge_env_config(config: dict) -> dict:
    """使用环境变量覆盖配置。"""
    if os.environ.get("MODEL_BASE_URL"):
        config["base_url"] = os.environ["MODEL_BASE_URL"]
    if os.environ.get("MODEL_NAME"):
        config["model"] = os.environ["MODEL_NAME"]
    if os.environ.get("MODEL_API_KEY"):
        config["api_key"] = os.environ["MODEL_API_KEY"]
    return config


def _read_config_file(path: Path) -> dict:
    """从 JSON 或 YAML 文件读取配置。"""
    with open(path, encoding="utf-8") as f:
        if path.suffix in [".yaml", ".yml"]:
            return yaml.safe_load(f) or {}
        else:
            return json.load(f)


def create_default_config(config_path: str | None = None) -> str:
    """创建默认配置文件。"""
    if config_path:
        path = Path(config_path)
    else:
        path = Path.home() / ".config" / "workh" / "config.json"

    path.parent.mkdir(parents=True, exist_ok=True)

    default_config = {
        "base_url": os.environ.get("MODEL_BASE_URL", "https://api.openai.com/v1"),
        "model": os.environ.get("MODEL_NAME", "gpt-4"),
        "api_key": os.environ.get("MODEL_API_KEY", ""),
        "max_tokens": 4096,
        "temperature": 0.7,
    }

    with open(path, "w", encoding="utf-8") as f:
        json.dump(default_config, f, indent=2, ensure_ascii=False)

    return str(path)


def check_api_key(config: dict) -> bool:
    """检查 API 密钥是否已配置。"""
    return bool(config.get("api_key"))

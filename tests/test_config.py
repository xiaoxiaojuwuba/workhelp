import json
import os
import tempfile
from pathlib import Path

from ai_assistant_cli.config import check_api_key, create_default_config, load_config


def test_load_default_config():
    config = load_config()
    assert "model" in config
    assert "base_url" in config
    assert config["model"] == os.environ.get("MODEL_NAME", "gpt-4")


def test_load_custom_config():
    custom_config = {
        "model": "claude-3",
        "base_url": "https://api.anthropic.com/v1",
        "max_tokens": 2048,
    }

    original_model = os.environ.get("MODEL_NAME")
    original_base_url = os.environ.get("MODEL_BASE_URL")
    if "MODEL_NAME" in os.environ:
        del os.environ["MODEL_NAME"]
    if "MODEL_BASE_URL" in os.environ:
        del os.environ["MODEL_BASE_URL"]

    temp_file = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(custom_config, f)
            f.flush()
            temp_file = f.name

        config = load_config(temp_file)
        assert config["model"] == "claude-3"
        assert config["base_url"] == "https://api.anthropic.com/v1"
        assert config["max_tokens"] == 2048
    finally:
        if original_model:
            os.environ["MODEL_NAME"] = original_model
        if original_base_url:
            os.environ["MODEL_BASE_URL"] = original_base_url
        if temp_file:
            try:
                Path(temp_file).unlink()
            except PermissionError:
                pass


def test_create_default_config():
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.json"
        created_path = create_default_config(str(config_path))

        assert Path(created_path).exists()

        with open(created_path) as f:
            config = json.load(f)

        assert "model" in config
        assert "base_url" in config


def test_check_api_key():
    config_with_key = {"api_key": "test-key-123"}
    assert check_api_key(config_with_key) is True

    config_without_key = {"api_key": ""}
    assert check_api_key(config_without_key) is False

    config_no_key = {"model": "gpt-4"}
    assert check_api_key(config_no_key) is False

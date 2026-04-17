import os

import click
from rich.console import Console
from rich.panel import Panel

from ai_assistant_cli.chat import run_chat
from ai_assistant_cli.config import check_api_key, load_config
from ai_assistant_cli.tui.app import run_tui

console = Console()


@click.group()
@click.version_option(version="0.2.0")
def main():
    """AI 助手 CLI - 基于 LangChain 和 LangGraph 的终端 AI 编程助手。"""
    pass


@main.command()
@click.option("--model", "-m", default=None, help="使用的模型名称")
@click.option("--config", "-c", default=None, help="配置文件路径")
def chat(model, config):
    """启动交互式聊天会话 (支持工具调用)。"""
    cfg = load_config(config)
    if model:
        cfg["model"] = model

    if not check_api_key(cfg):
        console.print("[bold red]错误: 未配置 API 密钥[/bold red]")
        console.print("请设置环境变量 MODEL_API_KEY 或在配置文件中填写 api_key")
        return

    run_chat(cfg)


@main.command()
@click.option("--config", "-c", default=None, help="配置文件路径")
def tui(config):
    """启动完整的终端用户界面 (TUI)。"""
    cfg = load_config(config)

    if not check_api_key(cfg):
        console.print("[bold red]错误: 未配置 API 密钥[/bold red]")
        console.print("请设置环境变量 MODEL_API_KEY 或在配置文件中填写 api_key")
        return

    run_tui(cfg)


@main.command()
@click.option("--config", "-c", default=None, help="配置文件路径")
def init(config):
    """初始化配置文件和环境变量。"""
    from ai_assistant_cli.config import create_default_config

    console.print(Panel(
        "[bold green]AI 助手初始化向导[/bold green]\n",
        title="欢迎",
        border_style="green"
    ))

    base_url = console.input("[bold]API 基础地址 (MODEL_BASE_URL)[/bold] [cyan](默认: https://api.openai.com/v1)[/cyan]: ").strip()
    model_name = console.input("[bold]模型名称 (MODEL_NAME)[/bold] [cyan](默认: gpt-4)[/cyan]: ").strip()
    api_key = console.input("[bold]API 密钥 (MODEL_API_KEY)[/bold] [cyan](留空可稍后设置)[/cyan]: ").strip()

    base_url = base_url or "https://api.openai.com/v1"
    model_name = model_name or "gpt-4"

    os.environ["MODEL_BASE_URL"] = base_url
    os.environ["MODEL_NAME"] = model_name
    if api_key:
        os.environ["MODEL_API_KEY"] = api_key

    config_path = create_default_config(config)

    console.print()
    console.print(Panel(
        f"[bold]配置文件已创建:[/bold] [cyan]{config_path}[/cyan]\n\n"
        f"[bold]当前配置:[/bold]\n"
        f"  - API 地址: {base_url}\n"
        f"  - 模型名称: {model_name}\n"
        f"  - API 密钥: {'已设置' if api_key else '未设置'}\n\n"
        f"[bold]新架构特性:[/bold]\n"
        f"  - LangChain LLM 抽象\n"
        f"  - LangGraph 工作流引擎\n"
        f"  - 工具调用系统 (文件操作、代码执行等)\n"
        f"  - Agent 状态管理\n\n"
        "[bold]永久配置环境变量 (推荐):[/bold]\n\n"
        "Windows (PowerShell):\n"
        f"  $env:MODEL_BASE_URL = '{base_url}'\n"
        f"  $env:MODEL_NAME = '{model_name}'\n"
        f"  $env:MODEL_API_KEY = '你的密钥'\n\n"
        "Windows (CMD):\n"
        f"  setx MODEL_BASE_URL \"{base_url}\"\n"
        f"  setx MODEL_NAME \"{model_name}\"\n"
        f"  setx MODEL_API_KEY \"你的密钥\"\n\n"
        "macOS/Linux (bash/zsh):\n"
        f"  export MODEL_BASE_URL='{base_url}'\n"
        f"  export MODEL_NAME='{model_name}'\n"
        f"  export MODEL_API_KEY='你的密钥'\n",
        title="初始化完成",
        border_style="green"
    ))


@main.command()
@click.argument("prompt")
@click.option("--model", "-m", default=None, help="使用的模型")
@click.option("--config", "-c", default=None, help="配置文件路径")
def ask(prompt, model, config):
    """单次提问（非交互模式）。"""
    cfg = load_config(config)
    if model:
        cfg["model"] = model

    if not check_api_key(cfg):
        console.print("[bold red]错误: 未配置 API 密钥[/bold red]")
        console.print("请设置环境变量 MODEL_API_KEY 或在配置文件中填写 api_key")
        return

    from ai_assistant_cli.agent import AIAssistant

    console.print("[bold green]AI 助手[/bold green]: 思考中...\n")
    assistant = AIAssistant(cfg)
    response = assistant.chat(prompt)
    console.print(f"[bold green]AI 助手[/bold green]: {response}")


if __name__ == "__main__":
    main()

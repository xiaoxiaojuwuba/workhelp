from pathlib import Path
from typing import Any

from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from ai_assistant_cli.agent import AIAssistant

console = Console()


def run_chat(config: dict) -> None:
    streaming = config.get("streaming", True)
    assistant = AIAssistant(config, streaming=streaming)

    console.print(
        Panel(
            "[bold green]AI 助手 CLI (LangGraph)[/bold green]\n\n"
            "输入消息后按回车。使用 /help 查看命令。\n"
            "按 Ctrl+C 或输入 /quit 退出。\n"
            "可用工具: read_file, write_file, list_directory, execute_python, search_files",
            title="欢迎",
            border_style="green",
        )
    )

    history_file = Path(
        config.get("history_file", str(Path.home() / ".workh" / "history.txt"))
    )
    history_file.parent.mkdir(parents=True, exist_ok=True)

    session: PromptSession[Any] = PromptSession(history=FileHistory(str(history_file)))

    while True:
        try:
            user_input = session.prompt("\n[你]: ").strip()

            if not user_input:
                continue

            if user_input.startswith("/"):
                if _handle_command(user_input, config, assistant):
                    continue
                else:
                    break

            console.print("\n[bold green]AI 助手[/bold green]: ", end="")

            try:
                if streaming:
                    full_response = ""
                    for chunk in assistant.stream_chat(user_input):
                        console.print(chunk, end="")
                        full_response += chunk
                    console.print()
                else:
                    response = assistant.chat(user_input)
                    md = Markdown(response)
                    console.print(md)
            except Exception as e:
                console.print(f"\n[bold red]错误:[/bold red] {e}")
                continue

            console.print()

        except KeyboardInterrupt:
            console.print("\n[yellow]会话已中断，再见！[/yellow]")
            break
        except EOFError:
            break


def _handle_command(command: str, config: dict, assistant: AIAssistant) -> bool:
    cmd = command.lower().strip()

    if cmd in ["/quit", "/exit", "/q"]:
        console.print("[yellow]再见！[/yellow]")
        return False

    elif cmd == "/help":
        console.print(
            Panel(
                "[bold]可用命令:[/bold]\n\n"
                "/help     - 显示此帮助信息\n"
                "/quit     - 退出助手\n"
                "/clear    - 清除对话历史\n"
                "/model    - 显示当前模型\n"
                "/history  - 显示对话历史\n"
                "/tools    - 显示可用工具",
                title="帮助",
                border_style="blue",
            )
        )
        return True

    elif cmd == "/clear":
        assistant.clear_history()
        console.print("[green]对话历史已清除。[/green]")
        return True

    elif cmd == "/model":
        console.print(f"当前模型: [bold cyan]{config.get('model', '未知')}[/bold cyan]")
        return True

    elif cmd == "/history":
        history = assistant.get_history()
        if not history:
            console.print("[yellow]暂无对话历史。[/yellow]")
        else:
            console.print(
                Panel(
                    "\n".join(
                        [f"[{msg.type}]: {msg.content[:100]}..." for msg in history]
                    ),
                    title="对话历史",
                    border_style="blue",
                )
            )
        return True

    elif cmd == "/tools":
        tools = assistant.tools
        tools_list = "\n".join([f"- {tool.name}: {tool.description}" for tool in tools])
        console.print(
            Panel(
                f"[bold]可用工具:[/bold]\n\n{tools_list}",
                title="工具列表",
                border_style="blue",
            )
        )
        return True

    else:
        console.print(f"[yellow]未知命令: {cmd}[/yellow]")
        return True

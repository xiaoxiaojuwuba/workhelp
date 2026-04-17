from rich.panel import Panel
from rich.text import Text
from textual.app import App, ComposeResult
from textual.containers import Container
from textual.widgets import Footer, Header, Input, RichLog

from ai_assistant_cli.agent import AIAssistant


class ChatApp(App):
    """终端 UI 聊天应用。"""

    CSS = """
    Screen {
        layout: vertical;
    }

    #chat-log {
        height: 1fr;
        border: solid green;
        padding: 1;
    }

    #input-container {
        height: auto;
        dock: bottom;
        padding: 1;
    }

    Input {
        width: 100%;
    }
    """

    def __init__(self, config: dict):
        super().__init__()
        self.config = config
        self.assistant: AIAssistant | None = None
        self.current_responses = ""
        self.user_message = ""

    def compose(self) -> ComposeResult:
        yield Header()
        yield RichLog(id="chat-log", highlight=True, markup=True)
        with Container(id="input-container"):
            yield Input(placeholder="输入消息... (回车发送，/quit 退出)")
        yield Footer()

    def on_mount(self) -> None:
        self.title = "AI 助手 CLI"
        self.sub_title = "输入 /quit 退出"
        chat_log = self.query_one("#chat-log", RichLog)
        chat_log.write(
            Panel(
                "欢迎使用 AI 助手！\n输入消息后按回车。\n"
                "支持工具调用: read_file, write_file, list_directory, execute_python, search_files",
                title="提示",
                border_style="green",
            )
        )
        self.query_one(Input).focus()

    def update_chat_display(self) -> None:
        chat_log = self.query_one("#chat-log", RichLog)
        chat_log.clear()
        chat_log.write(
            Panel(
                Text(self.user_message, style="bold cyan"),
                title="你",
                border_style="cyan",
            )
        )
        chat_log.write(
            Panel(self.current_responses, title="AI 助手", border_style="green")
        )

    def on_input_submitted(self, event: Input.Submitted) -> None:
        user_input = event.value.strip()

        if not user_input:
            return

        if user_input.startswith("/"):
            if user_input.lower() in ["/quit", "/exit", "/q"]:
                self.exit()
                return
            elif user_input.lower() == "/clear":
                self.query_one("#chat-log", RichLog).clear()
                if self.assistant:
                    self.assistant.clear_history()
                return

        chat_log = self.query_one("#chat-log", RichLog)

        chat_log.write(
            Panel(Text(user_input, style="bold cyan"), title="你", border_style="cyan")
        )

        if self.assistant is None:
            streaming = self.config.get("streaming", True)
            self.assistant = AIAssistant(self.config, streaming=streaming)

        self.user_message = user_input
        self.current_responses = "思考中..."
        self.update_chat_display()

        if self.assistant and self.assistant.streaming:
            self.run_worker(self.stream_response_worker(user_input), exclusive=True)
        elif self.assistant:
            self.run_worker(self.sync_response_worker(user_input), exclusive=True)

        event.input.value = ""

    async def stream_response_worker(self, user_input: str) -> None:
        try:
            self.current_responses = ""
            if self.assistant:
                for chunk in self.assistant.stream_chat(user_input):
                    self.current_responses += chunk
                    self.call_later(self.update_chat_display)
        except Exception as e:
            self.current_responses = f"错误: {e}"
            self.call_later(self.update_chat_display)

    async def sync_response_worker(self, user_input: str) -> None:
        try:
            if self.assistant:
                response = self.assistant.chat(user_input)
                self.current_responses = response
                self.call_later(self.update_chat_display)
        except Exception as e:
            self.current_responses = f"错误: {e}"
            self.call_later(self.update_chat_display)


def run_tui(config: dict) -> None:
    """运行 TUI 应用。"""
    app = ChatApp(config)
    app.run()

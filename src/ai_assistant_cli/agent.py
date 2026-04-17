from collections.abc import Generator
from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import BaseTool

from ai_assistant_cli.graph import create_workflow
from ai_assistant_cli.llm_langchain import create_llm
from ai_assistant_cli.tools import get_all_tools

SYSTEM_PROMPT = """你是一个对开发者有帮助的 AI 编程助手。你可以：
- 编写和调试代码
- 解释编程概念
- 回答技术问题
- 提供代码审查和建议
- 读取和写入文件
- 执行 Python 代码
- 搜索和列出文件

你有以下工具可用：
- read_file: 读取文件内容
- write_file: 写入内容到文件
- list_directory: 列出目录内容
- execute_python: 执行 Python 代码
- search_files: 搜索匹配模式的文件

请保持简洁、准确、有帮助。使用 markdown 格式化代码块。
当需要使用工具时，请调用相应的工具。"""


class AIAssistant:
    def __init__(
        self, config: dict, system_prompt: str | None = None, streaming: bool = False
    ):
        self.config = config
        self.system_prompt = system_prompt or SYSTEM_PROMPT
        self.streaming = streaming
        self.llm = create_llm(config, streaming=streaming)
        self.tools: list[BaseTool] = get_all_tools()
        self.workflow = create_workflow(self.llm, self.tools, self.system_prompt)
        self.conversation_history: list[BaseMessage] = [SystemMessage(content=self.system_prompt)]

    def chat(self, message: str) -> str:
        self.conversation_history.append(HumanMessage(content=message))

        initial_state = {
            "messages": self.conversation_history.copy(),
            "next_action": "agent",
            "tool_calls": [],
            "final_response": "",
        }

        result = self.workflow.invoke(initial_state)

        final_response = result.get("final_response", "")
        final_response_str = str(final_response) if final_response else ""
        self.conversation_history.append(AIMessage(content=final_response_str))

        return final_response_str

    def stream_chat(self, message: str) -> Generator[str, None, None]:
        self.conversation_history.append(HumanMessage(content=message))

        messages = self.conversation_history.copy()
        llm_with_tools = self.llm.bind_tools(self.tools)

        max_tool_iterations = 10

        for iteration in range(max_tool_iterations):
            full_content = ""
            tool_calls_made = []

            try:
                for chunk in llm_with_tools.stream(messages):
                    if hasattr(chunk, "tool_calls") and chunk.tool_calls:
                        tool_calls_made = chunk.tool_calls
                    if hasattr(chunk, "content") and chunk.content:
                        content = chunk.content if isinstance(chunk.content, str) else str(chunk.content)
                        full_content += content
                        yield content
            except Exception as e:
                yield f"\n[错误] LLM 调用失败: {e}"
                self.conversation_history.append(AIMessage(content=f"错误: {e}"))
                return

            if not tool_calls_made:
                self.conversation_history.append(AIMessage(content=full_content))
                return

            ai_message = AIMessage(content=full_content, tool_calls=tool_calls_made)
            self.conversation_history.append(ai_message)
            messages = self.conversation_history.copy()

            for tool_call in tool_calls_made:
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]

                for tool in self.tools:
                    if tool.name == tool_name:
                        try:
                            tool_result = tool.invoke(tool_args)
                        except Exception as e:
                            tool_result = f"工具执行错误: {e}"

                        from langchain_core.messages import ToolMessage

                        tool_msg = ToolMessage(
                            content=str(tool_result), tool_call_id=tool_call["id"]
                        )
                        self.conversation_history.append(tool_msg)
                        messages = self.conversation_history.copy()
                        break

        self.conversation_history.append(AIMessage(content="已达到最大工具调用次数限制"))

    def clear_history(self) -> None:
        self.conversation_history = [SystemMessage(content=self.system_prompt)]

    def get_history(self) -> list[BaseMessage]:
        return self.conversation_history.copy()

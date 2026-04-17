from langchain_core.messages import AIMessage, HumanMessage

from ai_assistant_cli.graph import AgentState, format_final_response, should_use_tools


class TestShouldUseTools:
    def test_with_tool_calls(self):
        state: AgentState = {
            "messages": [],
            "next_action": "agent",
            "tool_calls": [{"name": "read_file"}],
            "final_response": "",
        }
        assert should_use_tools(state) == "tools"

    def test_without_tool_calls(self):
        state: AgentState = {
            "messages": [],
            "next_action": "agent",
            "tool_calls": [],
            "final_response": "",
        }
        assert should_use_tools(state) == "end"

    def test_with_none_tool_calls(self):
        state: AgentState = {
            "messages": [],
            "next_action": "agent",
            "tool_calls": None,
            "final_response": "",
        }
        assert should_use_tools(state) == "end"


class TestFormatFinalResponse:
    def test_with_ai_message(self):
        state: AgentState = {
            "messages": [
                HumanMessage(content="Hello"),
                AIMessage(content="Hi there!"),
            ],
            "next_action": "end",
            "tool_calls": [],
            "final_response": "",
        }
        result = format_final_response(state)
        assert result["final_response"] == "Hi there!"

    def test_without_messages(self):
        state: AgentState = {
            "messages": [],
            "next_action": "end",
            "tool_calls": [],
            "final_response": "",
        }
        result = format_final_response(state)
        assert result["final_response"] == "No response generated"

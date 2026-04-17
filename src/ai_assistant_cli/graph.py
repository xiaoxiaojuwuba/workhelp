import operator
from collections.abc import Sequence
from typing import Annotated, Literal, TypedDict

from langchain_core.messages import AIMessage, BaseMessage
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    next_action: Literal["agent", "tools", "end"]
    tool_calls: list
    final_response: str


def create_agent_node(llm, tools):
    llm_with_tools = llm.bind_tools(tools)

    def agent_node(state: AgentState) -> dict:
        messages = state["messages"]
        response = llm_with_tools.invoke(messages)
        return {
            "messages": [response],
            "tool_calls": response.tool_calls if hasattr(response, 'tool_calls') else [],
        }

    return agent_node


def should_use_tools(state: AgentState) -> Literal["tools", "end"]:
    if state.get("tool_calls") and len(state["tool_calls"]) > 0:
        return "tools"
    return "end"


def format_final_response(state: AgentState) -> dict:
    messages = state["messages"]
    if messages and isinstance(messages[-1], AIMessage):
        return {"final_response": messages[-1].content}
    return {"final_response": "No response generated"}


def create_workflow(llm, tools, system_prompt: str = None):
    agent_node = create_agent_node(llm, tools)
    tool_node = ToolNode(tools)

    workflow = StateGraph(AgentState)

    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tool_node)
    workflow.add_node("format", format_final_response)

    workflow.set_entry_point("agent")

    workflow.add_conditional_edges(
        "agent",
        should_use_tools,
        {
            "tools": "tools",
            "end": "format",
        }
    )

    workflow.add_edge("tools", "agent")
    workflow.add_edge("format", END)

    return workflow.compile()

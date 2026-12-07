import os
from langgraph.graph import (
    StateGraph,
    MessagesState,
    START,
    END
)
from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage
from langgraph.prebuilt import ToolNode, tools_condition
from dotenv import load_dotenv
from tools import calculator, get_time

load_dotenv()

os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")

MODEL_NAME = os.getenv("GROQ_MODEL_NAME")

tools = [calculator, get_time]
llm = init_chat_model(f"groq:{MODEL_NAME}", temperature=0)
llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = SystemMessage(
    content=(
        "You are a helpful assistant. You have access to external tools—use your "
        "judgment to decide when calling a tool is necessary to provide an accurate answer. "
        "Whenever you use a tool, briefly mention which tool(s) you called at the end of your response."
        "(Note: India Standard Time is UTC+5:30, i.e., hours=5, minutes=30)."
    )
)

def llm_node(state: MessagesState):
    """Call the LLM with the current conversation history."""
    messages = [SYSTEM_PROMPT] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


builder = StateGraph(MessagesState)

builder.add_node("llm", llm_node)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "llm")
builder.add_conditional_edges(
    "llm",
    tools_condition,  # Routes to 'tools' if tool_calls exist, otherwise END
)
builder.add_edge("tools", END)

graph = builder.compile()

graph.get_graph().draw_mermaid_png(output_file_path="tool_agent.png")


if __name__ == "__main__":
    query = input("Hi, I am your LLM\n")
    result = graph.invoke({"messages": [{"role": "user", "content": query}]})
    messages = result["messages"]
    tools_used = [
        tool_call["name"]
        for msg in messages
        if hasattr(msg, "tool_calls") and msg.tool_calls
        for tool_call in msg.tool_calls
    ]

    print("Tools called:", tools_used if tools_used else "None")

    print("\nFinal Answer:\n", messages[-1].content)
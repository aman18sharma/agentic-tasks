import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from tools import calculator, get_time

load_dotenv()

MODEL_NAME = os.getenv("GROQ_MODEL_NAME")

tools = [calculator, get_time]
llm = init_chat_model(f"groq:{MODEL_NAME}", temperature=0)

SYSTEM_PROMPT = (
    "You are a helpful assistant. You have access to external tools—use your "
    "judgment to decide when calling a tool is necessary to provide an accurate answer. "
    "Whenever you use a tool, briefly mention which tool(s) you called at the end of your response. "
    "(Note: India Standard Time is UTC+5:30, i.e., hours=5, minutes=30)."
)

# Replaces StateGraph, ToolNode, llm_node, and manual edges
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
)

# create_agent returns a compiled LangGraph object, so visualization still works
agent.get_graph().draw_mermaid_png(output_file_path="create_agent_with_tool.png")

if __name__ == "__main__":
    query = input("Hi, I am your LLM\n")
    result = agent.invoke({"messages": [{"role": "user", "content": query}]})
    messages = result["messages"]

    tools_used = [
        tool_call["name"]
        for msg in messages
        if hasattr(msg, "tool_calls") and msg.tool_calls
        for tool_call in msg.tool_calls
    ]

    print("Tools called:", tools_used if tools_used else "None")
    print("\nFinal Answer:\n", messages[-1].content)
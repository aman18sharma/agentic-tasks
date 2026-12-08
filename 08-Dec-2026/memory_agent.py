import os
from typing import Annotated, TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.messages import AnyMessage
from langchain_groq import ChatGroq

from dotenv import load_dotenv
load_dotenv()

os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")

MODEL_NAME = os.getenv("GROQ_MODEL_NAME")

llm = ChatGroq(model=MODEL_NAME)

# State
class State(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]

# Node
def memory_assistant(state: State):
    response = llm.invoke(state["messages"])

    return {
        "messages": [response]
    }

# Graph
builder = StateGraph(State)

builder.add_node("memory_assistant", memory_assistant)

builder.add_edge(START, "memory_assistant")
builder.add_edge("memory_assistant", END)


# Memory
memory = InMemorySaver()

graph = builder.compile(
    checkpointer=memory
)
# Thread ID
config = {
    "configurable": {
        "thread_id": "memory_assistant_user_001"
    }
}
graph.get_graph().draw_mermaid_png(output_file_path="memory_assistent_flow.png")

print("\nMemory Agent Started")
print("Type 'exit' to quit\n")

while True:

    user_input = input("You: ")

    if user_input.lower() == "exit":
        break

    response = graph.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": user_input
                }
            ]
        },
        config=config
    )
    print(
        "\nAgent:",
        response["messages"][-1].content,
        "\n"
    )

    # View stored state
    state = graph.get_state(config)
    # print("Saved State:", state.values)

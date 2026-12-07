
import os
from typing import TypedDict
from dotenv import load_dotenv

from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq

load_dotenv()
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
MODEL_NAME = os.getenv("GROQ_MODEL_NAME")

# LLM
llm = ChatGroq(
    model_name=MODEL_NAME
)

# ---------------------
# STATE
# ---------------------

class GraphState(TypedDict):
    question: str
    category: str
    answer: str


# ---------------------
# ROUTER
# ---------------------

def router(state: GraphState):

    prompt = f"""
    Classify the question into one category only.

    Categories:
    - math
    - it
    - general

    Question:
    {state['question']}

    Return only:
    math
    it
    general
    """

    category = llm.invoke(prompt).content.strip().lower()

    return {"category": category}


# ---------------------
# MATH NODE
# ---------------------

def math_node(state: GraphState):

    response = llm.invoke(
        f"""
        You are a Mathematics expert.

        Solve:
        {state['question']}
        """
    )

    return {"answer": response.content}


# ---------------------
# IT NODE
# ---------------------

def it_node(state: GraphState):

    response = llm.invoke(
        f"""
        You are an IT expert.

        Answer clearly:
        {state['question']}
        """
    )

    return {"answer": response.content}


# ---------------------
# GENERAL NODE
# ---------------------

def general_node(state: GraphState):

    response = llm.invoke(
        f"""
        Answer the following question:

        {state['question']}
        """
    )

    return {"answer": response.content}


# ---------------------
# CONDITION
# ---------------------

def route_decision(state: GraphState):

    category = state["category"]

    if category == "math":
        return "math"

    elif category == "it":
        return "it"

    return "general"


# ---------------------
# BUILD GRAPH
# ---------------------

builder = StateGraph(GraphState)

builder.add_node("router", router)
builder.add_node("math", math_node)
builder.add_node("it", it_node)
builder.add_node("general", general_node)

builder.set_entry_point("router")

builder.add_conditional_edges(
    "router",
    route_decision,
    {
        "math": "math",
        "it": "it",
        "general": "general"
    }
)

builder.add_edge("math", END)
builder.add_edge("it", END)
builder.add_edge("general", END)

graph = builder.compile()

graph.get_graph().draw_mermaid_png(output_file_path="router_graph.png")


# ---------------------
# RUN
# ---------------------

if __name__ == "__main__":

    question = input("Hey there!, Ask me anything?\n")

    result = graph.invoke(
        {
            "question": question
        }
    )

    print("\nCategory:", result["category"])
    print("\nAnswer:\n")
    print(result["answer"])
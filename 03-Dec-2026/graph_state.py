import os
from dotenv import load_dotenv
from typing import TypedDict
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
load_dotenv()
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
MODEL_NAME = os.getenv("GROQ_MODEL_NAME")

class GraphState(TypedDict):
    raw_question: str
    clean_question: str
    answer: str

llm = ChatGroq(model=MODEL_NAME)

# Node 1: Clean the question
def clean_question_node(state: GraphState) -> dict:
    raw = state["raw_question"]
    # Strip extra whitespace
    cleaned = " ".join(raw.strip().split()).capitalize()
    if not cleaned.endswith("?"):
        cleaned += "?"
    return {"clean_question": cleaned}

# Node 2: Ask the LLM
def ask_llm_node(state: GraphState) -> dict:
    question = state["clean_question"]
    response = llm.invoke(question)
    return {"answer": response.content}

# Build and Compile the Graph
builder = StateGraph(GraphState)

builder.add_node("clean_question", clean_question_node)
builder.add_node("ask_llm", ask_llm_node)

builder.add_edge(START, "clean_question")
builder.add_edge("clean_question", "ask_llm")
builder.add_edge("ask_llm", END)

graph = builder.compile()

# 5. Save the Graph Picture as a PNG
# (Uses Mermaid.ink API by default, so an internet connection is required)
png_bytes = graph.get_graph().draw_mermaid_png(output_file_path="my_langgraph.png")
print("Saved graph visualization to my_langgraph.png")

# 6. Run the Graph
result = graph.invoke({"raw_question": "   what   is   langgraph   used for   "})
print("Cleaned Question:", result["clean_question"])
print("LLM Answer:", result["answer"])

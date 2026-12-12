import os
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from custom_tools import list_tables, get_schema

os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
MODEL_NAME = os.getenv("GROQ_MODEL_NAME")

llm = ChatGroq(
    model=MODEL_NAME,
    temperature=0
)

agent = create_agent(
    model=llm,
    tools=[list_tables, get_schema],
    system_prompt=(
        "You are a SQLite database assistant. "
        "Use the available tools to explore the database. "
        "Explain tables and their schemas clearly. "
        "Do not invent database information."
    )
)

agent.get_graph().draw_mermaid_png(output_file_path="sql_database_agent.png")

while True:
    question = input("\nYou: ")

    if question.lower() in ["exit", "quit"]:
        break

    response = agent.invoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    print("\nAgent:", response["messages"][-1].content)
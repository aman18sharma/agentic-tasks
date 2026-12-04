import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

os.environ["GROQ_API_KEY"]=os.getenv("GROQ_API_KEY")
MODEL_NAME = os.getenv("GROQ_MODEL_NAME")

def hello_llm(user_input):
    llm = ChatGroq(
        model=MODEL_NAME
    )
    response = llm.invoke(str(user_input))

    return response.content

if __name__ == "__main__":
    user_input = input("Hey I am your Assistent, How I can help you?\n")
    response = hello_llm(user_input)
    print(response)
# DESIGN.md

# Memory Assistant using LangGraph

## Project Overview

This project demonstrates how LangGraph stores conversation state using **InMemorySaver** and **thread_id**.

A simple chatbot node receives user input, sends it to a Groq LLM, and returns the generated response. The conversation state is checkpointed using LangGraph's memory system.

---

## Objective

The goal of this project is to understand:

- StateGraph basics
- LangGraph nodes
- InMemorySaver
- thread_id configuration
- State persistence
- LLM integration with LangGraph

---

## Architecture

```text
START --> memory_assistant --> END
```

---

## Mermaid Diagram

```mermaid
graph LR

A[START] --> B[memory_assistant]
B --> C[END]
```

---

## Technologies Used

- Python
- LangGraph
- LangChain
- ChatGroq
- InMemorySaver
- TypedDict
- python-dotenv

---

## State Schema

```python
class State(TypedDict):
    message: str
```

### State Fields

| Field | Type | Description |
|---------|---------|---------|
| message | str | Stores the current message being processed |

---

## Node Design

### memory_assistant()

The node receives the current state, sends the message to the LLM, and returns the generated response.

```python
def memory_assistant(state: State):

    response = llm.invoke(
        state["message"]
    )

    return {
        "message": response.content
    }
```

### Responsibilities

- Receive user input
- Invoke ChatGroq model
- Generate an AI response
- Return updated state

---

## LLM Configuration

```python
llm = ChatGroq(model=MODEL_NAME)
```

### Purpose

The LLM generates responses to user questions and statements.

---

## Memory Design

The project uses LangGraph's built-in memory system.

```python
memory = InMemorySaver()
```

The graph is compiled using a checkpointer.

```python
graph = builder.compile(
    checkpointer=memory
)
```

### Benefits

- Saves graph state
- Stores checkpoints
- Maintains conversation state
- Allows state retrieval using `graph.get_state()`

---

## Thread Configuration

```python
config = {
    "configurable": {
        "thread_id": "memory_assistant_user_001"
    }
}
```

### Purpose

The thread ID uniquely identifies a conversation session.

All requests using the same thread ID share the same stored state.

---

## Workflow

1. User enters a message.
2. The message is passed to the `memory_assistant` node.
3. The node invokes the Groq model.
4. The model generates a response.
5. LangGraph saves the state using `InMemorySaver`.
6. The current state can be viewed using:

```python
graph.get_state(config)
```

---

## Example Questions

### Example 1

**User Input**

```text
Hi my name Aman Sharma
```

**Expected Response**

```text
Hello Aman! Nice to meet you. How can I assist you today?
```

---

### Example 2

**User Input**

```text
Hi my date of birth is 18-aug-2002
```

**Expected Response**

```text
Got it—your birthdate is August 18 1996. How can I help you today?
```

---

### Example 3

**User Input**

```text
What is my name?
```

**Expected Response**

```text
Your name is **Aman Sharma**.
```

---

### Example 4

**User Input**

```text
You: What's my birthdate
```

**Expected Response**

```text
Agent: Your birthdate is **August 18, 2002**.
```

---

## Test Cases

| Test Case | Input |
|------------|--------|
| TC-01 | Hi my name Aman Sharma |
| TC-02 | Hi my date of birth is 18-aug-2002 |
| TC-03 | What is my name? |
| TC-04 | What's my birthdate |

---

## Expected Output

- User input is processed by the LLM.
- The response is returned by the graph node.
- State is checkpointed using `InMemorySaver`.
- The latest state can be retrieved using `graph.get_state(config)`.

---

## Generated Graph

```text
START
  |
  v
memory_assistant
  |
  v
 END
```

The workflow image is generated automatically as:

```text
memory_assistant_flow.png
```

---

## Learning Outcomes

After completing this project, you will understand:

- How to build a simple LangGraph workflow
- How nodes process and return state
- How to integrate ChatGroq with LangGraph
- How InMemorySaver works
- How checkpointing stores graph state
- How thread_id manages conversation sessions
- How to inspect saved state using `graph.get_state()`
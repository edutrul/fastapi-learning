"""Level 19 - LangGraph: build an AI flow as a graph and serve it with FastAPI.

- State: a dict that travels through the graph
- Node:  a function that reads the state and returns what changed
- Edge:  what runs next. A conditional edge chooses.

There is no real AI here, so you can run it without an API key.
In a real app, `classify` and the answers would call an LLM.

See the stream in the terminal. -N shows each piece as it arrives, one per second:

    curl -N http://127.0.0.1:8001/ask/stream --json '{"question": "How much is 1 plus 2"}'

/docs waits for the end and shows everything together.
"""

import asyncio
from collections.abc import AsyncIterable
from typing import Literal, TypedDict

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from fastapi.sse import EventSourceResponse, ServerSentEvent
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field


class State(TypedDict, total=False):
    question: str
    topic: str
    answer: str


# --- Nodes ---
# Each one waits 1 second, pretending to be a slow LLM. That way you can see the stream.
async def classify(state: State) -> State:
    await asyncio.sleep(1)
    is_math = any(character.isdigit() for character in state["question"])
    return {"topic": "math" if is_math else "general"}


async def answer_math(state: State) -> State:
    await asyncio.sleep(1)
    numbers = [int(word) for word in state["question"].split() if word.isdecimal()]
    return {"answer": f"The sum of {numbers} is {sum(numbers)}"}


async def answer_general(state: State) -> State:
    await asyncio.sleep(1)
    return {"answer": f"You asked: {state['question']}"}


def choose_node(state: State) -> Literal["answer_math", "answer_general"]:
    return "answer_math" if state["topic"] == "math" else "answer_general"


# --- Graph: START -> classify -> (answer_math or answer_general) -> END ---
builder = StateGraph(State)
builder.add_node(classify)
builder.add_node(answer_math)
builder.add_node(answer_general)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", choose_node)
builder.add_edge("answer_math", END)
builder.add_edge("answer_general", END)
graph = builder.compile()


# --- API ---
app = FastAPI(title="Level 19 - LangGraph")


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@app.post("/ask")
async def ask(body: Question):
    """Run the whole graph and return the final state."""
    return await graph.ainvoke({"question": body.question})


@app.post("/ask/stream", response_class=EventSourceResponse)
async def ask_stream(body: Question) -> AsyncIterable[ServerSentEvent]:
    """Send an event each time a node finishes (SSE, from level 16).

    /ask takes the same 2 seconds, but here the user already sees something after 1.
    To stream an LLM word by word, use stream_mode="messages".
    """
    async for update in graph.astream({"question": body.question}, stream_mode="updates"):
        for node, changes in update.items():
            yield ServerSentEvent(event=node, data=changes)


@app.get("/graph", response_class=PlainTextResponse)
async def draw_graph():
    """Paste the result in https://mermaid.live to see the drawing."""
    return graph.get_graph().draw_mermaid()

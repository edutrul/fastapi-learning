"""Level 20 - Agentic RAG API, getting ready for production.

RAG = search your documents first, then answer using only what you found.
Agentic = the graph checks the results and can search again with better words.

    retrieve -> found something? -> generate
        ^            | no
        |            v
        +-------- rewrite        (after 2 searches it gives up)

There is no real AI here, so you can run it without an API key. In a real app:
- retrieve: embeddings + pgvector (the database from level 12 already includes it)
- rewrite and generate: an LLM
"""

import asyncio
import logging
import os
import re
import secrets
from typing import Annotated, Literal, TypedDict

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import APIKeyHeader
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

logger = logging.getLogger("uvicorn.error")  # production uses logs, not print()

# Settings come from the environment. "dev-key" is only for your computer.
API_KEY = os.getenv("API_KEY", "dev-key")
TIMEOUT_SECONDS = float(os.getenv("TIMEOUT_SECONDS", "10"))
MAX_SEARCHES = 2

DOCUMENTS = [
    {"id": 1, "title": "Vacation policy", "text": "Employees get 30 vacation days per year."},
    {"id": 2, "title": "Remote work", "text": "You can work remote three days per week."},
    {"id": 3, "title": "Expenses", "text": "Send your receipts before the 5th of each month."},
]
SYNONYMS = {"holidays": "vacation", "home": "remote", "invoices": "receipts"}
IGNORED_WORDS = {"what", "when", "where", "many", "days", "have", "from", "your", "does", "week"}


def get_words(text: str) -> set[str]:
    return {w for w in re.findall(r"\w+", text.lower()) if len(w) > 3} - IGNORED_WORDS


# --- Graph ---
class State(TypedDict, total=False):
    question: str
    query: str  # what we search. It can change; the question does not.
    documents: list[dict]
    searches: int
    answer: str


async def retrieve(state: State) -> State:
    words = get_words(state["query"])
    found = [d for d in DOCUMENTS if words & get_words(d["title"] + " " + d["text"])]
    logger.info("search query=%r found=%d", state["query"], len(found))
    return {"documents": found, "searches": state.get("searches", 0) + 1}


async def rewrite(state: State) -> State:
    words = re.findall(r"\w+", state["query"].lower())
    return {"query": " ".join(SYNONYMS.get(word, word) for word in words)}


async def generate(state: State) -> State:
    facts = " ".join(f"{d['text']} [{d['id']}]" for d in state["documents"])
    return {"answer": facts}


# Saying "I don't know" is better than inventing an answer
async def give_up(state: State) -> State:
    return {"answer": "I could not find that in the documents."}


def check_results(state: State) -> Literal["generate", "rewrite", "give_up"]:
    if state["documents"]:
        return "generate"
    return "rewrite" if state["searches"] < MAX_SEARCHES else "give_up"


builder = StateGraph(State)
for node in (retrieve, rewrite, generate, give_up):
    builder.add_node(node)
builder.add_edge(START, "retrieve")
builder.add_conditional_edges("retrieve", check_results)
builder.add_edge("rewrite", "retrieve")
builder.add_edge("generate", END)
builder.add_edge("give_up", END)
graph = builder.compile()


# --- API ---
app = FastAPI(title="Level 20 - Agentic RAG")


def check_api_key(key: Annotated[str, Depends(APIKeyHeader(name="X-API-Key"))]):
    # compare_digest always takes the same time, so nobody can guess the key by measuring it
    if not secrets.compare_digest(key.encode(), API_KEY.encode()):
        raise HTTPException(status_code=401, detail="Invalid API key")


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)  # a limit also controls the LLM cost


class Source(BaseModel):
    id: int
    title: str


class Answer(BaseModel):
    answer: str
    sources: list[Source]  # so the user can check where it came from
    searches: int


@app.post("/ask", dependencies=[Depends(check_api_key)])
async def ask(body: Question) -> Answer:
    try:
        async with asyncio.timeout(TIMEOUT_SECONDS):  # never wait forever for an LLM
            result = await graph.ainvoke({"question": body.question, "query": body.question})
    except TimeoutError:
        logger.warning("timeout after %s seconds", TIMEOUT_SECONDS)
        raise HTTPException(status_code=504, detail="It took too long, try again")
    return Answer(
        answer=result["answer"], sources=result["documents"], searches=result["searches"]
    )


# Docker, Kubernetes or your hosting call this to know if the app is alive
@app.get("/health")
async def health():
    return {"status": "ok"}

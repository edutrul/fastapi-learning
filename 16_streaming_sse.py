"""Level 16 - Streaming and Server-Sent Events (SSE): send the answer in pieces.

This is how chat apps show the text word by word.
Open http://127.0.0.1:8001/ in the browser to see it. /docs waits for the end.
"""

import asyncio
from collections.abc import AsyncIterable

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.sse import EventSourceResponse, ServerSentEvent

app = FastAPI(title="Level 16 - Streaming and SSE")

ANSWER = "FastAPI can send this answer word by word"


# `yield` gives one piece at a time, instead of one big `return`
async def generate_words() -> AsyncIterable[str]:
    for word in ANSWER.split():
        yield word + " "
        await asyncio.sleep(0.3)


# 1. Plain streaming: just pieces of text
@app.get("/stream")
async def stream():
    return StreamingResponse(generate_words(), media_type="text/plain")


# 2. SSE: each piece is an event with a name and data. Browsers understand it natively.
@app.get("/events", response_class=EventSourceResponse)
async def events() -> AsyncIterable[ServerSentEvent]:
    async for word in generate_words():
        yield ServerSentEvent(event="word", data={"text": word})
    yield ServerSentEvent(event="done", data={"text": ""})


# 3. A small page that listens to /events
@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def page():
    return """
    <h1>SSE demo</h1>
    <button onclick="start()">Ask</button>
    <p id="answer"></p>
    <script>
      function start() {
        const answer = document.getElementById("answer");
        answer.textContent = "";
        const source = new EventSource("/events");
        source.addEventListener("word", (e) => answer.textContent += JSON.parse(e.data).text);
        // Without close(), the browser would connect again and repeat everything
        source.addEventListener("done", () => source.close());
      }
    </script>
    """

"""Level 10 - Lifespan: code that runs once when the server starts and once when it stops.

Use it for things that are slow to create and that every request shares:
database pools, HTTP clients, AI models.
"""

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request


class FakeModel:
    def predict(self, text: str) -> str:
        return "question" if text.strip().endswith("?") else "statement"


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("START: loading the model...")
    await asyncio.sleep(1)  # pretend it is slow
    app.state.model = FakeModel()
    app.state.requests = 0

    yield  # the server answers requests while we are here

    print(f"STOP: cleaning up after {app.state.requests} requests")


app = FastAPI(title="Level 10 - Lifespan", lifespan=lifespan)


# request.app.state gives you what lifespan created
@app.get("/predict")
async def predict(text: str, request: Request):
    state = request.app.state
    state.requests += 1
    return {"text": text, "result": state.model.predict(text), "requests": state.requests}

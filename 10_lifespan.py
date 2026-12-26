"""Level 10 - Lifespan: code that runs once when the server starts and once when it stops.

Use it for things that are slow to create and that every request shares:
database pools, HTTP clients, AI models.
"""

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request


class FakeModel:
    fake_string: str = "This is just a fake string"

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
    print("text value is: ", text)
    state = request.app.state

    # Run it twice: state.model shows the same 0x... because it is the same object
    print("request", request)
    print("request.app", request.app)
    print("request.app.state", request.app.state)
    print("state.model", state.model)
    print("state.model.fake_string", state.model.fake_string)
    print("state.model.predict(text)..: ", state.model.predict(text))

    state.requests += 1
    return {"text": text, "result": state.model.predict(text), "requests": state.requests}

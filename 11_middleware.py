"""Level 11 - Middleware: code that runs around every request."""

import time
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Level 11 - Middleware")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    # Before the endpoint
    request_id = str(uuid.uuid4())[:8]
    request.state.request_id = request_id
    start = time.perf_counter()

    response = await call_next(request)  # runs the endpoint

    # After the endpoint
    ms = (time.perf_counter() - start) * 1000
    response.headers["X-Request-ID"] = request_id
    print(f"LOG REQUEST HERE...: [{request_id}] {request.method} {request.url.path} -> {response.status_code} in {ms:.1f} ms")
    return response


# A ready-made middleware. CORS lets a web page from another address
# (for example a React app on port 3000) read the answers of this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/hello")
def hello(request: Request):
    return {"message": "Hello", "request_id": request.state.request_id}

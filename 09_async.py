"""Level 09 - async/await: do other work while you wait.

Rule: use `async def` when you `await` things. If your library
is not async (it blocks), use a normal `def`.
"""

import asyncio
import time

from fastapi import FastAPI

app = FastAPI(title="Level 09 - Async")


async def call_service(name: str) -> str:
    """Pretend to call another API that takes 1 second."""
    await asyncio.sleep(1)
    return f"{name} ready"


# One after the other: about 3 seconds
@app.get("/sequential")
async def sequential():
    start = time.perf_counter()
    results = [
        await call_service("users"),
        await call_service("documents"),
        await call_service("search"),
    ]
    return {"seconds": round(time.perf_counter() - start, 1), "results": results}


# All at the same time: about 1 second
@app.get("/concurrent")
async def concurrent():
    start = time.perf_counter()
    results = await asyncio.gather(
        call_service("users"),
        call_service("documents"),
        call_service("search"),
    )
    return {"seconds": round(time.perf_counter() - start, 1), "results": results}


# OK: FastAPI runs a normal `def` in another thread, so the server stays free
@app.get("/blocking-ok")
def blocking_ok():
    time.sleep(3)
    return {"message": "other requests could run while I was sleeping"}


# BAD: time.sleep inside `async def` freezes the whole server for 3 seconds
@app.get("/blocking-bad")
async def blocking_bad():
    time.sleep(3)
    return {"message": "nobody else could use the server while I was sleeping"}


@app.get("/ping")
async def ping():
    return {"message": "pong"}

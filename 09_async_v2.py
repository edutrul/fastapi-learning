"""Level 09 v2 - Find what blocks the event loop.

Run it with PYTHONASYNCIODEBUG=1 (the PyCharm run button already does it):

    PYTHONASYNCIODEBUG=1 uv run uvicorn 09_async_v2:app --reload --port 8001

Python then warns when something blocks the loop for more than 0.1 seconds:

    Executing <Task ...> took 2.005 seconds

Use this mode only while developing, because it makes the app slower.
"""

import asyncio
import time

from fastapi import FastAPI

app = FastAPI(title="Level 09 v2 - Blocking the event loop")


def heavy_work() -> int:
    """Pure calculation: nothing to wait for, so nothing to await."""
    return sum(i * i for i in range(40_000_000))


# BAD: a slow call without await
@app.get("/bad-sleep")
async def bad_sleep():
    time.sleep(2)
    return {"message": "I blocked everyone"}


# GOOD: while this one waits, the loop attends other requests
@app.get("/good-sleep")
async def good_sleep():
    await asyncio.sleep(2)
    return {"message": "I blocked nobody"}


# BAD: it is not only sleep, heavy calculations block too
@app.get("/bad-heavy")
async def bad_heavy():
    return {"result": heavy_work()}


# BETTER, not perfect: the calculation runs in another thread, so the loop can work
# in between. But Python threads take turns to calculate (the GIL), so the others
# get a bit slower and you may still see a small warning. For really heavy work,
# use another process or a job queue.
@app.get("/good-heavy")
async def good_heavy():
    return {"result": await asyncio.to_thread(heavy_work)}


# Run any of the others and then quickly this one. Does it answer right away?
@app.get("/ping")
async def ping():
    return {"message": "pong"}

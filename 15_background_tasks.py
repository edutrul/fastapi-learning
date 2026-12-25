"""Level 15 - Background tasks: answer now, finish the work later.

Good for small jobs, like sending an email. If the server stops, pending tasks are lost.
For important or heavy jobs, use a real queue such as Celery, ARQ or Dramatiq.
"""

import time

from fastapi import BackgroundTasks, FastAPI, HTTPException

app = FastAPI(title="Level 15 - Background Tasks")

reports: dict[int, str] = {}


def build_report(report_id: int):
    print(f"Report {report_id}: working...")
    try:
        time.sleep(3)  # pretend it is slow
        reports[report_id] = "done"
    except Exception:
        # The client already got its answer, so save the error where they can see it
        reports[report_id] = "failed"
        raise
    print(f"Report {report_id}: done")


# 202 means "accepted, but not finished yet"
@app.post("/reports", status_code=202)
def create_report(background_tasks: BackgroundTasks):
    report_id = len(reports) + 1
    reports[report_id] = "processing"
    # Pass the function and its arguments separately: build_report, not build_report()
    background_tasks.add_task(build_report, report_id)
    return {"id": report_id, "status": "processing"}


# The client asks here until the report is ready
@app.get("/reports/{report_id}")
def get_report(report_id: int):
    if report_id not in reports:
        raise HTTPException(status_code=404, detail="Report not found")
    return {"id": report_id, "status": reports[report_id]}

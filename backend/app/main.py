from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.automation.checker import is_safe, scan
from app.database import Session, TestRun

app = FastAPI(title="TestPilot AI")


class ScanRequest(BaseModel):
    url: str


@app.post("/scans")
def start_scan(data: ScanRequest):
    if not is_safe(data.url):
        raise HTTPException(400, "This URL is not allowed")

    report = scan(data.url)
    with Session() as db:
        db.add(TestRun(**report))
        db.commit()
    return report


@app.get("/scans")
def history():
    with Session() as db:
        runs = db.query(TestRun).order_by(TestRun.id.desc()).all()
        return [{"id": r.id, "website": r.website, "total": r.total,
                 "failed": r.failed, "created_at": r.created_at} for r in runs]
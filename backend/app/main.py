from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.auth import current_user_id, router as auth_router
from app.automation.checker import is_safe, scan
from app.database import Session, TestRun

app = FastAPI(title="TestPilot AI")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])
app.include_router(auth_router)


class ScanRequest(BaseModel):
    url: str


@app.post("/scans")
def start_scan(data: ScanRequest, user_id: int = Depends(current_user_id)):
    if not is_safe(data.url):
        raise HTTPException(400, "This URL is not allowed")

    report = scan(data.url)
    with Session() as db:
        db.add(TestRun(user_id=user_id, **report))
        db.commit()
    return report


@app.get("/scans")
def history(user_id: int = Depends(current_user_id)):
    with Session() as db:
        runs = db.query(TestRun).filter_by(user_id=user_id).order_by(TestRun.id.desc()).all()
        return [{"id": r.id, "website": r.website, "total": r.total,
                 "failed": r.failed, "created_at": r.created_at} for r in runs]
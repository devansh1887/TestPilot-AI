from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.automation.checker import is_safe, scan

app = FastAPI(title="TestPilot AI")


class ScanRequest(BaseModel):
    url: str


@app.post("/scans")
def start_scan(data: ScanRequest):
    if not is_safe(data.url):
        raise HTTPException(400, "Cannot access the Private URL !!")
    return scan(data.url)
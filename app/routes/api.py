from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.db import get_db
from app.models.test_result import TestResult
from app.services.auth import get_current_user

router = APIRouter(prefix="/api")


@router.get("/stats")
async def get_stats(request: Request, db: Session = Depends(get_db)):
    if not get_current_user(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    total = db.query(TestResult).count()
    passed = db.query(TestResult).filter(TestResult.status == "passed").count()
    failed = db.query(TestResult).filter(TestResult.status.in_(["failed", "error"])).count()
    success_rate = round((passed / total * 100), 1) if total > 0 else 0

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "success_rate": success_rate,
    }

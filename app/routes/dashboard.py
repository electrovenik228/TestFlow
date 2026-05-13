from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func
from pathlib import Path
from app.database.db import get_db
from app.models.test_result import TestResult
from app.services.auth import get_current_user

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).parent.parent / "templates"))


@router.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    if not get_current_user(request):
        return RedirectResponse("/login", status_code=302)

    total = db.query(TestResult).count()
    passed = db.query(TestResult).filter(TestResult.status == "passed").count()
    failed = db.query(TestResult).filter(TestResult.status == "failed").count()
    errors = db.query(TestResult).filter(TestResult.status == "error").count()
    success_rate = round((passed / total * 100), 1) if total > 0 else 0

    recent = (
        db.query(TestResult)
        .order_by(TestResult.created_at.desc())
        .limit(8)
        .all()
    )

    run_ids = (
        db.query(TestResult.run_id, func.min(TestResult.created_at).label("run_at"))
        .group_by(TestResult.run_id)
        .order_by(func.min(TestResult.created_at).desc())
        .limit(5)
        .all()
    )

    run_stats = []
    for row in run_ids:
        r_pass = db.query(TestResult).filter(TestResult.run_id == row.run_id, TestResult.status == "passed").count()
        r_fail = db.query(TestResult).filter(TestResult.run_id == row.run_id, TestResult.status.in_(["failed", "error"])).count()
        run_stats.append({
            "run_id": row.run_id[:8],
            "run_at": row.run_at,
            "passed": r_pass,
            "failed": r_fail,
        })

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "total": total,
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "success_rate": success_rate,
        "recent": recent,
        "run_stats": run_stats,
        "user": get_current_user(request),
    })

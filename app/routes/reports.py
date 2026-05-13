from fastapi import APIRouter, Request, Depends, Query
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


@router.get("/reports", response_class=HTMLResponse)
async def reports_page(
    request: Request,
    db: Session = Depends(get_db),
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
):
    if not get_current_user(request):
        return RedirectResponse("/login", status_code=302)

    per_page = 15
    query = db.query(TestResult)
    if status:
        query = query.filter(TestResult.status == status)

    total_records = query.count()
    results = (
        query.order_by(TestResult.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )
    total_pages = max(1, (total_records + per_page - 1) // per_page)

    return templates.TemplateResponse("reports.html", {
        "request": request,
        "results": results,
        "status_filter": status,
        "page": page,
        "total_pages": total_pages,
        "total_records": total_records,
        "user": get_current_user(request),
    })

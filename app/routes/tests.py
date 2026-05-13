from fastapi import APIRouter, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from app.services.auth import get_current_user
from app.services.test_runner import discover_tests, run_tests, run_single_test

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).parent.parent / "templates"))


@router.get("/tests", response_class=HTMLResponse)
async def tests_page(request: Request):
    if not get_current_user(request):
        return RedirectResponse("/login", status_code=302)

    discovered = discover_tests()
    return templates.TemplateResponse("tests.html", {
        "request": request,
        "tests": discovered,
        "user": get_current_user(request),
    })


@router.post("/tests/run")
async def run_all_tests(request: Request, background_tasks: BackgroundTasks):
    if not get_current_user(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    background_tasks.add_task(run_tests)
    return JSONResponse({"status": "started", "mode": "all"})


@router.post("/tests/run-one")
async def run_one_test(request: Request, background_tasks: BackgroundTasks):
    if not get_current_user(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    body = await request.json()
    node_id = body.get("node_id", "").strip()
    if not node_id:
        return JSONResponse({"error": "node_id required"}, status_code=400)

    background_tasks.add_task(run_single_test, node_id)
    return JSONResponse({"status": "started", "mode": "single", "node_id": node_id})

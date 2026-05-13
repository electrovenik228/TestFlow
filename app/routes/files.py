from fastapi import APIRouter, Request, UploadFile, File, Form
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from app.services.auth import get_current_user
from app.services.file_manager import list_test_files, read_file, save_file, delete_file

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).parent.parent / "templates"))

MAX_SIZE = 512 * 1024  # 512 KB


@router.get("/files", response_class=HTMLResponse)
async def files_page(request: Request, view: str | None = None, error: str | None = None, success: str | None = None):
    if not get_current_user(request):
        return RedirectResponse("/login", status_code=302)

    files = list_test_files()
    file_content = None
    if view:
        try:
            file_content = read_file(view)
        except Exception:
            error = f"Cannot read '{view}'"
            view = None

    return templates.TemplateResponse("files.html", {
        "request": request,
        "files": files,
        "view": view,
        "file_content": file_content,
        "error": error,
        "success": success,
        "user": get_current_user(request),
    })


@router.post("/files/upload")
async def upload_file(request: Request, file: UploadFile = File(...)):
    if not get_current_user(request):
        return RedirectResponse("/login", status_code=302)

    content = await file.read(MAX_SIZE + 1)
    if len(content) > MAX_SIZE:
        return RedirectResponse(f"/files?error=File+too+large+(max+512KB)", status_code=302)

    err = save_file(file.filename, content)
    if err:
        return RedirectResponse(f"/files?error={err.replace(' ', '+')}", status_code=302)

    return RedirectResponse(f"/files?success=File+'{file.filename}'+uploaded+successfully&view={file.filename}", status_code=302)


@router.post("/files/delete")
async def delete_file_route(request: Request, filename: str = Form(...)):
    if not get_current_user(request):
        return RedirectResponse("/login", status_code=302)

    try:
        err = delete_file(filename)
        if err:
            return RedirectResponse(f"/files?error={err.replace(' ', '+')}", status_code=302)
    except Exception:
        return RedirectResponse("/files?error=File+not+found", status_code=302)

    return RedirectResponse(f"/files?success=File+'{filename}'+deleted", status_code=302)

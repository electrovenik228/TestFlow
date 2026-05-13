from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from pathlib import Path

from app.database.db import init_db
from app.routes.auth import router as auth_router
from app.routes.dashboard import router as dashboard_router
from app.routes.tests import router as tests_router
from app.routes.reports import router as reports_router
from app.routes.files import router as files_router
from app.routes.api import router as api_router

app = FastAPI(title="TestFlow", docs_url=None, redoc_url=None)

app.mount("/static", StaticFiles(directory=str(Path(__file__).parent / "app" / "static")), name="static")

app.include_router(auth_router)
app.include_router(dashboard_router)
app.include_router(tests_router)
app.include_router(reports_router)
app.include_router(files_router)
app.include_router(api_router)


@app.on_event("startup")
async def startup():
    init_db()


if __name__ == "__main__":
    import os
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)

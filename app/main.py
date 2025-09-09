from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes.auth import router as auth_router
from app.api.routes.resumes import router as resume_router
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.logging import setup_logging
setup_logging()

app = FastAPI(title="Resumes API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(resume_router)

@app.get("/health", tags=["infra"])
def health():
    return {"status": "ok"}

STATIC_DIR = Path(__file__).resolve().parents[1] / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/", include_in_schema=False)
def web_login():
    return FileResponse(STATIC_DIR / "login.html")

@app.get("/app", include_in_schema=False)
def web_app():
    return FileResponse(STATIC_DIR / "app.html")
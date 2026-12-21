"""Application entry point. Run with: uvicorn app.main:app --reload"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import CORS_ORIGINS
from app.database import create_local_tables
from app.groq_client import GroqError
from app.routes import router

create_local_tables()

app = FastAPI(title="Voice Assistant API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["X-Client-Id"],
)
app.include_router(router)


@app.exception_handler(GroqError)
def handle_groq_error(request: Request, error: GroqError):
    return JSONResponse({"detail": error.message}, status_code=error.status)


@app.get("/health")
def health():
    return {"status": "ok"}

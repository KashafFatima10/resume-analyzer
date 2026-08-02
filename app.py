"""
app.py
-------
Main FastAPI application. Serves:
  - GET  /                -> frontend HTML page
  - POST /upload          -> upload + process a resume PDF (routes/upload.py)
  - POST /analyze/{id}    -> run AI analysis on a stored resume (routes/analyze.py)
"""

from dotenv import load_dotenv
load_dotenv()  # Load GROQ_API_KEY etc. from .env before anything else runs

import traceback
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from routes import upload, analyze

app = FastAPI(title="AI Resume Analyzer & Career Assistant")


@app.exception_handler(Exception)
async def catch_all_exceptions(request: Request, exc: Exception):
    # Safety net: without this, an uncaught crash returns an HTML page,
    # which breaks the frontend's `response.json()` call with an error like
    # "Unexpected token 'I', 'Internal S'... is not valid JSON".
    print(f"=== Unhandled error on {request.url.path} ===")
    traceback.print_exc()
    return JSONResponse(status_code=500, content={"detail": f"Server error: {exc}"})

# Allow the frontend (served from same app, but useful if you split it later)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files (CSS/JS) and HTML templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# API routes
app.include_router(upload.router)
app.include_router(analyze.router)


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
async def health_check():
    return {"status": "ok"}

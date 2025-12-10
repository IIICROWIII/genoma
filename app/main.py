from __future__ import annotations

import io
from typing import Any, List, Optional

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from starlette.exceptions import HTTPException as StarletteHTTPException

from app.db.connection import init_db
from app.config import settings
from app.db.sample_data import seed_sample_data

from app.services.search_service import SearchService
from app.services.scraping_service import ScrapingService
from app.services.pdf_service import PdfService

# FastAPI app
app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

# Templates and static files
templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Services
search_service = SearchService()
scraping_service = ScrapingService()
pdf_service = PdfService()


# -----------------------------
# Global exception handlers
# -----------------------------
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> HTMLResponse:
    return templates.TemplateResponse(
        "error.html",
        {
            "request": request,
            "title": "Error",
            "status_code": exc.status_code,
            "detail": "Something went wrong. Please try again.",
        },
        status_code=exc.status_code,
    )


@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request,
    exc: Exception,
) -> HTMLResponse:
    # You could log the exception here if needed
    return templates.TemplateResponse(
        "error.html",
        {
            "request": request,
            "title": "Server error",
            "status_code": 500,
            "detail": "Unexpected error. Please try again later.",
        },
        status_code=500,
    )


# -----------------------------
# Startup (DB init + sample data)
# -----------------------------
@app.on_event("startup")
def startup_event() -> None:
    init_db()
    seed_sample_data()
    print("[DEBUG] Application startup completed.")


# -----------------------------
# Routes
# -----------------------------
@app.get("/", response_class=HTMLResponse)
async def home_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "title": "Genoma – Home"},
    )


@app.get("/search", response_class=HTMLResponse)
async def search_page(
    request: Request,
    q: Optional[str] = None,
    search_type: str = "gene",
) -> HTMLResponse:
    print(f"[DEBUG] /search called with q={q!r}, search_type={search_type!r}")

    raw_query = q or ""
    query = raw_query.strip()

    results: List[Any] = []
    external_trials: List[dict[str, Any]] = []
    error_message: Optional[str] = None

    # Basic length limit to reduce abuse
    if len(query) > 200:
        error_message = "Query is too long."
        return templates.TemplateResponse(
            "search.html",
            {
                "request": request,
                "title": "Search – Genoma",
                "q": query,
                "search_type": search_type,
                "results": results,
                "external_trials": external_trials,
                "error": error_message,
            },
        )

    # Block clearly malicious characters for local DB search
    blocked_chars = ["{", "}", "$", ";", "<", ">", '"']
    if any(ch in query for ch in blocked_chars):
        local_query = ""
        print("[DEBUG] Local DB search disabled due to blocked characters in query.")
    else:
        local_query = query

    if query:
        # Local search (MongoDB) only if local_query is safe
        if search_type == "gene" and local_query:
            print("[DEBUG] Using local search: gene")
            results = search_service.search_gene(local_query)
        elif search_type == "disease" and local_query:
            print("[DEBUG] Using local search: disease")
            results = search_service.search_disease(local_query)
        elif search_type == "drug" and local_query:
            print("[DEBUG] Using local search: drug")
            results = search_service.search_drug(local_query)
        else:
            print("[DEBUG] Skipping local DB search (empty or unsafe query)")

        # External API is still called with the original query
        print("[DEBUG] Calling scraping_service.fetch_trials_for_disease")
        external_trials = scraping_service.fetch_trials_for_disease(query)
        print(f"[DEBUG] external_trials length = {len(external_trials)}")

    return templates.TemplateResponse(
        "search.html",
        {
            "request": request,
            "title": "Search – Genoma",
            "q": query,
            "search_type": search_type,
            "results": results,
            "external_trials": external_trials,
            "error": error_message,
        },
    )


@app.get("/search/pdf")
async def search_pdf(
    q: str,
    search_type: str = "gene",
) -> StreamingResponse:
    """
    Generate a PDF report for the given search query.
    """
    print(f"[DEBUG] /search/pdf called with q={q!r}, search_type={search_type!r}")

    raw_query = q or ""
    query = raw_query.strip()

    results: List[Any] = []
    external_trials: List[dict[str, Any]] = []

    # Same sanitization logic for local DB query
    blocked_chars = ["{", "}", "$", ";", "<", ">", '"']
    if any(ch in query for ch in blocked_chars):
        local_query = ""
        print("[DEBUG] Local DB search disabled in PDF endpoint due to blocked characters.")
    else:
        local_query = query

    if search_type == "gene" and local_query:
        results = search_service.search_gene(local_query)
    elif search_type == "disease" and local_query:
        results = search_service.search_disease(local_query)
    elif search_type == "drug" and local_query:
        results = search_service.search_drug(local_query)

    # External trials are always fetched from API (or fallback)
    external_trials = scraping_service.fetch_trials_for_disease(query)

    pdf_bytes = pdf_service.build_search_report(
        query=query,
        search_type=search_type,
        results=results,
        external_trials=external_trials,
    )

    filename = f"genoma_{search_type}_{query.replace(' ', '_')}.pdf"
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )

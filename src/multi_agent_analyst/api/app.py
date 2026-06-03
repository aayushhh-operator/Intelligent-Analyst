from __future__ import annotations

import time
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from multi_agent_analyst.api.schemas import AnalyzeRequest, AnalyzeResponse
from multi_agent_analyst.api.service import PipelineExecutor
from multi_agent_analyst.app.config import get_settings

BASE_DIR = Path(__file__).resolve().parent


def create_app(executor: PipelineExecutor | None = None) -> FastAPI:
    app = FastAPI(
        title="Multi-Agent Analyst API",
        version="0.1.0",
        description="FastAPI backend and web frontend for Groq-powered multi-agent analytics.",
    )
    app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
    templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
    pipeline_executor = executor or PipelineExecutor()

    @app.get("/health")
    async def health() -> dict[str, str | bool]:
        settings = get_settings()
        return {
            "status": "ok",
            "groq_configured": bool(settings.groq_api_key),
        }

    @app.get("/", response_class=HTMLResponse)
    async def index(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(
            request,
            "index.html",
            {"app_name": "Multi-Agent Analyst"},
        )

    @app.post("/api/analyze", response_model=AnalyzeResponse)
    async def analyze(payload: AnalyzeRequest) -> AnalyzeResponse:
        started_at = time.perf_counter()
        try:
            result = await run_in_threadpool(pipeline_executor.invoke, payload.query)
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=500, detail=f"Analysis failed: {exc}") from exc

        duration_ms = int((time.perf_counter() - started_at) * 1000)
        return AnalyzeResponse(**result, duration_ms=duration_ms)

    return app


app = create_app()

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class InvestigationPlan(BaseModel):
    steps: list[str] = Field(default_factory=list)


class SQLResponse(BaseModel):
    sql: str


class InsightResponse(BaseModel):
    insights: list[str] = Field(default_factory=list)


class CriticResponse(BaseModel):
    approved: bool = True
    issues: list[str] = Field(default_factory=list)


class ReportResponse(BaseModel):
    summary: str
    recommendations: list[str] = Field(default_factory=list)


class VisualizationResponse(BaseModel):
    charts: list[str] = Field(default_factory=list)


class ExecutionResponse(BaseModel):
    row_count: int
    rows: list[dict[str, Any]] = Field(default_factory=list)

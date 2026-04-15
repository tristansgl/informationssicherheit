"""Pydantic models for request/response validation."""

from pydantic import BaseModel, Field


class PasswordRequest(BaseModel):
    password: str = Field(..., min_length=1, max_length=1000)


class PenaltyBreakdown(BaseModel):
    common_password: int = 0
    patterns: int = 0
    dictionary_like: int = 0
    details: list[str] = []


class ScoreBreakdown(BaseModel):
    length: int = 0
    diversity: int = 0
    entropy: float = 0.0
    uniqueness: int = 0
    penalties: PenaltyBreakdown = PenaltyBreakdown()


class AnalysisResult(BaseModel):
    score: int
    label: str
    breakdown: ScoreBreakdown
    suggestions: list[str]


class BulkResultItem(BaseModel):
    password: str
    score: int
    label: str
    suggestions: list[str]


class BulkSummary(BaseModel):
    total: int
    weak: int
    medium: int
    strong: int
    average_score: float


class BulkResponse(BaseModel):
    results: list[BulkResultItem]
    summary: BulkSummary

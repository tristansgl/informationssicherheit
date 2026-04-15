"""API route definitions."""

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from .models import AnalysisResult, BulkResponse, BulkResultItem, BulkSummary, PasswordRequest
from .scoring import analyze_password

router = APIRouter()

MAX_FILE_SIZE = 1_000_000  # 1 MB
MAX_PASSWORDS = 10_000


@router.post("/analyze", response_model=AnalysisResult)
async def analyze(request: PasswordRequest) -> AnalysisResult:
    """Analyze a single password."""
    return analyze_password(request.password)


@router.post("/analyze-bulk", response_model=BulkResponse)
async def analyze_bulk(file: UploadFile = File(...)) -> BulkResponse:
    """Analyze multiple passwords from an uploaded text file."""
    if not file.filename or not file.filename.endswith(".txt"):
        raise HTTPException(status_code=400, detail="Only .txt files are accepted")

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail=f"File too large (max {MAX_FILE_SIZE // 1000} KB)")

    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be UTF-8 encoded text")

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) > MAX_PASSWORDS:
        raise HTTPException(status_code=413, detail=f"Too many passwords (max {MAX_PASSWORDS})")
    if not lines:
        raise HTTPException(status_code=400, detail="File contains no passwords")

    results: list[BulkResultItem] = []
    weak = medium = strong = 0
    total_score = 0

    for pw in lines:
        analysis = analyze_password(pw)
        results.append(BulkResultItem(
            password=pw,
            score=analysis.score,
            label=analysis.label,
            suggestions=analysis.suggestions,
        ))
        total_score += analysis.score
        if analysis.label == "weak":
            weak += 1
        elif analysis.label == "medium":
            medium += 1
        else:
            strong += 1

    summary = BulkSummary(
        total=len(results),
        weak=weak,
        medium=medium,
        strong=strong,
        average_score=round(total_score / len(results), 1),
    )

    return BulkResponse(results=results, summary=summary)


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}

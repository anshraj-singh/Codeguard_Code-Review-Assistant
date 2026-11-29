
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Query

from app.analyzer import analyze_code
from app.schemas import CodeReviewRequest
from app.database import (
    save_review,
    get_all_reviews,
    get_review_by_id
)


app = FastAPI(
    title="CodeGuard API",
    description="Automated Code Review Assistant",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to CodeGuard API",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/api/reviews")
def create_review(request: CodeReviewRequest):
    analysis_result = analyze_code(request.code)

    review_id = str(uuid4())

    review = {
    "review_id": review_id,
    "language": "python",
    "analysis_version": "1.1",
    "code": request.code,
    "summary": analysis_result["summary"],
    "findings": analysis_result["findings"],
    "syntax_error": analysis_result["syntax_error"],
    "score": analysis_result["score"],
    "lines_analyzed": analysis_result["lines_analyzed"],
    "created_at": datetime.now(timezone.utc).isoformat()
}

    try:
        save_review(review)

    except Exception as error:
        logger.exception("Failed to save review")

        raise HTTPException(
            status_code=503,
            detail="Review storage service is unavailable."
        )

    return {
    "review_id": review_id,
    "language": review["language"],
    "analysis_version": review["analysis_version"],
    "summary": analysis_result["summary"],
    "findings": analysis_result["findings"],
    "syntax_error": analysis_result["syntax_error"],
    "score": analysis_result["score"],
    "lines_analyzed": analysis_result["lines_analyzed"],
    "created_at": review["created_at"]
}


@app.get("/api/reviews")
def list_reviews(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    severity: str | None = Query(
        None,
        pattern="^(high|medium|low)$"
    )
):
    try:
        reviews = get_all_reviews(
            skip=skip,
            limit=limit,
            severity=severity
        )

        return {
            "count": len(reviews),
            "skip": skip,
            "limit": limit,
            "severity": severity,
            "reviews": reviews
        }

    except Exception as error:
        logger.exception("Failed to retrieve reviews")

    raise HTTPException(
        status_code=503,
        detail="Review history is temporarily unavailable."
    )


@app.get("/api/reviews/{review_id}")
def review_details(review_id: str):
    try:
        review = get_review_by_id(review_id)

        if review is None:
            raise HTTPException(
                status_code=404,
                detail="Review not found"
            )

        return review

    except HTTPException:
        raise

    except Exception as error:
        logger.exception("Failed to retrieve review details")

    raise HTTPException(
        status_code=503,
        detail="Review service is temporarily unavailable."
    )

from collections import defaultdict
from uuid import uuid4
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .models import Evaluation
from .schemas import EvaluationCreate, EvaluationRead, MetricsResponse

Base.metadata.create_all(bind=engine)
app = FastAPI(
    title="LLM Response Evaluation API",
    description="Record and analyse human-reviewed LLM response evaluations using a consistent four-dimension rubric.",
    version="1.0.0",
)

DIMENSIONS = ("instruction_following", "accuracy", "relevance", "clarity")

@app.get("/health")
def health():
    return {"status": "ok", "service": "llm-response-evaluation-api"}

@app.post("/evaluations", response_model=EvaluationRead, status_code=201)
def create_evaluation(payload: EvaluationCreate, db: Session = Depends(get_db)):
    record = Evaluation(id=str(uuid4()), **payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

@app.get("/evaluations", response_model=list[EvaluationRead])
def list_evaluations(
    category: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    statement = select(Evaluation).order_by(Evaluation.created_at.desc())
    if category:
        statement = statement.where(Evaluation.category == category.strip().lower())
    return list(db.scalars(statement.offset(offset).limit(limit)).all())

@app.get("/evaluations/{evaluation_id}", response_model=EvaluationRead)
def get_evaluation(evaluation_id: str, db: Session = Depends(get_db)):
    record = db.get(Evaluation, evaluation_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Evaluation not found")
    return record

@app.delete("/evaluations/{evaluation_id}", status_code=204)
def delete_evaluation(evaluation_id: str, db: Session = Depends(get_db)):
    record = db.get(Evaluation, evaluation_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Evaluation not found")
    db.delete(record)
    db.commit()

@app.get("/metrics", response_model=MetricsResponse)
def metrics(db: Session = Depends(get_db)):
    records = list(db.scalars(select(Evaluation)).all())
    if not records:
        return MetricsResponse(
            total_evaluations=0,
            overall_average=None,
            dimension_averages={dimension: 0.0 for dimension in DIMENSIONS},
            category_averages={},
        )

    dimension_averages = {
        dimension: round(sum(getattr(row, dimension) for row in records) / len(records), 2)
        for dimension in DIMENSIONS
    }
    category_scores = defaultdict(list)
    for row in records:
        category_scores[row.category].append(row.overall_score)
    category_averages = {
        category: round(sum(scores) / len(scores), 2)
        for category, scores in sorted(category_scores.items())
    }
    overall_average = round(
        sum(sum(getattr(row, d) for d in DIMENSIONS) / 4 for row in records) / len(records), 2
    )
    return MetricsResponse(
        total_evaluations=len(records),
        overall_average=overall_average,
        dimension_averages=dimension_averages,
        category_averages=category_averages,
    )

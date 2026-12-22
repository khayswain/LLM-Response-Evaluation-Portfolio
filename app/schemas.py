from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Optional

class EvaluationCreate(BaseModel):
    category: str = Field(min_length=1, max_length=80)
    prompt: str = Field(min_length=1, max_length=12000)
    response: str = Field(min_length=1, max_length=20000)
    instruction_following: int = Field(ge=1, le=5)
    accuracy: int = Field(ge=1, le=5)
    relevance: int = Field(ge=1, le=5)
    clarity: int = Field(ge=1, le=5)
    rationale: str = Field(min_length=1, max_length=4000)

    @field_validator("category")
    @classmethod
    def clean_category(cls, value: str) -> str:
        value = value.strip().lower()
        if not value:
            raise ValueError("Category cannot be blank")
        return value

class EvaluationRead(EvaluationCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str
    overall_score: float
    created_at: datetime

class MetricsResponse(BaseModel):
    total_evaluations: int
    overall_average: Optional[float]
    dimension_averages: dict[str, float]
    category_averages: dict[str, float]

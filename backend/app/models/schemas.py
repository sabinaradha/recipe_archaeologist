from __future__ import annotations
from datetime import datetime
from typing import Optional, Literal, Annotated
from pydantic import BaseModel, Field, ConfigDict


class HistoricalDescriptionInput(BaseModel):
    description: str = Field(
        ..., min_length=10, max_length=500,
        description="e.g., 'A Roman sweet made with honey, spelt, and bay leaves'"
    )
    model_config = ConfigDict(json_schema_extra={"example": {
        "description": "A Roman sweet made with honey, spelt, and bay leaves"
    }})


class HistoricalSource(BaseModel):
    cookbook_name: str
    era: str
    original_text: str
    page_reference: str
    relevance_score: float = Field(..., ge=0.0, le=1.0)
    model_config = ConfigDict(from_attributes=True)


class Ingredient(BaseModel):
    name: str
    quantity: str
    modern_substitute: Optional[str] = None
    notes: Optional[str] = None


class SafetyFlag(BaseModel):
    ingredient: str
    risk_level: Literal["safe", "caution", "dangerous", "toxic"]
    historical_context: str
    modern_equivalent: Optional[str] = None
    warning_message: str


class DraftRecipe(BaseModel):
    title: str
    historical_period: str
    sources: list[HistoricalSource]
    ingredients: list[Ingredient]
    instructions: list[str]
    safety_flags: list[SafetyFlag]
    confidence_score: float = Field(..., ge=0.0, le=1.0)


class HitlFeedback(BaseModel):
    session_id: str
    approve: bool
    feedback_type: Optional[Literal["substitution", "instruction", "safety", "other"]] = None
    feedback_text: Optional[str] = None
    suggested_changes: Optional[str] = None


class FinalRecipe(BaseModel):
    session_id: str
    title: str
    historical_period: str
    sources: list[HistoricalSource]
    ingredients: list[Ingredient]
    instructions: list[str]
    safety_notes: list[str]
    historical_fun_fact: str
    status: Literal["approved", "rejected", "modified"]


class AgentStep(BaseModel):
    step_name: str
    step_number: int
    status: Literal["pending", "running", "completed", "failed", "waiting_hitl"]
    output_summary: str
    timestamp: datetime

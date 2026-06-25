from __future__ import annotations
import operator
from typing import Optional, Annotated
from typing_extensions import TypedDict

from app.models.schemas import (
    HistoricalSource, DraftRecipe, SafetyFlag,
    HitlFeedback, FinalRecipe, AgentStep
)


class RecipeState(TypedDict):
    session_id: str
    user_description: str
    sources: Annotated[list[HistoricalSource], operator.add]
    draft_recipe: Optional[DraftRecipe]
    safety_flags: Annotated[list[SafetyFlag], operator.add]
    hitl_required: bool
    hitl_feedback: Optional[HitlFeedback]
    final_recipe: Optional[FinalRecipe]
    current_step: str
    error_message: Optional[str]
    chain_log: Annotated[list[AgentStep], operator.add]

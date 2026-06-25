from __future__ import annotations
import logging
import json
from datetime import datetime, timezone
from typing import Literal

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt

from app.models.state import RecipeState
from app.models.schemas import FinalRecipe, AgentStep, HitlFeedback
from app.agents.research_agent import run_research_agent
from app.agents.reasoning_agent import run_reasoning_agent
from app.agents.safety_agent import run_safety_agent
from app.config import settings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage

logger = logging.getLogger(__name__)


FINALIZER_PROMPT = """You are a culinary historian writing the final version of a reconstructed historical recipe.

Generate a compelling historical fun fact about this dish in 2-3 sentences.

Return ONLY a JSON object:
{"historical_fun_fact": "string"}

No markdown, no explanation."""


def _run_finalizer(state: RecipeState) -> dict:
    """Assemble the final recipe after HITL approval."""
    logger.info(f"[{state['session_id']}] Finalizer running...")

    draft = state.get("draft_recipe")
    if not draft:
        return {"current_step": "error", "error_message": "No draft recipe to finalize."}

    feedback = state.get("hitl_feedback")
    status = "approved"
    if feedback:
        if feedback.approve:
            status = "approved"
        elif feedback.suggested_changes:
            status = "modified"
        else:
            status = "rejected"

    # Generate fun fact
    try:
        llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.7,
        )
        messages = [
            SystemMessage(content=FINALIZER_PROMPT),
            HumanMessage(content=f"Recipe: {draft.title} from {draft.historical_period}"),
        ]
        response = llm.invoke(messages)
        raw = response.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        fun_fact_data = json.loads(raw.strip())
        historical_fun_fact = fun_fact_data.get("historical_fun_fact", "")
    except Exception:
        historical_fun_fact = f"This recipe dates back to {draft.historical_period}, when cooks had no written measurements and relied entirely on experience and memory."

    safety_notes = [f.warning_message for f in draft.safety_flags if f.risk_level != "safe"]

    final = FinalRecipe(
        session_id=state["session_id"],
        title=draft.title,
        historical_period=draft.historical_period,
        sources=draft.sources,
        ingredients=draft.ingredients,
        instructions=draft.instructions,
        safety_notes=safety_notes,
        historical_fun_fact=historical_fun_fact,
        status=status,
    )

    completed_step = AgentStep(
        step_name="Finalizer",
        step_number=4,
        status="completed",
        output_summary=f"Recipe '{final.title}' finalized and ready.",
        timestamp=datetime.now(timezone.utc),
    )

    return {
        "final_recipe": final,
        "current_step": "complete",
        "chain_log": [completed_step],
    }


def _hitl_node(state: RecipeState) -> dict:
    """HITL interrupt node — pauses the graph and waits for user input."""
    logger.info(f"[{state['session_id']}] HITL gate: waiting for human review")
    
    hitl_step = AgentStep(
        step_name="Human Review",
        step_number=3,
        status="waiting_hitl",
        output_summary="Waiting for your review of the draft recipe...",
        timestamp=datetime.now(timezone.utc),
    )

    # Interrupt — LangGraph will pause here until resumed with feedback
    feedback = interrupt("Awaiting human review of draft recipe.")
    
    return {
        "hitl_feedback": feedback,
        "current_step": "reasoning" if not feedback.get("approve", True) else "finalize",
        "chain_log": [hitl_step],
    }


def _route_after_safety(state: RecipeState) -> Literal["hitl_gate", "finalize"]:
    if state.get("hitl_required"):
        return "hitl_gate"
    return "finalize"


def _route_after_hitl(state: RecipeState) -> Literal["reasoning", "finalize"]:
    feedback = state.get("hitl_feedback")
    if feedback and not feedback.approve:
        return "reasoning"
    return "finalize"


def build_graph() -> tuple[StateGraph, MemorySaver]:
    """Build and compile the LangGraph recipe reconstruction graph."""
    checkpointer = MemorySaver()

    builder = StateGraph(RecipeState)

    builder.add_node("research", run_research_agent)
    builder.add_node("reasoning", run_reasoning_agent)
    builder.add_node("safety", run_safety_agent)
    builder.add_node("hitl_gate", _hitl_node)
    builder.add_node("finalize", _run_finalizer)

    builder.set_entry_point("research")
    builder.add_edge("research", "reasoning")
    builder.add_edge("reasoning", "safety")
    builder.add_conditional_edges("safety", _route_after_safety, {
        "hitl_gate": "hitl_gate",
        "finalize": "finalize",
    })
    builder.add_conditional_edges("hitl_gate", _route_after_hitl, {
        "reasoning": "reasoning",
        "finalize": "finalize",
    })
    builder.add_edge("finalize", END)

    graph = builder.compile(checkpointer=checkpointer, interrupt_before=["hitl_gate"])
    return graph, checkpointer


# Singleton
_graph_instance = None
_checkpointer_instance = None


def get_graph():
    global _graph_instance, _checkpointer_instance
    if _graph_instance is None:
        _graph_instance, _checkpointer_instance = build_graph()
    return _graph_instance, _checkpointer_instance

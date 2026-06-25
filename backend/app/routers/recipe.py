from __future__ import annotations
import uuid
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    HistoricalDescriptionInput, AgentStep, HitlFeedback, FinalRecipe
)
from app.models.state import RecipeState
from app.agents.graph import get_graph

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/recipe", tags=["recipe"])


def _get_chain_log(state: dict) -> list[AgentStep]:
    return state.get("chain_log", [])


def _state_snapshot(graph, config) -> dict:
    """Get current state from the graph checkpoint."""
    try:
        snap = graph.get_state(config)
        return snap.values if snap else {}
    except Exception:
        return {}


@router.post("/start", response_model=AgentStep)
async def start_recipe(body: HistoricalDescriptionInput):
    """Start recipe reconstruction pipeline. Returns session_id in the step's output_summary."""
    session_id = str(uuid.uuid4())
    graph, _ = get_graph()
    config = {"configurable": {"thread_id": session_id}}

    initial_state: RecipeState = {
        "session_id": session_id,
        "user_description": body.description,
        "sources": [],
        "draft_recipe": None,
        "safety_flags": [],
        "hitl_required": False,
        "hitl_feedback": None,
        "final_recipe": None,
        "current_step": "research",
        "error_message": None,
        "chain_log": [],
    }

    first_step = AgentStep(
        step_name="Pipeline Started",
        step_number=0,
        status="running",
        output_summary=f"SESSION:{session_id}",
        timestamp=datetime.now(timezone.utc),
    )

    # Run graph in background (non-blocking via streaming)
    try:
        # Stream events — graph runs until interrupt or END
        for _ in graph.stream(initial_state, config=config):
            pass
    except Exception as e:
        logger.error(f"Graph stream error for {session_id}: {e}")

    return first_step


@router.get("/status/{session_id}")
async def get_status(session_id: str):
    """Poll current graph state."""
    graph, _ = get_graph()
    config = {"configurable": {"thread_id": session_id}}
    state = _state_snapshot(graph, config)

    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    # Serialize to JSON-safe dict
    result = {}
    for k, v in state.items():
        if hasattr(v, "model_dump"):
            result[k] = v.model_dump()
        elif isinstance(v, list):
            result[k] = [
                item.model_dump() if hasattr(item, "model_dump") else item
                for item in v
            ]
        else:
            result[k] = v

    return result


@router.post("/hitl/{session_id}", response_model=AgentStep)
async def submit_hitl(session_id: str, body: HitlFeedback):
    """Submit HITL feedback to resume the paused graph."""
    graph, _ = get_graph()
    config = {"configurable": {"thread_id": session_id}}

    state = _state_snapshot(graph, config)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    if state.get("current_step") not in ("hitl", "safety") and not state.get("hitl_required"):
        raise HTTPException(status_code=400, detail="Session is not awaiting HITL review")

    try:
        # Update state with feedback and resume
        graph.update_state(
            config,
            {
                "hitl_feedback": body,
                "hitl_required": False,
                "current_step": "finalize" if body.approve else "reasoning",
            },
            as_node="hitl_gate",
        )

        # Resume execution
        for _ in graph.stream(None, config=config):
            pass

    except Exception as e:
        logger.error(f"HITL resume error for {session_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

    updated_state = _state_snapshot(graph, config)
    chain = updated_state.get("chain_log", [])

    return AgentStep(
        step_name="HITL Processed",
        step_number=4,
        status="completed" if body.approve else "running",
        output_summary="Feedback received. " + ("Finalizing recipe..." if body.approve else "Revising recipe..."),
        timestamp=datetime.now(timezone.utc),
    )


@router.get("/final/{session_id}", response_model=FinalRecipe)
async def get_final_recipe(session_id: str):
    """Get the final recipe after pipeline completes."""
    graph, _ = get_graph()
    config = {"configurable": {"thread_id": session_id}}
    state = _state_snapshot(graph, config)

    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    final = state.get("final_recipe")
    if not final:
        raise HTTPException(status_code=202, detail="Recipe not yet finalized")

    if hasattr(final, "model_dump"):
        return final
    return FinalRecipe(**final)


@router.get("/chain/{session_id}", response_model=list[AgentStep])
async def get_chain(session_id: str):
    """Get the agent chain visualization log."""
    graph, _ = get_graph()
    config = {"configurable": {"thread_id": session_id}}
    state = _state_snapshot(graph, config)

    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    chain = state.get("chain_log", [])
    return [
        item if isinstance(item, AgentStep) else AgentStep(**item)
        for item in chain
    ]


@router.get("/draft/{session_id}")
async def get_draft(session_id: str):
    """Get the draft recipe (for HITL review)."""
    graph, _ = get_graph()
    config = {"configurable": {"thread_id": session_id}}
    state = _state_snapshot(graph, config)

    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    draft = state.get("draft_recipe")
    if not draft:
        raise HTTPException(status_code=202, detail="Draft not yet available")

    if hasattr(draft, "model_dump"):
        return draft.model_dump()
    return draft

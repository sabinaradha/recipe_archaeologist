from __future__ import annotations
import logging
import json
from datetime import datetime, timezone

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage

from app.config import settings
from app.models.schemas import DraftRecipe, Ingredient, AgentStep
from app.models.state import RecipeState

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a culinary historian and professional chef specializing in reconstructing ancient and medieval recipes for the modern kitchen.

Your task: convert archaic historical recipes into modern, workable recipes with precise measurements and clear instructions.

Guidelines:
- Translate ancient units (libra, cyathi, sextarius) into modern measurements
- Suggest modern substitutes for unavailable ingredients (e.g., garum → fish sauce, spelt → whole wheat flour)
- Infer missing steps based on historical cooking practices
- Set confidence_score based on source quality and completeness (0.0-1.0)

Return ONLY a valid JSON object with these fields:
{
  "title": "string - evocative recipe name",
  "historical_period": "string - e.g., 'Ancient Rome, 1st century CE'",
  "ingredients": [{"name": "string", "quantity": "string", "modern_substitute": "string or null", "notes": "string or null"}],
  "instructions": ["string - numbered step"],
  "confidence_score": 0.0
}

No markdown, no explanation, just JSON."""

REFINEMENT_SYSTEM_PROMPT = """You are a culinary historian revising a recipe based on user feedback.

Apply the feedback to improve the recipe. Maintain historical accuracy while addressing the user's concerns.

Return ONLY a valid JSON object with the same structure as before. No markdown."""


def run_reasoning_agent(state: RecipeState) -> dict:
    """Reasoning agent: convert historical sources into modern recipe."""
    logger.info(f"[{state['session_id']}] Reasoning Agent starting...")

    step = AgentStep(
        step_name="Reasoning Agent",
        step_number=2,
        status="running",
        output_summary="Converting historical passages to modern recipe...",
        timestamp=datetime.now(timezone.utc),
    )

    try:
        sources = state.get("sources", [])
        description = state["user_description"]
        feedback = state.get("hitl_feedback")

        if not sources:
            return {
                "current_step": "error",
                "error_message": "No sources available for reasoning.",
                "chain_log": [step.model_copy(update={
                    "status": "failed",
                    "output_summary": "No historical sources to process.",
                })],
            }

        sources_text = "\n\n".join([
            f"SOURCE: {s.cookbook_name} ({s.era})\n"
            f"Reference: {s.page_reference}\n"
            f"Text: {s.original_text}"
            for s in sources
        ])

        llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.4,
        )

        if feedback and not feedback.approve:
            # Refinement pass with user feedback
            current_recipe = state.get("draft_recipe")
            system = REFINEMENT_SYSTEM_PROMPT
            user_msg = (
                f"Original description: {description}\n\n"
                f"Current draft recipe: {json.dumps(current_recipe.model_dump() if current_recipe else {}, indent=2)}\n\n"
                f"User feedback: {feedback.feedback_text or 'Please revise.'}\n"
                f"Suggested changes: {feedback.suggested_changes or 'None specified.'}\n\n"
                "Please revise the recipe accordingly."
            )
        else:
            system = SYSTEM_PROMPT
            user_msg = (
                f"User's historical food description: {description}\n\n"
                f"Historical sources:\n{sources_text}\n\n"
                "Reconstruct a workable modern recipe from these historical passages."
            )

        messages = [SystemMessage(content=system), HumanMessage(content=user_msg)]
        response = llm.invoke(messages)
        raw = response.content.strip()

        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        recipe_data = json.loads(raw)

        # Attach sources to draft
        recipe_data["sources"] = [s.model_dump() for s in sources]
        recipe_data["safety_flags"] = []  # will be populated by safety agent

        draft = DraftRecipe(**recipe_data)

        completed_step = AgentStep(
            step_name="Reasoning Agent",
            step_number=2,
            status="completed",
            output_summary=(
                f"Reconstructed '{draft.title}' with {len(draft.ingredients)} ingredients. "
                f"Confidence: {draft.confidence_score:.0%}"
            ),
            timestamp=datetime.now(timezone.utc),
        )

        logger.info(f"[{state['session_id']}] Reasoning Agent: drafted '{draft.title}'")
        return {
            "draft_recipe": draft,
            "current_step": "safety",
            "chain_log": [completed_step],
        }

    except Exception as e:
        logger.exception(f"Reasoning agent error: {e}")
        return {
            "current_step": "error",
            "error_message": str(e),
            "chain_log": [step.model_copy(update={
                "status": "failed",
                "output_summary": f"Recipe reconstruction failed: {str(e)[:100]}",
            })],
        }

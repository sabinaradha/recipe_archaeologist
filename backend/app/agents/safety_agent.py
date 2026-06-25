from __future__ import annotations
import logging
import json
from datetime import datetime, timezone

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage

from app.config import settings
from app.models.schemas import SafetyFlag, AgentStep
from app.models.state import RecipeState

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a food safety historian and toxicologist specializing in historical culinary practices.

Analyze the ingredients of this historical recipe and flag any safety concerns.

Known dangerous historical substances to check for:
- Lead-based sweeteners: sapa, defrutum (if cooked in lead vessels), sugar of lead
- Toxic herbs: pennyroyal (large amounts toxic/abortifacient), henbane, hemlock, nightshade
- Garum/fish sauce: generally safe, but note if preparation is described oddly
- Mercury, arsenic, or mineral-based colorings
- Ambergris/musk: generally safe in tiny amounts
- Raw eggs and unpasteurized products: modern food safety note
- Lard/animal fat: safe, but note for dietary restrictions

For each ingredient, assess safety and return a JSON array:
[
  {
    "ingredient": "ingredient name",
    "risk_level": "safe" | "caution" | "dangerous" | "toxic",
    "historical_context": "why it was used historically",
    "modern_equivalent": "safe modern substitute or null",
    "warning_message": "plain language explanation"
  }
]

Only include ingredients that are NOT safe (caution, dangerous, toxic) OR are notable historical items worth explaining (garum, unusual herbs). Skip obviously safe modern ingredients.

Return ONLY valid JSON array. No markdown."""


def run_safety_agent(state: RecipeState) -> dict:
    """Safety agent: flags potentially dangerous historical ingredients."""
    logger.info(f"[{state['session_id']}] Safety Agent starting...")

    step = AgentStep(
        step_name="Safety Agent",
        step_number=3,
        status="running",
        output_summary="Checking ingredient safety...",
        timestamp=datetime.now(timezone.utc),
    )

    try:
        draft = state.get("draft_recipe")
        if not draft:
            return {
                "current_step": "error",
                "error_message": "No draft recipe to safety-check.",
                "chain_log": [step.model_copy(update={
                    "status": "failed",
                    "output_summary": "No draft recipe found.",
                })],
            }

        ingredients_text = "\n".join([
            f"- {ing.name} ({ing.quantity})"
            + (f" [substitute for: {ing.modern_substitute}]" if ing.modern_substitute else "")
            for ing in draft.ingredients
        ])

        llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.1,
        )

        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=(
                f"Recipe: {draft.title} ({draft.historical_period})\n\n"
                f"Ingredients:\n{ingredients_text}\n\n"
                "Check these ingredients for historical safety concerns."
            )),
        ]

        response = llm.invoke(messages)
        raw = response.content.strip()

        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        flags_data = json.loads(raw)
        safety_flags = [SafetyFlag(**f) for f in flags_data]

        # Determine if HITL is required
        high_risk = any(
            f.risk_level in ("dangerous", "toxic") for f in safety_flags
        )
        low_confidence = draft.confidence_score < 0.7
        hitl_required = high_risk or low_confidence

        dangerous_count = sum(1 for f in safety_flags if f.risk_level in ("dangerous", "toxic"))
        caution_count = sum(1 for f in safety_flags if f.risk_level == "caution")

        summary_parts = []
        if dangerous_count:
            summary_parts.append(f"{dangerous_count} dangerous ingredient(s) flagged")
        if caution_count:
            summary_parts.append(f"{caution_count} caution(s) noted")
        if not safety_flags:
            summary_parts.append("All ingredients are safe")

        completed_step = AgentStep(
            step_name="Safety Agent",
            step_number=3,
            status="waiting_hitl" if hitl_required else "completed",
            output_summary=". ".join(summary_parts) + (". Human review required." if hitl_required else "."),
            timestamp=datetime.now(timezone.utc),
        )

        # Update draft recipe with safety flags
        updated_draft = draft.model_copy(update={"safety_flags": safety_flags})

        logger.info(
            f"[{state['session_id']}] Safety Agent: {len(safety_flags)} flags, "
            f"HITL required: {hitl_required}"
        )

        return {
            "draft_recipe": updated_draft,
            "safety_flags": safety_flags,
            "hitl_required": hitl_required,
            "current_step": "hitl" if hitl_required else "finalize",
            "chain_log": [completed_step],
        }

    except Exception as e:
        logger.exception(f"Safety agent error: {e}")
        return {
            "current_step": "error",
            "error_message": str(e),
            "chain_log": [step.model_copy(update={
                "status": "failed",
                "output_summary": f"Safety check failed: {str(e)[:100]}",
            })],
        }

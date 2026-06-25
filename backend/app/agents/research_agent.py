from __future__ import annotations
import logging
import json
from datetime import datetime, timezone

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage

from app.config import settings
from app.models.schemas import HistoricalSource, AgentStep
from app.models.state import RecipeState
from app.services.vector_store import similarity_search

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a historical food research specialist with deep knowledge of ancient and medieval cookbooks.

Given a vague food description and relevant cookbook passages, identify and return the most historically accurate sources.

For each source, return a JSON array with objects containing:
- cookbook_name: name of the cookbook
- era: historical period (e.g., "Ancient Rome", "Medieval England")
- original_text: the relevant passage text (max 300 chars)
- page_reference: chapter or recipe reference
- relevance_score: float 0.0-1.0

Return ONLY a valid JSON array, no markdown, no explanation."""


def run_research_agent(state: RecipeState) -> dict:
    """Research agent: RAG retrieval from historical cookbooks."""
    logger.info(f"[{state['session_id']}] Research Agent starting...")

    step = AgentStep(
        step_name="Research Agent",
        step_number=1,
        status="running",
        output_summary="Searching historical cookbook archives...",
        timestamp=datetime.now(timezone.utc),
    )

    try:
        description = state["user_description"]

        # RAG retrieval
        results = similarity_search(description, k=5)

        if not results:
            return {
                "current_step": "research",
                "error_message": "No relevant cookbook passages found.",
                "chain_log": [step.model_copy(update={
                    "status": "failed",
                    "output_summary": "No cookbook passages matched the description.",
                })],
            }

        # Format docs for LLM
        context_parts = []
        for doc, score in results:
            meta = doc.metadata
            context_parts.append(
                f"COOKBOOK: {meta.get('cookbook_name', 'Unknown')}\n"
                f"ERA: {meta.get('era', 'Unknown')}\n"
                f"REFERENCE: {meta.get('page_reference', 'Unknown')}\n"
                f"SCORE: {score:.2f}\n"
                f"TEXT: {doc.page_content[:400]}\n"
            )

        context = "\n---\n".join(context_parts)

        llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.2,
        )

        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=(
                f"User description: {description}\n\n"
                f"Retrieved cookbook passages:\n{context}\n\n"
                "Return the top 3 most relevant sources as a JSON array."
            )),
        ]

        response = llm.invoke(messages)
        raw = response.content.strip()

        # Clean potential markdown fences
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        sources_data = json.loads(raw)
        sources = [HistoricalSource(**s) for s in sources_data]

        completed_step = AgentStep(
            step_name="Research Agent",
            step_number=1,
            status="completed",
            output_summary=f"Found {len(sources)} relevant historical sources from {', '.join(set(s.era for s in sources))}",
            timestamp=datetime.now(timezone.utc),
        )

        logger.info(f"[{state['session_id']}] Research Agent: found {len(sources)} sources")
        return {
            "sources": sources,
            "current_step": "reasoning",
            "chain_log": [completed_step],
        }

    except Exception as e:
        logger.exception(f"Research agent error: {e}")
        return {
            "current_step": "error",
            "error_message": str(e),
            "chain_log": [step.model_copy(update={
                "status": "failed",
                "output_summary": f"Research failed: {str(e)[:100]}",
            })],
        }

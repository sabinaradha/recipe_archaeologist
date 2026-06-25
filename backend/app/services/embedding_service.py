from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.config import settings


def get_embedding_function() -> GoogleGenerativeAIEmbeddings:
    return GoogleGenerativeAIEmbeddings(
        model=settings.GEMINI_EMBEDDING_MODEL,
        google_api_key=settings.GEMINI_API_KEY,
        task_type="retrieval_document",
    )

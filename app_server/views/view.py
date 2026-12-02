"""
FastAPI Router for the Cloud News App Server.
Provides the health check and fetch_news endpoints.
"""

from fastapi import APIRouter

from controllers.news_controller import fetch_and_process_news

router = APIRouter()


@router.get("/health")
async def health():
    """Health check endpoint. Returns a simple JSON with status OK."""
    return {"status": "ok"}


# Declared as a regular (non-async) function on purpose: the work inside is blocking
# (model inference, DB, Kafka), so FastAPI runs it in a worker thread instead of the event loop.
@router.get("/fetch_news")
def fetch_news(keyword: str = "science"):
    """
    Fetches and processes news articles by keyword.
    Returns a JSON with the number of fetched articles and their details.
    """
    print(f"[DEBUG] /fetch_news called with keyword={keyword}")
    articles = fetch_and_process_news(keyword)
    print(f"[DEBUG] /fetch_news finished with {len(articles)} articles")
    return {"fetched": len(articles), "articles": articles}

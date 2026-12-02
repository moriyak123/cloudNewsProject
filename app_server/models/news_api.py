"""
News API Model
Fetches articles from the EventRegistry API.
"""

import requests

from config import settings

API_URL = "https://eventregistry.org/api/v1/article/getArticles"


def fetch_articles(keyword="technology", lang="eng", max_items=None):
    """
    Fetches articles from EventRegistry by keyword and language.
    Returns a list of raw articles (up to max_items), or [] on error.
    """
    params = {
        "apiKey": settings.EVENTREGISTRY_API_KEY,
        "keyword": keyword,
        "lang": lang,
        "sortBy": "date",
        "maxItems": max_items or settings.MAX_FETCH,
    }
    try:
        r = requests.get(API_URL, params=params, timeout=10)
        r.raise_for_status()
        return r.json().get("articles", {}).get("results", [])
    except Exception as e:
        print("EventRegistry fetch error:", e)
        return []

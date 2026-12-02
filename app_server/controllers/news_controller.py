"""
News Controller
Coordinates the pipeline: fetch articles -> truncate -> classify -> save to DB -> publish to Kafka.
"""

import re
from datetime import datetime, timezone

from config import settings
from models.classifier import classify
from models.db_model import save_article
from models.kafka_producer import publish
from models.news_api import fetch_articles


# ------------------ Text Truncation ------------------
def truncate_text(text, max_chars):
    """
    Truncates text without ending in the middle of a sentence.
    """
    if len(text) <= max_chars:
        return text

    truncated = text[:max_chars]
    match = re.search(r'([.!?])(?=[^.!?]*$)', truncated)
    if match:
        return truncated[:match.end()].strip()

    if " " in truncated:
        truncated = " ".join(truncated.split(" ")[:-1])
    return truncated.strip()


# ------------------ Process Single Article ------------------
def process_article(raw):
    """
    Processes a single raw article:
    - Truncates text
    - Classifies using zero-shot
    - Saves to DB
    - Publishes to Kafka
    Returns a dictionary with the result.
    """
    title = raw.get("title", "")
    content = raw.get("body") or raw.get("summary") or title
    content = truncate_text(content, settings.MAX_ARTICLE_LENGTH)

    print(f"[DEBUG] Classifying article: {title}")
    cls = classify(content)
    chosen_topic = "general"
    if cls and "labels" in cls and cls["labels"]:
        chosen_topic = cls["labels"][0].lower()

    article = {
        "title": title,
        "content": content,
        "topic": chosen_topic,
        "classification": cls,
    }

    print(f"[DEBUG] Saving article to DB: {title}")
    generated_globalid = save_article(article)
    if not generated_globalid:
        print("[DEBUG] Failed to save article to DB")
        return {"topic": chosen_topic, "saved": False}

    kafka_payload = {
        "article_id": str(generated_globalid),
        "title": title,
        "topic": chosen_topic,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    print(f"[DEBUG] Sending article to Kafka: {title}")
    publish(chosen_topic, kafka_payload)
    print(f"[DEBUG] Article processed successfully: {title}")

    return {"topic": chosen_topic, "saved": True, "article_id": str(generated_globalid)}


# ------------------ Fetch and Process News ------------------
def fetch_and_process_news(keyword="science"):
    """
    Fetches articles from EventRegistry by keyword and processes each one.
    Returns a list of processed article results.
    """
    print(f"[DEBUG] Starting fetch_and_process_news with keyword: {keyword}")
    raw_articles = fetch_articles(keyword)[:settings.MAX_FETCH]
    print(f"[DEBUG] Fetched {len(raw_articles)} raw articles")

    results = []
    for i, raw in enumerate(raw_articles, start=1):
        print(f"[DEBUG] Processing article {i}: {raw.get('title', 'No Title')}")
        processed = process_article(raw)
        print(f"[DEBUG] Processed article {i}: {processed}")
        results.append(processed)

    print(f"[DEBUG] Finished processing all articles. Total: {len(results)}")
    return results

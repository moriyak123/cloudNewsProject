"""
News Controller (Display Client)
Holds the in-memory list of articles and coordinates the services:
- loads the latest articles from the DB at startup
- listens to Kafka for new articles, enriches them (entities + images) and keeps them
- answers the view's questions (articles by topic, latest per topic, trending titles)
"""

import threading

from config import settings
from models.article_model import Article, Entity


# -------- Helper function to extract top keywords --------
def extract_keywords(text, top_n=3):
    stopwords = {"the", "and", "is", "in", "at", "of", "a", "for", "on", "to"}
    words = [w.strip(".,!?()").lower() for w in text.split()]
    words = [w for w in words if w and w not in stopwords]
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return [w for w, _ in sorted_words[:top_n]]


class NewsController:
    def __init__(self, db_service, image_service, ner_service, kafka_service):
        self.db_service = db_service
        self.image_service = image_service
        self.ner_service = ner_service
        self.kafka_service = kafka_service

        self._articles: list[Article] = []   # newest first
        self._processed_ids = set()
        self._lock = threading.Lock()

    # ------------------ Queries used by the view ------------------
    def get_articles(self) -> list[Article]:
        """Returns a snapshot of all articles in memory (newest first)."""
        with self._lock:
            return list(self._articles)

    def get_articles_by_topic(self, topic: str) -> list[Article]:
        topic_lower = topic.lower()
        return [a for a in self.get_articles() if topic_lower in a.topic.lower()]

    def get_latest_per_topic(self):
        """
        Returns a list of (topic, article) with the newest article of each topic.
        The list is kept newest-first, so the first match is the newest.
        """
        result = []
        for topic in settings.TOPICS:
            filtered = self.get_articles_by_topic(topic)
            if filtered:
                result.append((topic, filtered[0]))
        return result

    def get_trending_titles(self) -> list[str]:
        return [article.title for _, article in self.get_latest_per_topic()]

    # ------------------ Initial load ------------------
    def load_initial_articles(self):
        print("[INIT] Loading initial articles from DB...")
        for topic in settings.kafka_topics:
            topic_articles = self.db_service.get_latest_articles_by_topic(
                topic, limit=settings.MAX_ARTICLES_PER_TOPIC
            )
            for a in topic_articles:
                with self._lock:
                    # ignore duplicates by title
                    if any(existing.title == a.title for existing in self._articles):
                        continue
                    self._articles.append(a)

                # add an image based on the article keywords
                try:
                    keywords = extract_keywords(a.body)
                    a.entities.append(
                        Entity(
                            name=a.title.split()[0],  # first word of the title
                            type="topic",
                            image_url=self.image_service.get_image(a.title, keywords),
                        )
                    )
                except Exception as e:
                    print(f"[INIT] Error adding image for {a.title[:50]}: {e}")

            print(f"[INIT] Loaded {len(topic_articles)} articles for topic '{topic}'")
        print(f"[INIT] Total loaded articles: {len(self._articles)}")

    # ------------------ Kafka listener ------------------
    def start_kafka_listener(self):
        """Starts the Kafka listener in a background thread."""
        threading.Thread(target=self._kafka_loop, daemon=True).start()

    def _kafka_loop(self):
        print("[Kafka] Listener started.")
        for data in self.kafka_service.listen():
            try:
                self._handle_message(data)
            except Exception as e:
                # one bad message must not stop the listener
                print("[Kafka] Error handling message:", e)

    def _handle_message(self, data):
        article_id = data.get("article_id")
        print(f"[Kafka] Received article_id: {article_id}")

        if not article_id:
            return

        if article_id in self._processed_ids:
            print(f"[Kafka] Skipped (already processed): {article_id}")
            return

        # Pull the article from the DB
        article = self.db_service.get_article(article_id)
        if not article:
            print(f"[DB] Article not found for ID: {article_id}")
            return

        # Check for duplicate titles
        with self._lock:
            if any(a.title == article.title for a in self._articles):
                print(f"[Kafka] Skipped (duplicate title): {article.title}")
                self._processed_ids.add(article_id)
                return

        # Enrich: entities + keywords + images
        entity_data = self.ner_service.extract_entities(article.body)
        keywords = extract_keywords(article.body)
        article.entities = [
            Entity(
                name=e["name"],
                type=e["type"],
                image_url=self.image_service.get_image(e["name"], keywords),
            )
            for e in entity_data
        ]

        # Add the article to the top of the list
        with self._lock:
            self._articles.insert(0, article)
            del self._articles[settings.MAX_TOTAL_ARTICLES:]
            self._processed_ids.add(article_id)
        print(f"[Kafka] Added article: {article.title}")

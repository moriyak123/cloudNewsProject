"""
DB Model (Display Client)
Reads articles from the SQL Server database.
A fresh connection is opened per query, so it is safe to use from several threads.
"""

from contextlib import closing

import pyodbc

from config import settings
from models.article_model import Article


class DBService:
    def __init__(self, title_generator=None):
        """
        :param title_generator: optional function(text) -> title or None.
                                If missing or if it fails, the first 100 characters are used.
        """
        self.title_generator = title_generator

    # ------------------ Internal helpers ------------------
    def _fetch_rows(self, query, params, limit):
        """Runs a query and returns up to `limit` rows (None on error)."""
        try:
            with closing(pyodbc.connect(settings.db_connection_string)) as conn:
                cursor = conn.cursor()
                cursor.execute(query, *params)
                return cursor.fetchmany(limit)
        except Exception as e:
            print("[DB] Query error:", e)
            return None

    def _title_for(self, content):
        generated = self.title_generator(content) if self.title_generator else None
        return generated or content[:100]

    # ------------------ Get Single Article ------------------
    def get_article(self, globalid: str) -> Article:
        rows = self._fetch_rows(
            "SELECT topic, content, remarks FROM news WHERE globalid = ?",
            (globalid,),
            limit=1,
        )
        if not rows:
            return None

        row = rows[0]
        return Article(
            globalid=globalid,
            title=self._title_for(row.content),
            body=row.content,
            labels=[],
            remarks=row.remarks,
            entities=[],
            topic=row.topic.lower(),
        )

    # ------------------ Get Latest Articles by Topic ------------------
    def get_latest_articles_by_topic(self, topic: str, limit: int = 5):
        rows = self._fetch_rows(
            "SELECT globalid, topic, content, remarks FROM news WHERE topic=? ORDER BY news_datetime DESC",
            (topic,),
            limit=limit,
        )
        if not rows:
            return []

        return [
            Article(
                globalid=row.globalid,
                title=self._title_for(row.content),
                body=row.content,
                labels=[],
                remarks=row.remarks,
                entities=[],
                topic=row.topic.lower(),
            )
            for row in rows
        ]

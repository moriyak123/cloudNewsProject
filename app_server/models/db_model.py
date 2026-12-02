"""
DB Model
Saves articles to the SQL Server database.
A fresh connection is opened per operation, so it is safe to use from several threads
(the API request handlers and the background fetcher).
"""

import json
from contextlib import closing
from datetime import datetime, timezone

import pyodbc

from config import settings


def _connect():
    return pyodbc.connect(settings.db_connection_string)


def save_article(article):
    """
    Saves an article dictionary to the `news` table.
    Returns the generated globalid on success, otherwise None.
    """
    try:
        news_datetime = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        remarks_json = json.dumps(article.get("classification", {}))

        with closing(_connect()) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO news (topic, content, news_datetime, remarks)
                OUTPUT inserted.globalid
                VALUES (?, ?, ?, ?)
                """,
                article["topic"], article["content"], news_datetime, remarks_json
            )
            globalid = cursor.fetchone()[0]
            conn.commit()
            return globalid

    except Exception as e:
        # If anything failed before commit, closing the connection discards the transaction.
        print("[DB save exception]", e)
        return None

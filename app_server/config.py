"""
Application configuration for the App Server.
All secrets are read from environment variables (see .env.example in the project root).
"""

import os
from dotenv import load_dotenv

# Looks for a .env file in this folder or any parent folder (e.g. the project root).
load_dotenv()


class Settings:
    # ---- Database (SQL Server) ----
    DB_SERVER = os.getenv("DB_SERVER")
    DB_NAME = os.getenv("DB_NAME")
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")

    # ---- External APIs ----
    EVENTREGISTRY_API_KEY = os.getenv("EVENTREGISTRY_API_KEY")

    # ---- Kafka ----
    KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")

    # ---- News processing ----
    CANDIDATE_LABELS = ["Sport", "Culture", "Science", "Finance", "Politics"]
    CLASSIFIER_MODEL = "facebook/bart-large-mnli"
    MAX_ARTICLE_LENGTH = 3000          # max characters kept per article
    MAX_FETCH = 5                      # articles fetched / processed per run
    FETCH_INTERVAL_SECONDS = 300       # background fetch every 5 minutes

    @property
    def db_connection_string(self):
        return (
            "DRIVER={ODBC Driver 18 for SQL Server};"
            f"SERVER={self.DB_SERVER};"
            f"DATABASE={self.DB_NAME};"
            f"UID={self.DB_USER};"
            f"PWD={self.DB_PASSWORD};"
            "TrustServerCertificate=Yes;"
        )


settings = Settings()

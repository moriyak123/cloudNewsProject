"""
Application configuration for the Display Client.
All secrets are read from environment variables (see .env.example in the project root).
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Looks for a .env file in this folder or any parent folder (e.g. the project root).
load_dotenv()


class Settings:
    BASE_DIR = Path(__file__).resolve().parent

    # ---- Database (SQL Server) ----
    DB_SERVER = os.getenv("DB_SERVER")
    DB_NAME = os.getenv("DB_NAME")
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")

    # ---- External APIs ----
    HF_API_TOKEN = os.getenv("HF_API_TOKEN")
    PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")
    WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
    CLOUDINARY_CLOUD_NAME = os.getenv("CLOUDINARY_CLOUD_NAME")
    CLOUDINARY_API_KEY = os.getenv("CLOUDINARY_API_KEY")
    CLOUDINARY_API_SECRET = os.getenv("CLOUDINARY_API_SECRET")

    HF_TITLE_URL = "https://api-inference.huggingface.co/models/sshleifer/distilbart-cnn-12-6"
    HF_NER_URL = (
        "https://router.huggingface.co/hf-inference/models/"
        "dbmdz/bert-large-cased-finetuned-conll03-english"
    )

    # ---- Kafka ----
    KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
    KAFKA_GROUP_ID = os.getenv("KAFKA_GROUP_ID", "display_client_new")

    # ---- Display ----
    TOPICS = ["Sport", "Culture", "Science", "Finance", "Politics"]
    MAX_ARTICLES_PER_TOPIC = 5   # articles loaded per topic at startup
    MAX_TOTAL_ARTICLES = 50      # limit on articles kept in memory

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

    @property
    def kafka_topics(self):
        return [t.lower() for t in self.TOPICS]


settings = Settings()

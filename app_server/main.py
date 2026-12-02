"""
Main Entry Point for the Cloud News App Server.
Starts the FastAPI server and a background news fetcher.

Run from inside the app_server folder:
    python main.py
"""

import threading
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from config import settings
from controllers.news_controller import fetch_and_process_news
from models import classifier, kafka_producer
from views.view import router


# ------------------ Background Fetcher ------------------
def background_fetcher(stop_event):
    """
    Runs in a separate thread and fetches news periodically
    (every settings.FETCH_INTERVAL_SECONDS) until stop_event is set.
    """
    while not stop_event.is_set():
        try:
            print("[SCHEDULER] Fetching news batch...")
            fetch_and_process_news("science")
        except Exception as e:
            print("[SCHEDULER] Error:", e)
        stop_event.wait(settings.FETCH_INTERVAL_SECONDS)


# ------------------ App Lifecycle ------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[APP_SERVER] Loading classification model...")
    classifier.load()

    stop_event = threading.Event()
    threading.Thread(target=background_fetcher, args=(stop_event,), daemon=True).start()

    yield  # the server is running

    stop_event.set()
    kafka_producer.close()
    print("[APP_SERVER] Shut down.")


app = FastAPI(title="Cloud News App Server", lifespan=lifespan)
app.include_router(router, prefix="/api")


# ------------------ Main Entry ------------------
if __name__ == "__main__":
    print("[APP_SERVER] Starting FastAPI server at http://127.0.0.1:8000")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

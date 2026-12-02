"""
Main Entry Point for the Display Client.
Wires the services to the controller and launches the Gradio UI.

Run from inside the display_client folder:
    python main.py
"""

from config import settings
from controllers.news_controller import NewsController
from models.db_model import DBService
from models.image_service import ImageService
from models.kafka_consumer import KafkaService
from models.ner_service import NERService
from models.title_generator import generate_title
from views.gradio_view import launch_ui


def main():
    # -------- Initialize services --------
    db_service = DBService(title_generator=generate_title)
    image_service = ImageService()
    ner_service = NERService(hf_token=settings.HF_API_TOKEN)
    kafka_service = KafkaService(
        topics=settings.kafka_topics,
        bootstrap_servers=settings.KAFKA_BOOTSTRAP,
        group_id=settings.KAFKA_GROUP_ID,
    )

    # -------- Controller --------
    controller = NewsController(db_service, image_service, ner_service, kafka_service)
    controller.load_initial_articles()
    controller.start_kafka_listener()

    # -------- UI (blocks until the app is stopped) --------
    print("[APP] Launching Gradio UI...")
    try:
        launch_ui(controller)
    except KeyboardInterrupt:
        print("[APP] Shutting down...")


if __name__ == "__main__":
    main()

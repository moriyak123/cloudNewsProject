"""
Gradio View (Display Client)
Builds the UI and renders HTML. All data comes from the NewsController
(and the weather model); this file contains no business logic.
"""

import datetime
import html
import random
from pathlib import Path

import gradio as gr

from config import settings
from models.weather_service import get_weather

VIEWS_DIR = Path(__file__).resolve().parent
LOGO_PATH = settings.BASE_DIR / "image" / "logo.png"
CSS_PATH = VIEWS_DIR / "style.css"

TAG_COLOR = "#d32f2f"
NO_WEATHER_HTML = "<div class='weather-box'>🌤️ Weather unavailable</div>"


# ------------------ HTML helpers ------------------
def get_greeting(now=None):
    hour = (now or datetime.datetime.now()).hour
    if 5 <= hour < 12:
        return "Good morning! 🌞"
    if 12 <= hour < 15:
        return "Good noon! 🌤️"
    if 15 <= hour < 18:
        return "Good afternoon! 🌇"
    if 18 <= hour < 21:
        return "Good evening! 🌆"
    return "Good night! 🌙"


def render_weather(city="Tel Aviv"):
    data = get_weather(city)
    if not data:
        return NO_WEATHER_HTML
    return f"""
    <div class='weather-box'>
        <img src='{html.escape(data["icon_url"])}' alt='icon' class='weather-icon'>
        <span class='weather-text'>{data["temp"]}°C • {html.escape(data["description"])} • {html.escape(data["city"])}</span>
    </div>
    """


def render_card(article, preview_len, tag=None):
    img = ""
    if article.entities and article.entities[0].image_url:
        img = f"<img src='{html.escape(article.entities[0].image_url)}' alt='image' class='news-img'>"

    tag_html = f"<div class='tag' style='background:{TAG_COLOR}'>{html.escape(tag)}</div>" if tag else ""
    views = random.randint(500, 7000)

    return f"""
    <div class='news-card'>
        {tag_html}
        {img}
        <div class='news-content'>
            <h3>{html.escape(article.title)}</h3>
            <p>{html.escape(article.body[:preview_len])}...</p>
            <details class='read-more'>
              <summary>Read more</summary>
              <p>{html.escape(article.body)}</p>
            </details>
            <div class='stats'><span>👁️ {views} views</span></div>
        </div>
    </div>
    """


def render_trending(titles):
    if not titles:
        return "<div class='trending-bar'><div class='trending-text'>No news available right now.</div></div>"
    joined = " • ".join(html.escape(t) for t in titles)
    return f"""
    <div class='trending-bar'>
        <div class='trending-text'>🔴 Live | {joined}</div>
    </div>
    """


# ------------------ UI ------------------
def launch_ui(controller):
    """Builds and launches the Gradio UI. `controller` is a NewsController."""

    def trending_html():
        return render_trending(controller.get_trending_titles())

    # === Homepage: one latest article per topic ===
    def show_homepage():
        grid_html = "<div class='news-grid'>"
        for topic, article in controller.get_latest_per_topic():
            grid_html += render_card(article, preview_len=160, tag=topic)
        grid_html += "</div>"

        greeting_html = f"<div class='greeting'>{get_greeting()}</div>"
        return grid_html, greeting_html, controller.get_articles(), trending_html()

    # === Topic page ===
    def show_topic(topic):
        filtered = controller.get_articles_by_topic(topic)
        if not filtered:
            return "<div class='no-results'>No articles found for this topic.</div>", "", [], trending_html()

        grid_html = "<div class='news-grid'>"
        for article in filtered:
            grid_html += render_card(article, preview_len=180)
        grid_html += "</div>"
        return grid_html, "", filtered, trending_html()

    date_str = datetime.datetime.now().strftime("%A, %B %d, %Y")

    with gr.Blocks(css=CSS_PATH.read_text(encoding="utf-8")) as demo:

        with gr.Row(elem_classes="info-bar"):
            weather_html = gr.HTML(render_weather("Tel Aviv"))
            gr.HTML(f" {date_str}")

        with gr.Row(elem_classes="top-row"):
            with gr.Column(scale=4):
                with gr.Row(elem_classes="buttons-row"):
                    city_dropdown = gr.Dropdown(
                        ["Tel Aviv", "Jerusalem", "Haifa", "Eilat", "Beer Sheva"],
                        value="Tel Aviv", label="", elem_classes="city-dropdown-inline"
                    )
                    home_btn = gr.Button(" Home", elem_classes="topic-button")
                    topic_buttons = [gr.Button(topic, elem_classes="topic-button") for topic in settings.TOPICS]
            with gr.Column(scale=1, min_width=120):
                gr.Image(str(LOGO_PATH), interactive=False, height=80, width=80)

        trending = gr.HTML(trending_html())
        greeting_html = gr.HTML("")
        articles_html = gr.HTML(
            "<div style='text-align:center;margin-top:20px;color:#d32f2f;'>"
            "Select a topic or view the homepage</div>"
        )
        articles_state = gr.State([])

        outputs = [articles_html, greeting_html, articles_state, trending]

        home_btn.click(fn=show_homepage, outputs=outputs)
        for btn, topic in zip(topic_buttons, settings.TOPICS):
            btn.click(fn=lambda t=topic: show_topic(t), outputs=outputs)
        city_dropdown.change(fn=render_weather, inputs=city_dropdown, outputs=weather_html)
        demo.load(fn=show_homepage, outputs=outputs)

        gr.HTML("<div class='footer'>© 2025 Moria News — All rights reserved.</div>")

    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        allowed_paths=[str(settings.BASE_DIR)],  # lets Gradio serve the logo from any working directory
    )

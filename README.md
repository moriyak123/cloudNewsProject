# Cloud News Project

A small news platform built with Python and an MVC structure. It fetches news articles, classifies them by topic with a zero-shot model, stores them in SQL Server, and streams them through Kafka to a web UI.

## How it works

```
EventRegistry API
        |
        v
  app_server  ──(classify: Sport / Culture / Science / Finance / Politics)──>  SQL Server
        |                                                                         ^
        | publishes article_id to a Kafka topic (one topic per category)          |
        v                                                                         |
      Kafka  ──────────────────────>  display_client  ── reads the article ───────┘
                                          |  + generates a title (Hugging Face)
                                          |  + extracts entities (NER)
                                          |  + finds images (Cloudinary / Pexels)
                                          v
                                   Gradio web UI (http://127.0.0.1:7860)
```

- **app_server** (FastAPI) - every 5 minutes fetches articles, classifies, saves to the DB and publishes to Kafka. Endpoints: `GET /api/health`, `GET /api/fetch_news?keyword=science`.
- **display_client** (Gradio) - listens to Kafka and displays the latest news by topic, with weather, trending bar and images.

## Project structure

```
cloudNewsProject/
├── app_server/
│   ├── main.py                 # FastAPI app + background fetcher
│   ├── config.py               # settings from environment variables
│   ├── controllers/
│   │   └── news_controller.py  # fetch -> classify -> save -> publish
│   ├── models/
│   │   ├── news_api.py         # EventRegistry client
│   │   ├── classifier.py       # zero-shot classification (BART MNLI)
│   │   ├── db_model.py         # saving articles to SQL Server
│   │   └── kafka_producer.py   # publishing to Kafka
│   └── views/
│       └── view.py             # API routes
├── display_client/
│   ├── main.py                 # wiring + launch
│   ├── config.py
│   ├── controllers/
│   │   └── news_controller.py  # articles state, Kafka listener, queries for the view
│   ├── models/
│   │   ├── article_model.py    # Article / Entity dataclasses
│   │   ├── db_model.py         # reading articles from SQL Server
│   │   ├── kafka_consumer.py
│   │   ├── title_generator.py  # headline generation (Hugging Face API)
│   │   ├── ner_service.py      # entity extraction (Hugging Face API)
│   │   ├── image_service.py    # Cloudinary + Pexels
│   │   └── weather_service.py  # WeatherAPI
│   ├── views/
│   │   ├── gradio_view.py      # UI
│   │   └── style.css
│   ├── image/logo.png
│   └── scripts/download_model.py   # optional: pre-download a local headline model
├── kafka-docker/
│   └── docker-compose.yml      # Zookeeper + Kafka
├── requirements.txt
├── .env.example
└── .gitignore
```

## Setup

**Requirements:** Python 3.10+, Docker, and the [ODBC Driver 18 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server).

```bash
# 1. Create a virtual environment and install the dependencies
python -m venv venv
venv\Scripts\activate          # Windows  (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt

# 2. Create your .env file from the template and fill in your keys
copy .env.example .env         # Linux/macOS: cp .env.example .env

# 3. Start Kafka
cd kafka-docker
docker compose up -d
cd ..
```

## Run

Open two terminals (with the virtual environment activated):

```bash
# Terminal 1 - the server
cd app_server
python main.py

# Terminal 2 - the UI
cd display_client
python main.py
```

Then open http://127.0.0.1:7860.

## Environment variables

See [`.env.example`](.env.example) for the full list: database credentials, EventRegistry, Hugging Face, Cloudinary, Pexels and WeatherAPI keys. Never commit your real `.env` file.

## Possible improvements

- Store the generated title in the database instead of generating it on every read.
- Add a real `date` field to `Article` and sort by it.
- Add tests and a `Dockerfile` for each service.

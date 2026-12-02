"""
Title Generator Model
Generates a short headline for an article using the Hugging Face Inference API.
"""

import requests

from config import settings


def generate_title(article_text, max_length=15):
    """
    Returns a generated headline, or None if the request fails.
    """
    headers = {"Authorization": f"Bearer {settings.HF_API_TOKEN}"}
    try:
        payload = {
            "inputs": f"Write a short and catchy news headline for the following article:\n\n{article_text}",
            "parameters": {
                "max_length": max_length,
                "min_length": 4,
                "do_sample": False,
            },
        }
        r = requests.post(settings.HF_TITLE_URL, headers=headers, json=payload, timeout=20)
        if r.status_code == 200:
            data = r.json()
            if isinstance(data, list) and len(data) > 0 and "summary_text" in data[0]:
                return data[0]["summary_text"].strip()
            print("[HF title response issue]", data)
        else:
            print("[HF title error]", r.status_code, r.text)
    except Exception as e:
        print("[HF title exception]", e)
    return None

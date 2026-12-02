from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
import urllib.parse

app = FastAPI()

@app.get("/view_article", response_class=HTMLResponse)
async def view_article(request: Request, title: str, body: str, img: str = None):
    title = urllib.parse.unquote(title)
    body = urllib.parse.unquote(body)
    img = urllib.parse.unquote(img) if img else None

    html = f"""
    <html>
    <head>
        <meta charset="utf-8">
        <title>{title}</title>
        <style>
            body {{
                font-family: 'Segoe UI', sans-serif;
                background: #fafafa;
                margin: 0;
                padding: 0;
            }}
            .article-container {{
                max-width: 900px;
                margin: 40px auto;
                background: white;
                padding: 25px;
                border-radius: 12px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.2);
            }}
            h1 {{
                color: #c62828;
                margin-bottom: 15px;
            }}
            img {{
                width: 100%;
                max-height: 450px;
                object-fit: cover;
                border-radius: 10px;
                margin-bottom: 25px;
            }}
            p {{
                line-height: 1.6em;
                font-size: 17px;
                color: #222;
                white-space: pre-line;
            }}
            .back-link {{
                display: inline-block;
                margin-top: 25px;
                background: #c62828;
                color: white;
                padding: 10px 20px;
                border-radius: 8px;
                text-decoration: none;
                font-weight: bold;
            }}
            .back-link:hover {{
                background: #b71c1c;
            }}
        </style>
    </head>
    <body>
        <div class="article-container">
            <h1>{title}</h1>
            {f"<img src='{img}' alt='Article image'>" if img else ""}
            <p>{body}</p>
            <a href="javascript:window.close();" class="back-link">Close</a>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html)

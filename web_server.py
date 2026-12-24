from flask import Flask
import os
import main
import public_news

app = Flask(__name__)


@app.route("/")
def home():
    return "Vector OTC demo signal service"


@app.route("/health")
def health():
    return {"status": "healthy", **main.status, "macro_news": public_news.health()}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

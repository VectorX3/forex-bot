from flask import Flask
import os
import main

app = Flask(__name__)


@app.route("/")
def home():
    return "Vector OTC demo signal service"


@app.route("/health")
def health():
    return {"status": "healthy", **main.status}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

import time
from threading import Thread
from public_news import monitor
from main import run_analysis


def start_scheduler():
    Thread(target=monitor, daemon=True, name="macro-news").start()
    while True:
        run_analysis()
        time.sleep(3)


if __name__ == "__main__":
    start_scheduler()

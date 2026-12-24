import time
from main import run_analysis


def start_scheduler():
    while True:
        run_analysis()
        time.sleep(3)


if __name__ == "__main__":
    start_scheduler()

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime, timezone
from main import run_analysis
from config import INTERVAL_MINUTES

def start_scheduler():
    scheduler = BlockingScheduler()

    scheduler.add_job(
        func        = run_analysis,
        trigger     = IntervalTrigger(minutes=INTERVAL_MINUTES),
        id          = "forex_analysis",
        name        = "Forex Multi-Timeframe Analysis",
        replace_existing = True,
    )

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"\n🚀 Forex Signal Bot Started — {now}")
    print(f"⏰ Running analysis every {INTERVAL_MINUTES} minutes")
    print(f"⛔ Press Ctrl+C to stop\n")

    # Run once immediately on startup so you don't wait 15 mins
    print("▶️  Running first analysis now...\n")
    run_analysis()

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("\n🛑 Bot stopped by user.")
        scheduler.shutdown()

if __name__ == "__main__":
    start_scheduler()
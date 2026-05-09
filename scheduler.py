from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime, timezone
import sys
from main import run_analysis
from config import INTERVAL_MINUTES

def start_scheduler():
    print("=" * 60, flush=True)
    print("SCHEDULER STARTING...", flush=True)
    print("=" * 60, flush=True)
    sys.stdout.flush()
    
    scheduler = BlockingScheduler()

    scheduler.add_job(
        func        = run_analysis,
        trigger     = IntervalTrigger(minutes=INTERVAL_MINUTES),
        id          = "forex_analysis",
        name        = "Forex Multi-Timeframe Analysis",
        replace_existing = True,
    )

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"\n🚀 Forex Signal Bot Started — {now}", flush=True)
    print(f"⏰ Running analysis every {INTERVAL_MINUTES} minutes", flush=True)
    print(f"⛔ Press Ctrl+C to stop\n", flush=True)
    sys.stdout.flush()

    # Run once immediately on startup
    print("▶️  Running first analysis now...\n", flush=True)
    sys.stdout.flush()
    
    try:
        run_analysis()
    except Exception as e:
        print(f"ERROR in first analysis run: {e}", flush=True)
        import traceback
        traceback.print_exc()

    try:
        print("\n⏳ Scheduler loop starting...\n", flush=True)
        sys.stdout.flush()
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("\n🛑 Bot stopped by user.", flush=True)
        scheduler.shutdown()
    except Exception as e:
        print(f"\n❌ Scheduler error: {e}", flush=True)
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    start_scheduler()
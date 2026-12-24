import time
from analysis import signal
from public_news import permits


def scan(batch, db, chat, send, clock=time.time):
    if not isinstance(batch, list):
        raise ValueError("Expected an array of instruments")
    for item in batch:
        now = int(clock())
        try:
            alert = signal(item, now)
        except (AttributeError, KeyError, TypeError, ValueError, OverflowError):
            continue
        if alert and permits(alert[0], now):
            asset, message = alert
            # Reserve before delivery so ambiguous timeouts cannot duplicate an entry alert.
            with db:
                claim = db.execute("INSERT OR IGNORE INTO alerts VALUES (?, ?, ?)",
                                   (chat, asset, now // 300))
            if claim.rowcount:
                send(message)

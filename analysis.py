import math
from datetime import datetime, timezone
from urllib.parse import urlsplit

FRAMES = (60, 30, 15, 5)


def recent(stamp, now, age):
    return type(stamp) is int and 0 <= now - stamp <= age


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def ema(values, period):
    avg = sum(values[:period]) / period
    for value in values[period:]:
        avg += 2 / (period + 1) * (value - avg)
    return avg


def direction(bars, minutes, now):
    # Closes in the feed are consecutive from first_close_at, inclusive.
    prices = bars["closes"]
    step = minutes * 60
    if not isinstance(prices, list) or len(prices) < 200:
        return None
    last = bars["first_close_at"] + (len(prices) - 1) * step
    if type(bars["first_close_at"]) is not int or last != now // step * step:
        return None
    if not all(number(p) and p > 0 for p in prices):
        return None
    deltas = [b - a for a, b in zip(prices, prices[1:])]
    gain = sum(max(0, d) for d in deltas[:14]) / 14
    loss = sum(max(0, -d) for d in deltas[:14]) / 14
    for d in deltas[14:]:
        gain = (gain * 13 + max(0, d)) / 14
        loss = (loss * 13 + max(0, -d)) / 14
    rsi = 100 * gain / (gain + loss) if gain + loss else 50
    fast, slow = ema(prices, 20), ema(prices, 50)
    if fast > slow and rsi > 55:
        return "BUY"
    if fast < slow and rsi < 45:
        return "SELL"
    return None


def signal(item, now):
    asset = " ".join(item["asset"].upper().split())
    offer = item["offer"]
    pct = offer["percent"]
    if (item["market"] != "Pocket Option OTC" or not asset.endswith(" OTC")
            or offer["expiry_seconds"] != 60 or not recent(offer["at"], now, 10)
            or not number(pct) or not 80 < pct <= 100):
        return None
    review = item["news"]
    sources = review["sources"]
    if (review["asset"].strip().upper() != asset or not recent(review["checked_at"], now, 300)
            or review["verified"] is not True or review["calendar_checked"] is not True
            or review["conflicting"] is not False or review["high_impact_within_30m"] is not False
            or not isinstance(sources, list) or not sources
            or not all(urlsplit(s).scheme == "https" and urlsplit(s).hostname for s in sources)):
        return None
    sides = {direction(item["frames"][str(m)], m, now) for m in FRAMES}
    if len(sides) != 1 or None in sides:
        return None
    stamp = datetime.fromtimestamp(offer["at"], timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    return asset, (f"DEMO • {sides.pop()} {asset}\n60-second expiry • {pct}% payout at {stamp}\n"
                   "1h, 30m, 15m and 5m closed candles agree. News check clear.\n"
                   "Check the payout before manual entry. Skip at 80% or below, or if the setup has changed.")

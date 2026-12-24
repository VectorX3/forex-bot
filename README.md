# Vector OTC demo signals

The scanner also reads the public [Federal Reserve releases](https://www.federalreserve.gov/feeds/feeds.htm),
[ECB releases](https://www.ecb.europa.eu/home/html/rss.en.html) and
[ShowMyTrades economic calendar](https://showmytrades.com/docs/api/economic-calendar)
every three minutes. The calendar publisher caches results for 15 minutes.
Currency pairs containing a covered currency are blocked within 30 minutes of
a relevant high-impact calendar event or an applicable Fed/ECB release. A failed
or stale check pauses those pairs. See `macro_news` on `/health` for connectivity.
This supplement covers scheduled macro events and those two publishers. The input
feed must still provide the asset-specific review for conflicting or material
headlines, especially for stocks, crypto and commodities.

Render starts the web service and scanner with `python run_bot.py` (or `bash start.sh`).
Keep the existing `BOT_TOKEN` and `CHAT_ID`. Set `OTC_FEED` to a continuously refreshed
HTTPS snapshot endpoint or a mounted JSON file from a trusted provider. The previous
Yahoo Finance feed does not supply this data. The provider must supply actual Pocket
Option candles, offers, and reviewed news. With no feed the scanner waits and sends
no signals. Visit `/health` for the latest scanner state.

A 60-second OTC payout must exceed 80% and be at most 10 seconds old. On the latest
closed 60-, 30-, 15-, and 5-minute candles, BUY requires EMA20 above EMA50 and Wilder
RSI14 above 55 on every frame. SELL requires EMA20 below EMA50 and RSI14 below 45
on all four. A sourced news and calendar review no older than five minutes must clear
conflicts and the 30-minute high-impact event window either side of entry.
Orders are manual. Recheck the payout and timing in the demo terminal.

The scanner reserves one alert per asset per five-minute interval before sending.
Uncertain deliveries are skipped. For deduplication across redeploys, point
`ALERT_DB` to a SQLite file on a persistent disk. Use one service instance.

The JSON feed is an array with one object per asset. Each object has:

- `market` equal to `Pocket Option OTC`, and `asset` equal to the broker name
  including its OTC suffix.
- `offer` with `percent` (85 for 85%), `expiry_seconds` (60), and `at`.
- `frames` with keys `"60"`, `"30"`, `"15"`, and `"5"`. Each contains
  `first_close_at` and `closes`, an ascending-time array of at least 200
  consecutive completed candle close prices ending at the latest UTC-aligned
  boundary. Omit incomplete series and preserve gaps instead of interpolating.
- `news` with `asset`, `checked_at`, boolean fields `verified`,
  `calendar_checked`, `conflicting`, `high_impact_within_30m`, and `sources`
  (an array of HTTPS source URLs). The provider must assess the event window
  for the current entry and refresh it when conditions change.

Times are integer Unix timestamps in UTC seconds. For local files, have the
producer replace completed snapshots atomically. For the offline checks run
`python -m unittest -v`. They use synthetic data and a simulated Telegram sender.

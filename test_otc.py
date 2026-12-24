import sqlite3
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from analysis import FRAMES, signal
from signals import scan


NOW = 1800000000


def instrument():
    asset = "Gold OTC"
    return {"asset": asset, "market": "Pocket Option OTC",
            "offer": {"at": NOW, "expiry_seconds": 60, "percent": 80.01},
            "news": {"asset": asset, "checked_at": NOW, "verified": True,
                     "calendar_checked": True, "conflicting": False,
                     "high_impact_within_30m": False, "sources": ["https://example.org"]},
            "frames": {str(m): {"first_close_at": NOW // (m*60) * (m*60) - 199*m*60,
                                "closes": list(range(1, 201))} for m in FRAMES}}


class SignalTests(unittest.TestCase):
    def test_public_news_blocks_affected_currency_and_stale_checks(self):
        import public_news
        data = {"state": "ready", "checked_at": NOW, "events": [("EUR", NOW + 1800)],
                "releases": {"USD": [NOW - 1800]}}
        with patch.object(public_news, "snapshot", data):
            self.assertFalse(public_news.permits("EUR/JPY OTC", NOW))
            self.assertFalse(public_news.permits("GBP/USD OTC", NOW))
            self.assertTrue(public_news.permits("AUD/CAD OTC", NOW))
            self.assertFalse(public_news.permits("AUD/CAD OTC", NOW + 301))

    def test_render_entry_point_with_and_without_feed(self):
        import main
        with tempfile.TemporaryDirectory() as tmp:
            feed = Path(tmp) / "feed.json"
            feed.write_text(json.dumps([instrument()]), encoding="utf-8")
            with patch.multiple(main.config, OTC_FEED="", ALERT_DB=str(Path(tmp)/"alerts.db"),
                                BOT_TOKEN="fixture", CHAT_ID="fixture"), \
                    patch.object(main, "deliver", new_callable=AsyncMock) as send:
                self.assertEqual(main.run_analysis()["scanner"], "waiting_for_otc_feed")
                send.assert_not_awaited()
                main.config.OTC_FEED = str(feed)
                with patch("main.time.time", return_value=NOW):
                    main.run_analysis()
                    main.run_analysis()
                send.assert_awaited_once()
                self.assertIn("BUY GOLD OTC", send.await_args.args[0])

    def test_buy_sell_and_mixed_frames(self):
        item = instrument()
        self.assertIn("BUY", signal(item, NOW)[1])
        item["frames"]["5"]["closes"].reverse()
        self.assertIsNone(signal(item, NOW))
        for m in (15, 30, 60):
            item["frames"][str(m)]["closes"].reverse()
        self.assertIn("SELL", signal(item, NOW)[1])

    def test_blocked_inputs(self):
        for group, key, value in [
                ("offer", "percent", 80), ("offer", "at", NOW-11), ("offer", "at", NOW+1),
                ("offer", "expiry_seconds", 30), ("news", "asset", "Silver OTC"),
                ("news", "checked_at", NOW-301), ("news", "conflicting", True),
                ("news", "high_impact_within_30m", True), ("news", "sources", [])]:
            with self.subTest(group=group, key=key, value=value):
                item = instrument()
                item[group][key] = value
                self.assertIsNone(signal(item, NOW))
        item = instrument()
        item["frames"]["5"]["first_close_at"] += 300
        self.assertIsNone(signal(item, NOW))

    def test_watch_and_deduplicate(self):
        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE alerts (chat, asset, bar, PRIMARY KEY(chat,asset,bar))")
        messages = []
        for _ in range(2):
            scan([{}, instrument()], db, 123, messages.append, lambda: NOW)
        self.assertEqual(len(messages), 1)
        self.assertIn("80.01%", messages[0])

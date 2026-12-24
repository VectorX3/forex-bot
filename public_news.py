"""Free macro calendar and central-bank release vetoes for currency pairs."""
from datetime import datetime
from email.utils import parsedate_to_datetime
import json
import re
import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

CALENDAR = "https://showmytrades.com/api/public/calendar/v1?impact=high&days=1"
RELEASES = {"EUR": "https://www.ecb.europa.eu/rss/press.html",
            "USD": "https://www.federalreserve.gov/feeds/press_all.xml"}
CURRENCIES = set("USD EUR GBP JPY AUD NZD CAD CHF CNY".split())
WINDOW = 30 * 60
snapshot = {"state": "starting"}


def read(url):
    req = Request(url, headers={"User-Agent": "VectorDemoSignals/1.0 (public macro calendar reader)"})
    with urlopen(req, timeout=8) as response:
        if urlsplit(response.url).hostname != urlsplit(url).hostname:
            raise ValueError("Unexpected feed host")
        return response.read(2_000_000)


def releases(url, payload):
    records = []
    for item in ElementTree.fromstring(payload).findall("./channel/item"):
        link = urlsplit((item.findtext("link") or "").strip())
        if link.scheme != "https" or link.hostname != urlsplit(url).hostname:
            raise ValueError("Unexpected release link")
        date = parsedate_to_datetime(item.findtext("pubDate") or "")
        if date.tzinfo is None:
            raise ValueError("Undated release")
        records.append(int(date.timestamp()))
    if not records:
        raise ValueError("No release history")
    return records


def calendar_events(payload, now):
    data = json.loads(payload)
    start = datetime.fromisoformat(data["from"]).timestamp()
    end = datetime.fromisoformat(data["to"]).timestamp()
    if not (start <= now - WINDOW and end >= now + WINDOW + 300
            and -5 <= now - data["server_time"] <= 1200
            and isinstance(data["events"], list) and data["count"] == len(data["events"])):
        raise ValueError("Calendar window or timestamp invalid")
    result = []
    for e in data["events"]:
        if e["impact"] != "high" or type(e["ts"]) is not int or e["currency"] not in CURRENCIES:
            raise ValueError("Unexpected calendar event")
        result.append((e["currency"], e["ts"]))
    return result


def refresh():
    global snapshot
    now = int(time.time())
    try:
        events = calendar_events(read(CALENDAR), now)
        publications = {c: releases(url, read(url)) for c, url in RELEASES.items()}
        snapshot = {"state": "ready", "checked_at": now, "events": events, "releases": publications}
    except (OSError, ValueError, KeyError, TypeError, IndexError, ElementTree.ParseError) as error:
        snapshot = {"state": "unavailable", "checked_at": now, "error": type(error).__name__}


def monitor():
    while True:
        refresh()
        time.sleep(180)


def health():
    data = snapshot
    return {**{k: v for k, v in data.items() if k not in ("events", "releases")},
            "calendar": "ShowMyTrades", "release_sources": ["Federal Reserve", "ECB"]}


def permits(asset, now):
    # Supplemental veto. The scanner still requires its asset-specific verified news review.
    match = re.fullmatch(r"([A-Z]{3})/?([A-Z]{3}) OTC", asset.upper().strip())
    covered = CURRENCIES.intersection(match.groups()) if match else set()
    if not covered:
        return True
    data = snapshot
    if data["state"] != "ready" or not 0 <= now - data["checked_at"] <= 300:
        return False
    if any(c in covered and abs(ts - now) <= WINDOW for c, ts in data["events"]):
        return False
    return not any(abs(ts - now) <= WINDOW for c in covered for ts in data["releases"].get(c, []))

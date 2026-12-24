import json
from pathlib import Path
from urllib.request import urlopen


def read_feed(source):
    if source.startswith("https://"):
        with urlopen(source, timeout=10) as response:
            return json.load(response)
    return json.loads(Path(source).read_text(encoding="utf-8-sig"))

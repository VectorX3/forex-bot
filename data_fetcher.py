import yfinance as yf
import pandas as pd
from config import PAIRS, CANDLE_LIMIT

def get_candles(symbol: str, interval: str) -> pd.DataFrame | None:
    """
    Fetch OHLCV candle data for a given symbol and interval.

    Args:
        symbol   : e.g. "EURUSD=X"
        interval : e.g. "15m", "1h", "4h"

    Returns:
        A pandas DataFrame with columns:
        Open, High, Low, Close, Volume
        or None if the fetch fails.
    """

    # yfinance requires a 'period' depending on the interval
    period_map = {
        "15m": "5d",    # Last 5 days of 15-min candles
        "1h":  "30d",   # Last 30 days of 1-hr candles
        "4h":  "60d",   # Last 60 days of 4-hr candles
    }

    period = period_map.get(interval)

    if not period:
        print(f"[ERROR] Unsupported interval: {interval}")
        return None

    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)

        # Drop rows with missing values
        df.dropna(inplace=True)

        if df.empty:
            print(f"[WARNING] No data returned for {symbol} @ {interval}")
            return None

        # Keep only the columns we need
        df = df[["Open", "High", "Low", "Close", "Volume"]]

        # Trim to candle limit from config
        limit = CANDLE_LIMIT.get(interval, 100)
        df = df.tail(limit)

        return df

    except Exception as e:
        print(f"[ERROR] Failed to fetch {symbol} @ {interval}: {e}")
        return None


def fetch_all_pairs() -> dict:
    """
    Fetch candle data for ALL pairs across ALL timeframes.

    Returns a nested dictionary like:
    {
        "EURUSD=X": {
            "4h":  DataFrame,
            "1h":  DataFrame,
            "15m": DataFrame,
        },
        ...
    }
    """
    all_data = {}

    for symbol in PAIRS:
        all_data[symbol] = {}
        print(f"\n📡 Fetching data for {symbol}...")

        for interval in ["4h", "1h", "15m"]:
            df = get_candles(symbol, interval)

            if df is not None:
                all_data[symbol][interval] = df
                print(f"   ✅ {interval} — {len(df)} candles loaded")
            else:
                all_data[symbol][interval] = None
                print(f"   ❌ {interval} — failed to load")

    return all_data
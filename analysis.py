import pandas as pd
import ta
from config import EMA_FAST, EMA_SLOW, EMA_TREND, RSI_PERIOD, RSI_OB, RSI_OS


def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add technical indicators to a candle DataFrame.
    Adds: EMA Fast, EMA Slow, EMA Trend, RSI, MACD
    """
    close = df["Close"]

    # ── EMAs ──────────────────────────────────────────
    df["ema_fast"]  = ta.trend.ema_indicator(close, window=EMA_FAST)
    df["ema_slow"]  = ta.trend.ema_indicator(close, window=EMA_SLOW)
    df["ema_trend"] = ta.trend.ema_indicator(close, window=EMA_TREND)

    # ── RSI ───────────────────────────────────────────
    df["rsi"] = ta.momentum.rsi(close, window=RSI_PERIOD)

    # ── MACD ──────────────────────────────────────────
    macd = ta.trend.MACD(close)
    df["macd"]        = macd.macd()
    df["macd_signal"] = macd.macd_signal()
    df["macd_diff"]   = macd.macd_diff()  # histogram

    return df


def get_signal(df: pd.DataFrame) -> str:
    """
    Analyse the last two candles of a DataFrame
    and return 'BUY', 'SELL', or 'NEUTRAL'.
    """
    df = calculate_indicators(df)
    df.dropna(inplace=True)

    if len(df) < 3:
        return "NEUTRAL"

    # Get the last two candles for crossover detection
    prev = df.iloc[-2]
    curr = df.iloc[-1]

    # ── BUY Conditions ────────────────────────────────
    ema_bull        = curr["ema_fast"] > curr["ema_slow"]
    trend_bull      = curr["Close"]    > curr["ema_trend"]
    rsi_bull        = curr["rsi"]      < RSI_OB
    macd_cross_bull = (prev["macd_diff"] < 0) and (curr["macd_diff"] > 0)

    # ── SELL Conditions ───────────────────────────────
    ema_bear        = curr["ema_fast"] < curr["ema_slow"]
    trend_bear      = curr["Close"]    < curr["ema_trend"]
    rsi_bear        = curr["rsi"]      > RSI_OS
    macd_cross_bear = (prev["macd_diff"] > 0) and (curr["macd_diff"] < 0)

    # ── Decision ──────────────────────────────────────
    buy_score  = sum([ema_bull, trend_bull, rsi_bull, macd_cross_bull])
    sell_score = sum([ema_bear, trend_bear, rsi_bear, macd_cross_bear])

    if buy_score >= 3:
        return "BUY"
    elif sell_score >= 3:
        return "SELL"
    else:
        return "NEUTRAL"


def analyse_pair(symbol: str, data: dict) -> dict:
    """
    Run multi-timeframe analysis on a single pair.
    Returns a result dict with signals for each timeframe
    and a final combined signal.

    Args:
        symbol : e.g. "EURUSD=X"
        data   : dict with keys "4h", "1h", "15m" → DataFrames

    Returns:
        {
            "symbol"  : "EURUSD=X",
            "signal_4h"  : "BUY" | "SELL" | "NEUTRAL",
            "signal_1h"  : "BUY" | "SELL" | "NEUTRAL",
            "signal_15m" : "BUY" | "SELL" | "NEUTRAL",
            "final"      : "BUY" | "SELL" | "NO SIGNAL",
        }
    """
    result = {
        "symbol"     : symbol,
        "signal_4h"  : "NEUTRAL",
        "signal_1h"  : "NEUTRAL",
        "signal_15m" : "NEUTRAL",
        "final"      : "NO SIGNAL",
    }

    # Analyse each timeframe
    for tf in ["4h", "1h", "15m"]:
        df = data.get(tf)
        if df is not None and not df.empty:
            signal = get_signal(df.copy())
            result[f"signal_{tf}"] = signal
        else:
            result[f"signal_{tf}"] = "NEUTRAL"

    # ── MTF Confluence: All 3 must agree ──────────────
    signals = [result["signal_4h"], result["signal_1h"], result["signal_15m"]]

    if signals.count("BUY")  == 3:
        result["final"] = "BUY"
    elif signals.count("SELL") == 3:
        result["final"] = "SELL"
    else:
        result["final"] = "NO SIGNAL"

    return result
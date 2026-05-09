from data_fetcher import fetch_all_pairs
from analysis import analyse_pair
from signals import send_all_signals

def run_analysis():
    print("\n🤖 Forex Signal Bot — Running Analysis...")
    print("="*50)

    # Step 1: Fetch all candle data
    data = fetch_all_pairs()

    # Step 2: Analyse each pair
    results = []
    print("\n📈 Analysing pairs...")

    for symbol, timeframes in data.items():
        result = analyse_pair(symbol, timeframes)
        results.append(result)

        print(f"\n   📊 {result['symbol']}")
        print(f"      4H  → {result['signal_4h']}")
        print(f"      1H  → {result['signal_1h']}")
        print(f"      15M → {result['signal_15m']}")
        print(f"      Final: {result['final']}")

    # Step 3: Send signals to Telegram
    send_all_signals(results)

    print("\n✅ Analysis complete.")


if __name__ == "__main__":
    run_analysis()
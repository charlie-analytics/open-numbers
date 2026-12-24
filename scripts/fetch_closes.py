"""Daily closes of bitcoin and ether. Takes a few seconds and needs no key.

    python scripts/fetch_closes.py
    python scripts/fetch_closes.py --last 2026-12-23
"""
import argparse
import csv
import datetime as dt
import hashlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from open_numbers.public_sources import binance_closes, coin_metrics_closes, without_holes  # noqa: E402

FIRST = dt.date(2017, 8, 17)        # first day of both pairs at Binance
OLDER = dt.date(2013, 1, 1)         # the longer record, only from Coin Metrics
JOBS = [("btc_binance", binance_closes, "BTCUSDT", FIRST), ("eth_binance", binance_closes, "ETHUSDT", FIRST),
        ("btc_coinmetrics", coin_metrics_closes, "btc", OLDER)]


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--last", default="2026-12-23", help="last finished day (default: the day used on the page)")
    last = dt.date.fromisoformat(ask.parse_args().last)
    (ROOT / "data").mkdir(exist_ok=True)
    for name, read, symbol, first in JOBS:
        days, closes = without_holes(read(symbol, first, last), first, last)
        path = ROOT / "data" / f"{name}.csv"
        with path.open("w", newline="") as file:
            out = csv.writer(file, lineterminator="\n")
            out.writerow(["day", "close"])
            out.writerows(zip(days, closes))
        print(f"{name}: {len(days):,} days, {days[0]} to {days[-1]}, fingerprint {fingerprint(path)[:16]}")


if __name__ == "__main__":
    main()

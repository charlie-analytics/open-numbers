"""Readers for public addresses that need no key. Nothing here is stored in the project.

Each source has its own terms, listed in DATA_SOURCES.md. Read them before you pass data on.
"""
import datetime as dt
import gzip
import json
import time
import urllib.error
import urllib.parse
import urllib.request

UTC = dt.timezone.utc


def get_json(url, tries=4, timeout=40, **query):
    """Read one address, wait longer after each failure."""
    if query:
        url += "?" + urllib.parse.urlencode(query)
    request = urllib.request.Request(url, headers={"User-Agent": "open-numbers/0.1", "Accept-Encoding": "gzip"})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as answer:
                body = answer.read()
                if answer.headers.get("Content-Encoding") == "gzip":
                    body = gzip.decompress(body)
                return json.loads(body)
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as error:
            if attempt == tries - 1:
                raise RuntimeError(f"no answer from {urllib.parse.urlsplit(url).netloc}: {error}") from error
            time.sleep(2 * (attempt + 1))


def _milliseconds(day):
    return int(dt.datetime(day.year, day.month, day.day, tzinfo=UTC).timestamp() * 1000)


def binance_closes(symbol, first, last):
    """Daily closes at midnight UTC as {date: close}, both days included."""
    out, start, end = {}, _milliseconds(first), _milliseconds(last) + 86_399_999
    while start <= end:
        rows = get_json("https://data-api.binance.vision/api/v3/klines", symbol=symbol, interval="1d",
                        limit=1000, startTime=start, endTime=end)
        if not rows:
            break
        for row in rows:
            out[dt.datetime.fromtimestamp(row[0] / 1000, UTC).date()] = float(row[4])
        start = rows[-1][0] + 86_400_000
    return out


def coin_metrics_closes(asset, first, last):
    """Daily reference price of Coin Metrics as {date: price}, stamped like the Binance closes.

    Coin Metrics names a price after the day that ends with it, so no shift is needed.
    """
    out, page = {}, None
    while True:
        query = dict(assets=asset, metrics="PriceUSD", frequency="1d", page_size=10000,
                     start_time=first.isoformat(), end_time=last.isoformat())
        if page:
            query["next_page_token"] = page
        answer = get_json("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics", **query)
        for row in answer["data"]:
            if row.get("PriceUSD"):
                out[dt.date.fromisoformat(row["time"][:10])] = float(row["PriceUSD"])
        page = answer.get("next_page_token")
        if not page:
            return out


def without_holes(closes, first, last):
    """The prices in order. Raises if a day is missing, because a hole would shift every term."""
    days = [first + dt.timedelta(days=i) for i in range((last - first).days + 1)]
    missing = [d for d in days if d not in closes]
    if missing:
        raise ValueError(f"{len(missing)} days are missing, the first is {missing[0]}")
    return days, [closes[d] for d in days]

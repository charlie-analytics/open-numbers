"""Settled questions of Polymarket with the price one day and one week before the planned end.

    python scripts/fetch_forecasts.py --last 2026-12-20 --days 2
    python examples/calibration_report.py data/forecasts.csv

One day takes about a minute, so a full year is a job for a night. Finished days stay in the
file and are not read again.

The draw, in the order in which it happens:
  1. events that ended that day with at least $50,000 traded, without the coin flips on the
     next five or fifteen minutes
  2. up to 16 sports events and up to 20 others
  3. one question from each event, so that a match with 200 side bets counts once
Steps 2 and 3 are random but repeatable: events and questions are sorted by a hash of their
number, so everybody who runs this gets the same draw.
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from open_numbers.public_sources import get_json  # noqa: E402

EVENTS = "https://gamma-api.polymarket.com/events"
PRICES = "https://data-api.polymarket.com/v2/prices-history"
SPORT = {"sports", "esports", "games", "soccer", "tennis", "basketball", "baseball", "nfl", "nba", "mlb", "cricket"}
COIN_FLIPS = {"up-or-down", "5M", "15M", "finance-updown"}
KEEP = {"sport": 16, "other": 20}
FIELDS = ["event", "day", "kind", "said", "said_week_before", "happened", "traded"]


def draw_order(number):
    return int(hashlib.md5(str(number).encode()).hexdigest()[:12], 16)


def moment(text):
    text = text.replace("Z", "+00:00").replace(" ", "T")
    return dt.datetime.fromisoformat(text + ":00" if text.endswith("+00") else text)


def open_questions(event, day):
    """Questions that end that day and were still open 24 hours before the planned end."""
    out = []
    for q in event.get("markets", []):
        if not all(q.get(k) for k in ("endDate", "startDate", "clobTokenIds", "closedTime")):
            continue
        end, start = moment(q["endDate"]), moment(q["startDate"])
        asked = end - dt.timedelta(days=1)
        if q["endDate"][:10] == day.isoformat() and start < asked < moment(q["closedTime"]):
            out.append((q, start, end))
    return out


def price_at(token, when):
    """Last price seen before a moment, if it is less than a day old."""
    rows = get_json(PRICES, token_id=token, as_of=int(when.timestamp())).get("data") or []
    if rows and when.timestamp() - rows[-1]["timestamp"] <= 86400:
        return round(rows[-1]["price"], 4)
    return None


def one_day(day):
    found = {"sport": [], "other": []}
    for offset in range(0, 1500, 100):
        page = get_json(EVENTS, closed="true", limit=100, offset=offset, order="volume", ascending="false",
                        end_date_min=f"{day}T00:00:00Z", end_date_max=f"{day + dt.timedelta(days=1)}T00:00:00Z",
                        volume_min=50000)
        for event in page:
            tags = {t["slug"] for t in event.get("tags", [])}
            questions = [] if tags & COIN_FLIPS else open_questions(event, day)
            if questions:
                found["sport" if tags & SPORT else "other"].append((event, questions))
        if len(page) < 100:
            break
    for kind, events in found.items():
        events.sort(key=lambda e: draw_order(e[0]["id"]))
        for event, questions in events[:KEEP[kind]]:
            q, start, end = min(questions, key=lambda x: draw_order(x[0]["id"]))
            paid = float(json.loads(q["outcomePrices"])[0])
            if paid not in (0, 1):          # a draw or a cancelled question
                continue
            token, price = json.loads(q["clobTokenIds"])[0], {}
            for days_before in (1, 7):
                when = end - dt.timedelta(days=days_before)
                price[days_before] = price_at(token, when) if start < when else None
            if price[1] is not None:
                yield dict(event=event["id"], day=day.isoformat(), kind=kind, said=price[1], happened=int(paid),
                           said_week_before="" if price[7] is None else price[7],
                           traded=round(float(q.get("volumeNum") or 0)))


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--last", required=True, help="last day, at least four days ago, so that answers are settled")
    ask.add_argument("--days", type=int, default=1)
    ask.add_argument("--file", default=str(ROOT / "data" / "forecasts.csv"))
    given = ask.parse_args()
    path = pathlib.Path(given.file)
    done = {r["day"] for r in csv.DictReader(path.open())} if path.exists() else set()
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with path.open("a", newline="") as file:
        out = csv.DictWriter(file, FIELDS, lineterminator="\n")
        if new:
            out.writeheader()
        for i in range(given.days):
            day = dt.date.fromisoformat(given.last) - dt.timedelta(days=i)
            if day.isoformat() not in done:
                rows = list(one_day(day))
                out.writerows(rows)
                file.flush()
                print(day, len(rows), "questions")


if __name__ == "__main__":
    main()

"""The score of Sunday and of the last moment, for a file with your own prices.

    python examples/weekend_report.py your_weekends.csv

One row for each weekend and share, with these columns:
  weekend, share, friday_close, token_at_bell, token_sunday, token_at_opening, monday_open, dividend
"""
import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from open_numbers import weekend as wk  # noqa: E402


def show(guess, real, weekend, name="Sunday at 17:00"):
    low, high = wk.weekend_range(guess, real, weekend)
    right, asked = wk.right_direction(guess, real)
    print(f"   {name}: {100 * wk.part_of_the_way(guess, real):.1f}% of the way, "
          f"range {100 * low:.0f} to {100 * high:.0f}% over {len(set(weekend))} weekends and {len(guess)} pairs")
    print(f"   {name}: right direction {right} of {asked} times after a move of 1% or more")


def read(path):
    with open(path, newline="") as file:
        rows = list(csv.DictReader(file))
    f = lambda r, k: float(r[k])
    real = [wk.real_move(f(r, "friday_close"), f(r, "monday_open"), f(r, "dividend")) for r in rows]
    guess = {k: [wk.token_move(f(r, "token_at_bell"), f(r, k)) for r in rows] for k in ("token_sunday", "token_at_opening")}
    return guess, real, [r["weekend"] for r in rows]


if __name__ == "__main__":
    guesses, real, weekend = read(sys.argv[1] if len(sys.argv) > 1 else "data/weekend.csv")
    show(guesses["token_sunday"], real, weekend)
    show(guesses["token_at_opening"], real, weekend, "Monday, just before 9:30")

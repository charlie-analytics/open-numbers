"""Ten groups for a file of settled questions.

    python examples/calibration_report.py data/forecasts.csv

The file needs the columns said (0 to 1), happened (0 or 1) and day. If there is a column
`traded`, questions with less than $100 traded are left out, because nobody had set a price.
"""
import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from open_numbers import calibration as cal  # noqa: E402


def show(said, happened, day):
    groups, luck = cal.ten_groups(said, happened), cal.luck_range(said, happened, day)
    print("   market said   happened   luck gives   questions")
    for g, r in zip(groups, luck):
        if g:
            mark = "" if cal.fits_luck(g, r) else "   more than luck"
            print(f"   {g.said:10.1f}%  {g.happened:8.1f}%   {r[0]:3.0f} to {r[1]:3.0f}   {g.questions:9,}{mark}")
    seventy = cal.near(said, happened)
    if seventy:
        print(f"   said about 70%: happened {seventy.happened:.0f} times in 100, from {seventy.questions} questions")
    print(f"   usual miss {cal.usual_miss(groups):.1f} points over {len(said):,} questions")


def read(path):
    with open(path, newline="") as file:
        rows = [r for r in csv.DictReader(file) if float(r.get("traded") or 100) >= 100]
    return [float(r["said"]) for r in rows], [int(r["happened"]) for r in rows], [r["day"] for r in rows]


if __name__ == "__main__":
    show(*read(sys.argv[1] if len(sys.argv) > 1 else "data/forecasts.csv"))

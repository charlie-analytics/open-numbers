"""All three methods on invented data. Needs no internet and takes a few seconds.

    python examples/run_example.py
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import invented_data as made_up  # noqa: E402
from calibration_report import show as show_calibration  # noqa: E402
from open_numbers import last_day, resampling  # noqa: E402
from weekend_report import show as show_weekend  # noqa: E402


def show_loans(closes, term=365, loan=0.5):
    end = last_day.short_at_end(closes, term, loan)
    some_day = last_day.short_on_some_day(closes, term, loan)
    worth = last_day.value_at_end(closes, term)
    alike = resampling.worth_in_independent_days(end, term)
    print(f"A loan of ${100 * loan:.0f} on $100 of coin for {term} days, {len(end):,} first days")
    print(f"  not covered on the last day    {100 * end.mean():5.1f}%")
    print(f"  below the loan on some day     {100 * some_day.mean():5.1f}%")
    print(f"  charge that breaks even        ${100 * last_day.fair_charge(worth, loan):.2f} on each $100 lent")
    print(f"  the {len(end):,} windows hold about as much as {alike:.0f} unrelated ones")
    print(f"  separate stretches of losses   {len(last_day.stretches(end, 30))}")


if __name__ == "__main__":
    print("1. Does 70% mean 70%? An honest market")
    show_calibration(*made_up.questions())
    print("\n   The same with a market that says yes too easily")
    show_calibration(*made_up.questions(tilt=0.08))
    print("\n2. Does the Sunday price know Monday's opening? A token that knows a quarter of it")
    show_weekend(*made_up.weekends())
    print("\n3. A loan judged only on its last day")
    show_loans(made_up.coin()[1])

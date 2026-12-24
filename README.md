# open-numbers

Three pages of [charliequantlab.com](https://charliequantlab.com) rest on a simple count that anybody can repeat. This project holds the counting, written again from scratch to be read: a small Python package, scripts that fetch public data, and tests with invented data.

| Page | Question | Module |
|---|---|---|
| [Does 70 mean 70?](https://charliequantlab.com/Does_70_Mean_70) | When a market says 70%, does it happen 70 times in 100? | `calibration.py` |
| [Weekend Price](https://charliequantlab.com/Weekend_Price) | Does the Sunday price of a token know Monday's opening price of the share? | `weekend.py` |
| [Haircut Desk](https://charliequantlab.com/Haircut_Desk), last part | How often would bitcoin have covered a loan that is judged only on its last day? | `last_day.py`, `resampling.py` |

## Try it

```
pip install -r requirements.txt
python examples/run_example.py        # all three methods on invented data, no internet
python -m pytest                      # tests with invented data and sums done by hand
```

## 1. Does 70% mean 70%?

**The question.** A ticket that pays $1 if something happens costs 70 cents. So the market says 70%. One question can never show that this was wrong. Many can.

**The method.** Take settled questions, one from each event, with the price 24 hours before the planned end. Sort them into ten groups by price. In each group, compare the average price with the share of questions that came true. The *usual miss* is the gap between the two, averaged so that every question counts once:

```
usual miss = sum over groups of  questions * |happened - said|  /  all questions
```

The range that luck alone gives comes from drawing whole days again at random, 400 times. Questions that end on the same day share news, so single questions must not be drawn on their own.

**The answer on the page.** 9,452 questions of the year to 20 December 2026. When Polymarket said about 70%, it happened 67 times in 100. The usual miss was 0.9 points.

**How it could be wrong.**
- *Picking busy questions picks winners.* Late money flows into the side that is about to win. The draw therefore happens before a question's own trading is looked at. On the page, keeping only busy questions doubled the miss to 1.9 points.
- *The choice of the moment.* A week before the end the miss was 4.1 points.
- *Many easy questions.* 48% of them were below 10% or above 90%, and they pull the average miss down. Look at the groups in the middle too.
- *Ten groups, ten chances.* With a 90% range, about one group in ten falls outside by luck. In the example with an honest market it is two.
- *Which answer is "yes".* The price is that of the first answer listed. Who words the question decides what that is.

## 2. Does the Sunday price know Monday's opening?

**The question.** New York closes on Friday at 16:00 and opens on Monday at 9:30. Tokens of the same shares trade all weekend. Do they already know where the share will open?

**The method.** The distance from Friday's close to Monday's opening is the way. The guess is how far the token has moved since the closing bell.

```
real  = (Monday's opening + dividend of that day) / Friday's close - 1
guess = token at that moment / token at the closing bell - 1
score = 1 - sum of |guess - real| / sum of |real|
```

1 is a perfect guess, 0 is as good as Friday's price, and below 0 is worse. The range comes from drawing whole weekends again, because ten shares on one weekend move together.

**The answer on the page.** Hardly. Over 68 weekends and 10 shares, the token had come -0.5% of the way by Sunday at 17:00 and 82% just before the opening. After a move of 1% or more by Sunday, the direction was right 120 of 179 times.

**How it could be wrong.**
- *One weekend can carry the result.* The score adds up distances, so a few large moves weigh most. The range over weekends shows it: about -10% to 7% on Sunday.
- *Old prices.* If nobody traded, the last price stands. It may be hours old.
- *A premium is no news.* The guess starts from the token's own price at the bell, so a token that always costs 1% too much gets no credit and no blame for it.
- *Early closing days and clock changes* shift the bell. An early version of our script missed the 13:00 closes, and the score moved from -0.5% to -0.1%.
- *The score is strict.* A guess in the right direction that runs too far can score below 0.

## 3. A loan that is judged only on its last day

**The question.** A lender gives $50 on $100 of bitcoin, asks for nothing on the way and looks once, on the last day. How often is the bitcoin then worth less than the loan?

**The method.** Take every day as a first day and compare its close with the close at the end of the term. Then compare with a lender who looks at every close. Then ask how much evidence there really is, because loans that start one day apart are nearly the same loan.

**The answer.** Daily closes at Binance, 17 August 2017 to 23 December 2026:

| Term | Below half on the last day |
|---|---|
| 90 days | 39 of 3,326 (1.2%) |
| 180 days | 154 of 3,236 (4.8%) |
| 365 days | 278 of 3,051 (9.1%) |
| 365 days, at some close on the way | 766 of 3,051 (25.1%) |

The 3,051 yearly loans carry about as much evidence as 15 unrelated ones, and the losses come from three stretches of falling prices. A tested 90% range for the 9.1% runs from 2.5% to 28.5%.

**How it could be wrong.** One coin in one rising period, closing prices only, no interest, no cost of selling, and only a handful of bad stretches.

## Does this give the numbers of the pages?

Checked on 24 December 2026.

| Page | Published | This project |
|---|---|---|
| Does 70 mean 70, days to 20 December 2026 | 9,452 questions, 67 in 100 from 278 questions, miss 0.9 | the same |
| Luck ranges of the ten groups | for example 65 to 74 for the group at 75% | the same, up to 1 point in 2 groups, because the random draws differ |
| Weekend Price, Mondays to 21 December 2026 | -0.5%, 120 of 179, 82% | the same, all 680 pairs agree |
| Haircut Desk, last day | 39, 154, 278 and 766 | the same |

For the first row, the year of prices came from the site's own collection. Four of its days, 17 to 20 December 2026, were collected again with `fetch_forecasts.py`. The three that could be compared question by question were identical.

**What is not here.** The pages also show the same test on Kalshi, share prices after hours, futures, two more trading places and the cost of trading. This project leaves them out to stay small.

## With real data

```
python scripts/fetch_forecasts.py --last 2026-12-20 --days 2     # about half a minute for each day
python examples/calibration_report.py data/forecasts.csv

python examples/weekend_report.py your_weekends.csv

python scripts/fetch_closes.py                                   # daily closes of bitcoin and ether, no key
```

For the weekends you bring your own opening and closing prices, because we know of no free source whose terms allow a script like this. The columns are listed at the top of `examples/weekend_report.py`.

No market data is stored in this project. [DATA_SOURCES.md](DATA_SOURCES.md) lists each source and its terms.

## Licence

The code is under the MIT licence. Results that you work out from Binance or Coin Metrics prices follow the terms of those sources.

AI tools helped with the code and the text. Nothing here is advice about money.

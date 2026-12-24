# Where the numbers come from, and what you may do with them

This project stores no market data. Each script fetches from a public address without a key.
Terms were read on 24 December 2026 where a link to them is given. They can change, so read
them again before you publish.

| Script | Source | Terms |
|---|---|---|
| `fetch_closes.py` | [Binance Vision](https://data.binance.vision), daily closes | [CC BY-NC-SA 4.0 with extra conditions](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md): non-commercial, with credit, and results worked out from the data keep the same licence |
| `fetch_closes.py` | [Coin Metrics community data](https://github.com/coinmetrics/data) | CC BY-NC 4.0: non-commercial, with credit |
| `fetch_forecasts.py` | Polymarket, public addresses for events and prices | No open licence that we know of. Fetch for your own study, do not pass the file on |

The invented data in `examples/invented_data.py` is free to use like the code.

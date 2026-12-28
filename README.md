# Economic Data Pipeline

**Status:** In progress

## Question

Are US wages keeping up with prices, and can the answer update itself?

## Findings

_To be added when the pipeline is running._

## Data

Monthly series from the [BLS Public Data API](https://www.bls.gov/developers/):

| Series ID | What it measures |
| --- | --- |
| `LNS14000000` | Unemployment rate |
| `CUSR0000SA0` | Consumer Price Index, all items |
| `CES0500000003` | Average hourly earnings, private employers |
| `CES0000000001` | Total nonfarm jobs |

All four are seasonally adjusted.

Source: U.S. Bureau of Labor Statistics. BLS.gov cannot vouch for the data or analyses derived from these data after the data have been retrieved from BLS.gov.

## How it works

1. **Extract:** request each series from the API
2. **Transform:** fix dates and types, and handle missing months
3. **Load:** insert or update rows in SQLite, so reruns never create duplicates
4. **Check:** stop with a clear error if a series is empty or out of date
5. **Schedule:** run automatically with GitHub Actions

## Limitations

_To be added._

## How to run

1. Clone this repo and create a virtual environment
2. Run `pip install -r requirements.txt`
3. Get a free [BLS registration key](https://data.bls.gov/registrationEngine/)
4. Create a file named `.env` containing `BLS_API_KEY=your_key`
5. Run `python pipeline.py`

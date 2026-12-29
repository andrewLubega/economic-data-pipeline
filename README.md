# Economic Data Pipeline

[![Update data](https://github.com/andrewLubega/economic-data-pipeline/actions/workflows/update-data.yml/badge.svg)](https://github.com/andrewLubega/economic-data-pipeline/actions/workflows/update-data.yml)

## Question

Are US wages keeping up with prices, and can the answer update itself?

## Findings

![Pay growth compared with price growth since 2008](images/pay_vs_prices.png)

The chart updates itself. As of November 2026:

- **Pay is not keeping up.** Average hourly pay rose 3.0% over the year, while prices rose 3.7%.
- **The largest squeeze was in 2021 and 2022.** Price growth peaked near 9% in mid-2022, while pay growth stayed below 6%.
- **The 2020 pay spike is misleading.** Average pay jumped about 8% mostly because lower-paid workers lost their jobs, not because people got raises.

## Data

Monthly series from the [BLS Public Data API](https://www.bls.gov/developers/), covering 2007 to today:

| Series ID | What it measures |
| --- | --- |
| `LNS14000000` | Unemployment rate |
| `CUSR0000SA0` | Consumer Price Index, all items |
| `CES0500000003` | Average hourly earnings, private employers |
| `CES0000000001` | Total nonfarm jobs |

All four are seasonally adjusted.

Source: U.S. Bureau of Labor Statistics, first retrieved December 28, 2026. BLS.gov cannot vouch for the data or analyses derived from these data after the data have been retrieved from BLS.gov.

## How it works

1. **Extract:** requests 20 years of each series from the API
2. **Transform:** shapes the response into one row per series per month
3. **Check:** stops before saving if a series is empty, out of date, or has a value of zero or less
4. **Load:** adds new months and updates revised values in SQLite, so reruns never create duplicates
5. **Report:** compares yearly pay growth with yearly price growth and redraws the chart
6. **Schedule:** runs every Monday with GitHub Actions and commits only when something changed

## Limitations

- BLS has no October 2025 value for prices or unemployment because of the government shutdown. I left the gap blank instead of estimating it.
- Average pay can rise or fall when the mix of workers changes, even if nobody's pay does.
- These are national averages, so they may not match any one person, job or city.
- The written findings are from November 2026. Only the chart and data update on their own.

## How to run

1. Clone this repo and create a virtual environment
2. Run `pip install -r requirements.txt`
3. Get a free [BLS registration key](https://data.bls.gov/registrationEngine/)
4. Create a file named `.env` containing `BLS_API_KEY=your_key`
5. Run `python pipeline.py`, then `python report.py`
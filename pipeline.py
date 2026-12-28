import os
from datetime import datetime

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

URL = "https://api.bls.gov/publicAPI/v2/timeseries/data/"
SERIES = {
    "LNS14000000": "Unemployment rate (%)",
    "CUSR0000SA0": "Consumer prices (index)",
    "CES0500000003": "Average hourly pay ($)",
    "CES0000000001": "Total jobs (thousands)",
}

def extract():
    """Ask BLS for the latest data"""
    this_year = datetime.today().year
    payload = {
        "seriesid": list(SERIES),
        "startyear": str(this_year - 19),
        "endyear": str(this_year),
        "registrationkey": os.environ["BLS_API_KEY"],
    }
    response = requests.post(URL, json=payload, timeout=30)
    response.raise_for_status()
    result = response.json()
    if result["status"] != "REQUEST_SUCCEEDED":
        raise RuntimeError(f"BLS request failed: {result['status']}")
    return result["Results"]["series"]

def transform(raw):
    """Turn the BLS response into a table with one row per series per month."""
    rows = []
    for series in raw:
        for item in series["data"]:
            rows.append({
                "series_id": series["seriesID"],
                "date": f"{item['year']}-{item['period'][1:]}-01",
                "value": item["value"],
            })
    df = pd.DataFrame(rows)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    return df.sort_values(["series_id", "date"], ignore_index=True)

if __name__ == "__main__":
    df = transform(extract())
    print(len(df), "rows from", df["date"].min(), "to", df["date"].max())
    print(df.groupby("series_id").tail(1))
    print("Missing values:")
    print(df[df["value"].isna()])
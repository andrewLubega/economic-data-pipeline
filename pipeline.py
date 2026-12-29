import os
import sqlite3
from datetime import datetime

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()
DB_PATH ="data/economy.db"
MAX_AGE_DAYS = 100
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

def check(df):
    """Stop the pipeline if the data looks wrong, before anything is saved."""
    for series_id, name in SERIES.items():
        values = df[df["series_id"] == series_id].dropna(subset=["value"])
        if values.empty:
            raise ValueError(f"{name}: No data came back")

        if (values["value"] <= 0).any():
            raise ValueError(f"{name}: found a value of zero or less")

        latest = datetime.fromisoformat(values["date"].max())
        age = (datetime.today() - latest).days
        if age > MAX_AGE_DAYS:
            raise ValueError(f"{name}: latest data is {age} days old")

        print(f"OK {name}: {len(values)} months, latest {latest:%B %Y}")

def load(df):
    """Save the table to SQLite. New months are added and revised values are updated."""
    os.makedirs("data", exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    with con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS observations(
                series_id TEXT,
                date TEXT,
                value REAL,
                PRIMARY KEY(series_id, date)
            )
        """)
        con.executemany(
            """
            INSERT INTO observations (series_id, date, value)
            VALUES (?, ?, ?)
            ON CONFLICT(series_id, date) DO UPDATE SET value = excluded.value
            WHERE value IS NOT excluded.value
            """,
            df[["series_id", "date", "value"]].values.tolist(),
        )
    total = con.execute("SELECT COUNT(*) FROM observations").fetchone()[0]
    con.close()
    return total

if __name__ == "__main__":
    df = transform(extract())
    print(len(df), "rows from", df["date"].min(), "to", df["date"].max())
    check(df)
    print("Rows in database:", load(df))
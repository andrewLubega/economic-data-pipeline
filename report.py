import os 
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

PRICES = "CUSR0000SA0"
PAY = "CES0500000003"

con = sqlite3.connect("data/economy.db")
df = pd.read_sql("SELECT * FROM observations", con, parse_dates=["date"])
con.close()

# One column per series, then the percent change from the same month a year earlier
wide = df.pivot(index="date", columns="series_id", values="value")
growth = wide.pct_change(12, fill_method=None) * 100

latest = growth[[PAY, PRICES]].dropna().iloc[-1]
month = f"{latest.name:%B %Y}"
gap = latest[PAY] - latest[PRICES]
answer = "Pay is growing faster than prices" if gap > 0 else "Prices are growing faster than pay"

print (f"{month}: pay {latest[PAY]:.1f}%, prices {latest[PRICES]:.1f}%, gap {gap:+.1f} points")
print(answer)

fig, ax = plt.subplots(figsize=(9,5 ))
for series_id, label, color in [(PAY, "Pay", "#2A6F97"), (PRICES, "Prices", "#E07A1F")]:
    ax.plot(growth.index, growth[series_id], color=color, linewidth=2,
            label=f"{label} (now {latest[series_id]:.1f}%)")
    ax.plot(latest.name, latest[series_id], "o", color=color)
ax.axhline(0, color="gray", linewidth=0.8)
ax.set_title(f"{answer}: {month}")
ax.set_ylabel("Change from a year earlier (%)")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False)
fig.tight_layout()

os.makedirs("images", exist_ok=True)
fig.savefig("images/pay_vs_prices.png", dpi=150)
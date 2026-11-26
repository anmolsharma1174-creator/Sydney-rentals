"""Charts for the README. Usage: python src/charts.py"""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"

df = pd.read_csv(OUT / "monthly_median_rent.csv")
df["month"] = pd.to_datetime(df["month"])

fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(df["month"], df["median_rent"], color="#2f6db5", linewidth=2.2)
ax.set_title("Median weekly rent, new leases, Greater Sydney", loc="left", fontsize=13, fontweight="bold")
ax.set_ylabel("$ per week")
ax.yaxis.set_major_formatter(lambda v, _: f"${v:,.0f}")
for spine in ("top", "right"):
    ax.spines[spine].set_visible(False)
ax.grid(axis="y", alpha=0.3)
first, last = df.iloc[0], df.iloc[-1]
for row, ha in ((first, "left"), (last, "right")):
    ax.annotate(f"${row.median_rent:,.0f}", (row.month, row.median_rent),
                xytext=(0, 8), textcoords="offset points", ha=ha, fontsize=10)
fig.text(0.01, 0.01, "Source: NSW Fair Trading rental bond lodgements, 2023–2025. Houses, units and townhouses only.",
         fontsize=8, color="#666")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT / "monthly_median_rent.png", dpi=150)
print("Wrote outputs/monthly_median_rent.png")

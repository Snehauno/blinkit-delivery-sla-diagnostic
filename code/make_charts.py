import sys
sys.path.insert(0, ".")
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

exec(open("code/part_b.py").read())

os.makedirs("outputs/charts", exist_ok=True)

# Chart 1: cluster on-time
table = by_cluster.sort_values("on_time_pct")
plt.figure(figsize=(8, 5))
plt.barh(table["cluster"], table["on_time_pct"])
plt.axvline(77.90, color="red", linestyle="--", label="Overall 77.90%")
plt.xlabel("On-time % (within 10 min)")
plt.title("On-time % by Cluster")
plt.legend()
plt.tight_layout()
plt.savefig("outputs/charts/cluster_on_time.png", dpi=150)
plt.close()

# Chart 2: band on-time
order = ["Morning", "Lunch", "Afternoon", "Evening"]
table = by_band.set_index("band").loc[order].reset_index()
plt.figure(figsize=(8, 5))
plt.bar(table["band"], table["on_time_pct"])
plt.ylabel("On-time %")
plt.title("On-time % by Time Band")
plt.tight_layout()
plt.savefig("outputs/charts/band_on_time.png", dpi=150)
plt.close()

# Chart 3: cluster x band heatmap style table chart
pivot = by_cluster_band.pivot(index="cluster", columns="band", values="on_time_pct")[order]
plt.figure(figsize=(8, 5))
plt.imshow(pivot.values, cmap="RdYlGn", vmin=0, vmax=100)
plt.xticks(range(len(order)), order)
plt.yticks(range(len(pivot.index)), pivot.index)
for i in range(len(pivot.index)):
    for j in range(len(order)):
        plt.text(j, i, f"{pivot.values[i, j]:.1f}", ha="center", va="center")
plt.colorbar(label="On-time %")
plt.title("On-time %: Cluster x Time Band")
plt.tight_layout()
plt.savefig("outputs/charts/cluster_band_heatmap.png", dpi=150)
plt.close()

# Chart 4: daily trend by city
plt.figure(figsize=(9, 5))
for city, group in daily.groupby("city"):
    plt.plot(group["order_date"], group["on_time_pct"], marker="o", label=city)
plt.ylabel("On-time %")
plt.title("Daily On-time % by City")
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("outputs/charts/daily_trend.png", dpi=150)
plt.close()

# Chart 5: category on-time
table = by_category.sort_values("on_time_pct")
plt.figure(figsize=(8, 5))
plt.barh(table["category"], table["on_time_pct"])
plt.xlabel("On-time %")
plt.title("On-time % by Category")
plt.tight_layout()
plt.savefig("outputs/charts/category_on_time.png", dpi=150)
plt.close()

print("Charts done")

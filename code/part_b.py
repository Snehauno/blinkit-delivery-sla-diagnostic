import sys
sys.path.insert(0, ".")
import os
import pandas as pd
from helpers import load_csv, drop_exact_duplicates, fmt

os.makedirs("outputs/tables", exist_ok=True)

df = load_csv("data/orders_raw.csv")
df = drop_exact_duplicates(df)

median_valid_delivery = df.loc[df['delivery_min'] <= 90, 'delivery_min'].median()
median_valid_distance = df.loc[df['distance_km'] <= 10, 'distance_km'].median()

def clean_cluster(x):
    table = {
        "andheri": "Andheri", "andheri w": "Andheri",
        "powai": "Powai", "thane": "Thane",
        "koramangala": "Koramangala", "kormangala": "Koramangala",
        "whitefield": "Whitefield", "white field": "Whitefield",
        "hsr": "HSR Layout", "hsr layout": "HSR Layout",
    }
    return table[x.strip().lower()]

def clean_category(x):
    return x.strip().lower().replace(" and ", " & ").title()

df['cluster'] = df['cluster'].map(clean_cluster)
df['category'] = df['category'].map(clean_category)
df.loc[df['delivery_min'] > 90, 'delivery_min'] = median_valid_delivery
df.loc[df['distance_km'] > 10, 'distance_km'] = median_valid_distance
df = df.dropna(subset=['delivery_min'])

df['order_date'] = pd.to_datetime(df['order_ts']).dt.normalize()
df['order_hour'] = df['order_ts'].map(lambda ts: int(ts[11:13]))

def get_band(hour):
    if 6 <= hour <= 10:
        return "Morning"
    elif 11 <= hour <= 14:
        return "Lunch"
    elif 15 <= hour <= 18:
        return "Afternoon"
    else:
        return "Evening"

df['band'] = df['order_hour'].map(get_band)
df['on_time'] = (df['delivery_min'] <= 10).astype(int)
df['fruits_veg'] = (df['category'] == "Fruits & Vegetables").astype(int)
df['evening_peak'] = (df['band'] == "Evening").astype(int)
df['late'] = 1 - df['on_time']

def make_table(group_cols):
    table = df.groupby(group_cols).agg(
        orders=('order_id', 'count'),
        on_time_pct=('on_time', lambda s: s.mean() * 100),
        mean_delivery_min=('delivery_min', 'mean'),
        median_delivery_min=('delivery_min', 'median'),
    ).reset_index()
    return table.sort_values('on_time_pct')

def save_table(table, name):
    table.to_csv(f"outputs/tables/{name}.csv", index=False)
    print(name)
    print(table.to_string(index=False))
    print()

by_city = make_table(['city'])
by_cluster = make_table(['city', 'cluster'])
by_band = make_table(['band'])
by_category = make_table(['category'])
by_city_band = make_table(['city', 'band'])
by_cluster_band = make_table(['city', 'cluster', 'band'])
by_cluster_category = make_table(['city', 'cluster', 'category'])
by_store = make_table(['city', 'cluster', 'store_id'])

daily = df.groupby(['order_date', 'city']).agg(
    orders=('order_id', 'count'),
    on_time_pct=('on_time', lambda s: s.mean() * 100),
    mean_delivery_min=('delivery_min', 'mean'),
).reset_index().sort_values(['order_date', 'city'])

for table, name in [
    (by_city, "by_city"), (by_cluster, "by_cluster"),
    (by_band, "by_band"), (by_category, "by_category"),
    (by_city_band, "by_city_band"), (by_cluster_band, "by_cluster_band"),
    (by_cluster_category, "by_cluster_category"), (by_store, "by_store"),
    (daily, "daily_trend"),
]:
    save_table(table, name)

def pct(mask):
    return float(df.loc[mask, 'on_time'].mean() * 100)

def count(mask):
    return int(mask.sum())

worst = by_cluster.iloc[0]
best = by_cluster.iloc[-1]
dates = sorted(df['order_date'].unique())
first_week = df['order_date'].isin(dates[:7])
last_week = df['order_date'].isin(dates[-7:])

results = [
    ("overall_on_time_pct", pct(df['order_id'].notna())),
    ("worst_cluster", worst['cluster']),
    ("worst_cluster_on_time_pct", float(worst['on_time_pct'])),
    ("best_cluster", best['cluster']),
    ("best_cluster_on_time_pct", float(best['on_time_pct'])),
    ("cluster_gap_pp", float(best['on_time_pct'] - worst['on_time_pct'])),
    ("morning_on_time_pct", pct(df['band'] == "Morning")),
    ("lunch_on_time_pct", pct(df['band'] == "Lunch")),
    ("afternoon_on_time_pct", pct(df['band'] == "Afternoon")),
    ("evening_on_time_pct", pct(df['band'] == "Evening")),
    ("andheri_evening_on_time_pct", pct((df['cluster'] == "Andheri") & (df['band'] == "Evening"))),
    ("andheri_evening_orders", count((df['cluster'] == "Andheri") & (df['band'] == "Evening"))),
    ("koramangala_evening_on_time_pct", pct((df['cluster'] == "Koramangala") & (df['band'] == "Evening"))),
    ("whitefield_lunch_on_time_pct", pct((df['cluster'] == "Whitefield") & (df['band'] == "Lunch"))),
    ("fruits_veg_on_time_pct", pct(df['fruits_veg'] == 1)),
    ("non_fruits_veg_on_time_pct", pct(df['fruits_veg'] == 0)),
    ("corr_riders_on_time", float(df['riders_per_open_order'].corr(df['on_time']))),
    ("corr_items_delivery", float(df['items'].corr(df['delivery_min']))),
    ("corr_distance_delivery", float(df['distance_km'].corr(df['delivery_min']))),
    ("first_week_on_time_pct", pct(first_week)),
    ("last_week_on_time_pct", pct(last_week)),
    ("andheri_evening_first_week_pct", pct(first_week & (df['cluster'] == "Andheri") & (df['band'] == "Evening"))),
    ("andheri_evening_last_week_pct", pct(last_week & (df['cluster'] == "Andheri") & (df['band'] == "Evening"))),
]

with open("outputs/part_b_results.txt", "w") as f:
    for key, value in results:
        if isinstance(value, str):
            f.write(f"{key} = {value}\n")
        else:
            f.write(f"{key} = {fmt(value)}\n")

print("Part B done")

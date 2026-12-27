import sys
sys.path.insert(0, ".")
import os
import pandas as pd
from helpers import load_csv, drop_exact_duplicates, count_distinct, fmt

os.makedirs("outputs", exist_ok=True)

df = load_csv("data/orders_raw.csv")
raw_rows = len(df)

with open("outputs/fingerprint.txt", "w") as f:
    f.write(f"orders_raw.csv rows = {raw_rows}\n")
    f.write(f"sum of items = {int(df['items'].sum())}\n")
    f.write(f"sum of store_id = {int(df['store_id'].sum())}\n")

df = drop_exact_duplicates(df)
rows_after_dedupe = len(df)
duplicate_rows = raw_rows - rows_after_dedupe

blank_delivery_min = int(df['delivery_min'].isna().sum())
impossible_delivery = int((df['delivery_min'] > 90).sum())
impossible_distance = int((df['distance_km'] > 10).sum())
distinct_cluster_spellings_before = count_distinct(df['cluster'])
distinct_category_spellings_before = count_distinct(df['category'])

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
distinct_cluster_after = count_distinct(df['cluster'])
distinct_category_after = count_distinct(df['category'])

df.loc[df['delivery_min'] > 90, 'delivery_min'] = median_valid_delivery
df.loc[df['distance_km'] > 10, 'distance_km'] = median_valid_distance

df = df.dropna(subset=['delivery_min'])
rows_clean = len(df)

df['order_date'] = pd.to_datetime(df['order_ts']).dt.normalize()

def get_hour(ts):
    return int(ts[11:13])

df['order_hour'] = df['order_ts'].map(get_hour)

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
df['on_time_strict'] = (df['delivery_min'] < 10).astype(int)
df['fruits_veg'] = (df['category'] == "Fruits & Vegetables").astype(int)
df['evening_peak'] = (df['band'] == "Evening").astype(int)

results = [
    ("raw_rows", raw_rows),
    ("duplicate_rows", duplicate_rows),
    ("rows_after_dedupe", rows_after_dedupe),
    ("blank_delivery_min", blank_delivery_min),
    ("impossible_delivery", impossible_delivery),
    ("impossible_distance", impossible_distance),
    ("distinct_cluster_spellings_before", distinct_cluster_spellings_before),
    ("distinct_category_spellings_before", distinct_category_spellings_before),
    ("distinct_cluster_after", distinct_cluster_after),
    ("distinct_category_after", distinct_category_after),
    ("median_valid_delivery", float(median_valid_delivery)),
    ("median_valid_distance", float(median_valid_distance)),
    ("rows_clean", rows_clean),
    ("distinct_order_dates", count_distinct(df['order_date'])),
    ("orders_mumbai", int((df['city'] == "Mumbai").sum())),
    ("orders_bengaluru", int((df['city'] == "Bengaluru").sum())),
    ("on_time_pct", float(df['on_time'].mean() * 100)),
    ("on_time_pct_strict", float(df['on_time_strict'].mean() * 100)),
    ("mean_delivery_min", float(df['delivery_min'].mean())),
    ("median_delivery_min", float(df['delivery_min'].median())),
    ("fruits_veg_orders", int(df['fruits_veg'].sum())),
    ("evening_peak_orders", int(df['evening_peak'].sum())),
]

with open("outputs/part_a_results.txt", "w") as f:
    for key, value in results:
        f.write(f"{key} = {fmt(value)}\n")

print("Part A done:", rows_clean, "clean rows")

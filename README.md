# Blinkit Delivery SLA Diagnostic

## Question
Blinkit promises delivery in 10 minutes. Where, when, and why is that promise breaking?

## Data
Synthetic order-level data generated with `generate_data.py` (seed 4040): 9,060 raw rows across 12 dark stores in 6 clusters in Mumbai and Bengaluru over 28 days. The raw data contains realistic defects: exact duplicates, blank delivery times, impossible values, and inconsistent cluster/category spellings.

Fingerprint check: 9,060 rows, sum of items = 37,016, sum of store_id = 59,229.

## Cleaning (Part A)
- Removed 60 exact duplicate rows
- Found 266 blank delivery times, 31 impossible delivery times (>90 min), 51 impossible distances (>10 km)
- Standardised 17 cluster spellings to 6 and 8 category spellings to 5
- Replaced impossible values with the valid median, dropped blank delivery times
- Final clean data: 8,734 orders, Mumbai 4,349 and Bengaluru 4,385

## Key Findings (Part B)
- Overall on-time (within 10 minutes): **77.90%**
- Worst cluster: **Andheri, 64.94%**; best: Thane, 83.77%
- Morning on-time is 91.22%, but Evening falls to **54.23%**
- **Andheri in the Evening is only 8.26% on-time** (472 orders), and it is getting worse: 16.24% in the first week to 0.86% in the last week
- Koramangala Evening: 33.65%; Whitefield Lunch: 61.94%
- Fruits & Vegetables: 62.82% on-time vs 82.07% for other categories

![On-time by cluster](outputs/charts/cluster_on_time.png)
![Cluster by time band](outputs/charts/cluster_band_heatmap.png)
![On-time by time band](outputs/charts/band_on_time.png)
![Daily trend](outputs/charts/daily_trend.png)
![On-time by category](outputs/charts/category_on_time.png)

## Statistical Tests (Part C)
- Evening mean delivery 10.49 min vs Morning 7.75 min (t = 41.04, p < 0.001)
- Andheri Evening mean 13.64 min vs 8.46 min for all other orders (t = 55.86, p < 0.001)
- Cluster and lateness are associated (chi-square = 291.14, p < 0.001)
- Delivery time differs by cluster (ANOVA F = 102.07, p < 0.001)
- Regression R-squared = 0.72. Evening peak adds 2.71 minutes, Fruits & Vegetables adds 1.59 minutes, each extra km adds 2.08 minutes, each extra item adds 0.34 minutes

## Recommendations
1. Add rider capacity in Andheri for the 7-10 pm peak first; this is the single biggest SLA leak and it is worsening week by week.
2. Add evening capacity in Koramangala and lunch capacity in Whitefield.
3. Speed up Fruits & Vegetables picking, for example a separate picking zone or pre-packed bags.
4. Show a realistic delivery promise in Andheri evenings instead of 10 minutes until capacity is fixed.

## How to Run
pip install -r requirements.txt
python3 generate_data.py
python3 code/part_a.py
python3 code/part_b.py
python3 code/part_c.py
python3 code/make_charts.py

## Limitations
This is synthetic data created for practice, so the numbers show the method, not Blinkit's real performance.

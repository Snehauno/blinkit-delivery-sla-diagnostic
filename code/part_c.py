import sys
sys.path.insert(0, ".")
import os
import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
from helpers import fmt

exec(open("code/part_b.py").read())

os.makedirs("outputs", exist_ok=True)

evening = df.loc[df['band'] == "Evening", 'delivery_min']
morning = df.loc[df['band'] == "Morning", 'delivery_min']
t_stat, t_p = stats.ttest_ind(evening, morning, equal_var=False)

andheri_evening = df.loc[(df['cluster'] == "Andheri") & (df['band'] == "Evening"), 'delivery_min']
rest = df.loc[~((df['cluster'] == "Andheri") & (df['band'] == "Evening")), 'delivery_min']
t2_stat, t2_p = stats.ttest_ind(andheri_evening, rest, equal_var=False)

table = pd.crosstab(df['cluster'], df['late'])
chi2, chi_p, dof, expected = stats.chi2_contingency(table)

groups = [g['delivery_min'].values for name, g in df.groupby('cluster')]
f_stat, f_p = stats.f_oneway(*groups)

model = smf.ols(
    "delivery_min ~ items + distance_km + riders_per_open_order + fruits_veg + evening_peak + C(cluster)",
    data=df
).fit()
print(model.summary())

results = [
    ("evening_mean_delivery", float(evening.mean())),
    ("morning_mean_delivery", float(morning.mean())),
    ("evening_vs_morning_diff", float(evening.mean() - morning.mean())),
    ("t_stat_evening_morning", float(t_stat)),
    ("p_value_evening_morning", float(t_p)),
    ("andheri_evening_mean_delivery", float(andheri_evening.mean())),
    ("rest_mean_delivery", float(rest.mean())),
    ("t_stat_andheri_evening", float(t2_stat)),
    ("p_value_andheri_evening", float(t2_p)),
    ("chi2_cluster_late", float(chi2)),
    ("chi2_p_value", float(chi_p)),
    ("anova_f_cluster", float(f_stat)),
    ("anova_p_value", float(f_p)),
    ("regression_r_squared", float(model.rsquared)),
    ("coef_items", float(model.params['items'])),
    ("coef_distance_km", float(model.params['distance_km'])),
    ("coef_riders", float(model.params['riders_per_open_order'])),
    ("coef_fruits_veg", float(model.params['fruits_veg'])),
    ("coef_evening_peak", float(model.params['evening_peak'])),
]

with open("outputs/part_c_results.txt", "w") as f:
    for key, value in results:
        f.write(f"{key} = {fmt(value)}\n")

print("Part C done")

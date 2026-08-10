"""
03_stats_analysis.py

Statistical hypothesis testing on HR attrition drivers — deliberately
uses a different toolkit than the churn project (chi-square tests,
t-tests, one-way ANOVA, correlation heatmap) rather than a classification
model, to demonstrate a different analytical approach.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

sns.set_theme(style="whitegrid")

DATA_PATH = "/home/claude/hr-attrition-project/data/hr_employee_data.csv"
FIG_DIR = "/home/claude/hr-attrition-project/outputs/figures"
OUT_DIR = "/home/claude/hr-attrition-project/outputs"

df = pd.read_csv(DATA_PATH)
df["attrition_flag"] = (df["attrition"] == "Yes").astype(int)

results = []

# ---------------------------------------------------------------
# 1. Chi-square test: overtime vs attrition (categorical vs categorical)
# ---------------------------------------------------------------
contingency = pd.crosstab(df["overtime"], df["attrition"])
chi2, p_chi, dof, expected = stats.chi2_contingency(contingency)
results.append(("Chi-square: Overtime vs Attrition", chi2, p_chi))

# ---------------------------------------------------------------
# 2. Chi-square test: department vs attrition
# ---------------------------------------------------------------
contingency2 = pd.crosstab(df["department"], df["attrition"])
chi2_d, p_chi_d, dof_d, expected_d = stats.chi2_contingency(contingency2)
results.append(("Chi-square: Department vs Attrition", chi2_d, p_chi_d))

# ---------------------------------------------------------------
# 3. Independent t-test: monthly income (attrited vs retained)
# ---------------------------------------------------------------
income_left = df.loc[df["attrition"] == "Yes", "monthly_income"]
income_stayed = df.loc[df["attrition"] == "No", "monthly_income"]
t_income, p_income = stats.ttest_ind(income_left, income_stayed, equal_var=False)
results.append(("t-test: Monthly Income (Left vs Stayed)", t_income, p_income))

# ---------------------------------------------------------------
# 4. Independent t-test: distance from home
# ---------------------------------------------------------------
dist_left = df.loc[df["attrition"] == "Yes", "distance_from_home_km"]
dist_stayed = df.loc[df["attrition"] == "No", "distance_from_home_km"]
t_dist, p_dist = stats.ttest_ind(dist_left, dist_stayed, equal_var=False)
results.append(("t-test: Distance From Home (Left vs Stayed)", t_dist, p_dist))

# ---------------------------------------------------------------
# 5. One-way ANOVA: monthly income across departments
# ---------------------------------------------------------------
groups = [df.loc[df["department"] == d, "monthly_income"] for d in df["department"].unique()]
f_stat, p_anova = stats.f_oneway(*groups)
results.append(("ANOVA: Monthly Income across Departments", f_stat, p_anova))

# ---------------------------------------------------------------
# Save stats summary
# ---------------------------------------------------------------
with open(f"{OUT_DIR}/statistical_test_results.txt", "w") as f:
    f.write("HR Attrition — Statistical Test Results\n")
    f.write("=" * 50 + "\n\n")
    for name, stat_val, p_val in results:
        sig = "SIGNIFICANT (p < 0.05)" if p_val < 0.05 else "not significant (p >= 0.05)"
        f.write(f"{name}\n")
        f.write(f"  statistic = {stat_val:.4f}, p-value = {p_val:.6f}  -> {sig}\n\n")

print("Statistical tests complete. Results:")
for name, stat_val, p_val in results:
    sig = "SIGNIFICANT" if p_val < 0.05 else "not significant"
    print(f"  {name}: p={p_val:.4f} ({sig})")

# ---------------------------------------------------------------
# Charts
# ---------------------------------------------------------------

# Attrition rate by department
plt.figure(figsize=(7, 4))
rate = df.groupby("department")["attrition_flag"].mean().sort_values(ascending=False) * 100
sns.barplot(x=rate.index, y=rate.values, color="#4C6EF5")
plt.ylabel("Attrition rate (%)")
plt.xlabel("")
plt.title("Attrition Rate by Department")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/attrition_by_department.png", dpi=150)
plt.close()

# Attrition rate by overtime
plt.figure(figsize=(5, 4))
rate2 = df.groupby("overtime")["attrition_flag"].mean() * 100
sns.barplot(x=rate2.index, y=rate2.values, color="#F76707")
plt.ylabel("Attrition rate (%)")
plt.xlabel("Overtime")
plt.title("Attrition Rate by Overtime Status")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/attrition_by_overtime.png", dpi=150)
plt.close()

# Income distribution: left vs stayed
plt.figure(figsize=(6, 4))
sns.kdeplot(income_left, fill=True, label="Left", color="#F76707")
sns.kdeplot(income_stayed, fill=True, label="Stayed", color="#4C6EF5")
plt.xlabel("Monthly Income")
plt.title("Income Distribution: Left vs Stayed")
plt.legend()
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/income_distribution.png", dpi=150)
plt.close()

# Correlation heatmap of numeric drivers
numeric_cols = [
    "age", "years_at_company", "monthly_income", "percent_salary_hike",
    "distance_from_home_km", "job_satisfaction", "environment_satisfaction",
    "work_life_balance", "training_times_last_year", "num_companies_worked",
    "years_since_last_promotion", "attrition_flag"
]
corr = df[numeric_cols].corr()
plt.figure(figsize=(9, 7))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, annot_kws={"size": 7})
plt.title("Correlation Heatmap — Numeric Attrition Drivers")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/correlation_heatmap.png", dpi=150)
plt.close()

print("\nCharts saved to outputs/figures/")

# ---------------------------------------------------------------
# Export a scored/flagged dataset for Tableau
# ---------------------------------------------------------------
df["flight_risk_flag"] = (
    (df["overtime"] == "Yes").astype(int)
    + (df["job_satisfaction"] <= 2).astype(int)
    + (df["work_life_balance"] <= 2).astype(int)
    + (df["years_since_last_promotion"] >= 5).astype(int)
)
df["flight_risk_level"] = pd.cut(
    df["flight_risk_flag"], bins=[-1, 0, 1, 4], labels=["Low", "Medium", "High"]
)
df.to_csv(f"{OUT_DIR}/hr_scored_for_dashboard.csv", index=False)
print("Scored dataset for Tableau saved to outputs/hr_scored_for_dashboard.csv")

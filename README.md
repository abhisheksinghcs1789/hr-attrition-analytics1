# HR Attrition & Workforce Analytics

**Business question:** Which employees are at risk of leaving, what actually drives attrition (statistically, not just anecdotally), and who should HR prioritize for retention conversations right now?

**Tools:** SQL (SQLite) · Excel (formulas + pivot-style summary) · Python (statistical testing) · Tableau

---

## Project overview

This project analyzes a simulated 1,500-employee workforce using **four different analytical approaches** on purpose, so each tool demonstrates a different skill:

1. **SQL** — window functions (`RANK`, `DENSE_RANK`), CTEs, and a correlated subquery
2. **Excel** — live `COUNTIFS` / `SUMIFS` / `AVERAGEIFS` formulas (not hardcoded numbers) with conditional formatting
3. **Python** — statistical hypothesis testing (chi-square, t-tests, one-way ANOVA) rather than a black-box ML model, to show *why* a driver matters, not just that it predicts
4. **Tableau** — an interactive dashboard for HR stakeholders

> **Note on data:** `data/hr_employee_data.csv` is synthetically generated with business-driven rules (overtime, low satisfaction, short tenure, long commute, and stalled promotions all raise attrition probability, plus random noise) — the same approach used by realistic HR analytics datasets like IBM's public one. This keeps the project fully reproducible.

---

## Repository structure

```
hr-attrition-project/
├── data/
│   └── hr_employee_data.csv              # 1,500-row synthetic employee dataset
├── sql/
│   └── hr_attrition_queries.sql          # 10 queries using CTEs, RANK, correlated subqueries
├── excel/
│   └── hr_attrition_workbook.xlsx        # Raw Data + Summary (formulas) + Dashboard sheets
├── scripts/
│   ├── 01_generate_data.py
│   ├── 02_sql_analysis.py
│   ├── 03_stats_analysis.py              # chi-square, t-tests, ANOVA, correlation heatmap
│   └── 04_build_excel_workbook.py
├── outputs/
│   ├── figures/                          # attrition-by-department, overtime, income dist, correlation heatmap
│   ├── sql_query_XX_result.csv
│   ├── statistical_test_results.txt
│   └── hr_scored_for_dashboard.csv       # + flight_risk_flag / flight_risk_level, ready for Tableau
├── dashboard/
│   └── dashboard_build_guide.md
└── README.md
```

---

## 1. SQL analysis

10 queries answering real HR questions — attrition rate by department (ranked with `RANK()`), attrition by job role, tenure-band attrition, a correlated subquery finding underpaid-but-retained employees, and a promotion-overdue flight-risk list.

```bash
python scripts/02_sql_analysis.py
```

## 2. Excel workbook

`excel/hr_attrition_workbook.xlsx` has three sheets:
- **Raw Data** — all 1,500 records
- **Summary** — department headcount, attrition count/rate, avg income and tenure — every number is a live `COUNTIF`/`COUNTIFS`/`AVERAGEIF` formula referencing Raw Data, with a color-scale conditional format on attrition rate
- **Dashboard** — six headline KPIs, all formula-driven

Open it and change any value in Raw Data — the Summary and Dashboard sheets recalculate automatically.

## 3. Python statistical analysis

```bash
python scripts/03_stats_analysis.py
```

**Key findings** (full results in `outputs/statistical_test_results.txt`):

| Test | Result |
|---|---|
| Overtime vs. Attrition (chi-square) | **Significant** (p < 0.001) — overtime is a real driver |
| Department vs. Attrition (chi-square) | Not significant (p = 0.63) — attrition isn't a "department problem" |
| Monthly Income, Left vs. Stayed (t-test) | **Significant** (p = 0.003) — people who leave earn less on average |
| Distance From Home, Left vs. Stayed (t-test) | **Significant** (p < 0.001) — longer commutes correlate with leaving |
| Monthly Income across Departments (ANOVA) | Not significant (p = 0.56) — pay isn't unevenly distributed by department |

This is the deliberate difference from the churn project: instead of a classification model's accuracy score, this project proves *statistical significance* — the kind of rigor that separates a real analyst from someone who just ran `.fit()`.

## 4. Tableau dashboard

`outputs/hr_scored_for_dashboard.csv` adds a rule-based `flight_risk_level` (Low/Medium/High) combining overtime, low satisfaction, poor work-life balance, and stalled promotions. See `dashboard/dashboard_build_guide.md` for exact build steps.

---

## How to reproduce

```bash
pip install pandas numpy scipy openpyxl matplotlib seaborn
python scripts/01_generate_data.py
python scripts/02_sql_analysis.py
python scripts/03_stats_analysis.py
python scripts/04_build_excel_workbook.py
```

---

## Author

**Abhishek Singh** — Data Analyst (SQL, Excel, Power BI, Python)
[LinkedIn](https://linkedin.com/in/abhishek-singh-403457331) · [GitHub](https://github.com/abhisheksinghcs1789)

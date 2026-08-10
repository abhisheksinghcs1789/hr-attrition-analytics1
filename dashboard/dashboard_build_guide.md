# Dashboard Build Guide — Tableau

Source file: `outputs/hr_scored_for_dashboard.csv`
(Original dataset + a rule-based `flight_risk_flag` and `flight_risk_level` — Low/Medium/High — added.)

## 1. Import
Connect → Text File → select `hr_scored_for_dashboard.csv`

## 2. Suggested visuals

| Visual | Fields | Purpose |
|---|---|---|
| KPI cards | Total employees, Overall attrition rate, Employees at High flight risk | Headline numbers |
| Bar chart | `department` vs. AVG(attrition_flag) | Which department leaks the most people |
| Bar chart | `overtime` vs. AVG(attrition_flag) | Single strongest driver, side by side |
| Box plot / histogram | `monthly_income` split by `attrition` | Shows the pay gap between who leaves and who stays |
| Heatmap / crosstab | `job_satisfaction` × `work_life_balance`, color = attrition rate | Combined risk zones |
| Table | Employees where `flight_risk_level = High`, sorted by `monthly_income` desc | Actionable retention target list for HR |

## 3. Steps for the department chart (same pattern as the churn project)
1. Drag `department` to **Columns**
2. Drag `attrition_flag` (create it first: right-click `attrition` → duplicate → or use a calculated field `IF [attrition] = "Yes" THEN 1 ELSE 0 END`) to **Rows**
3. Right-click the pill in Rows → **Measure → Average**
4. Format the axis as Percentage (right-click axis → Format Axis → Numbers → Percentage)

## 4. Suggested calculated fields

```
Attrition Flag: IF [attrition] = "Yes" THEN 1 ELSE 0 END
Attrition Rate: SUM([Attrition Flag]) / COUNT([employee_id])
```

## 5. Story to tell on the dashboard
1. **Headline**: "X% overall attrition — driven mainly by overtime and low job satisfaction, not department."
2. **Statistical backing**: overtime and monthly income both showed a statistically significant relationship with attrition (see `outputs/statistical_test_results.txt`) — department did not.
3. **Where to act**: the High flight-risk employee list (from the scored CSV) gives HR a concrete list to prioritize for retention conversations.

## 6. Publish
File → Save to Tableau Public As → publish → share the live link (same as the churn project).

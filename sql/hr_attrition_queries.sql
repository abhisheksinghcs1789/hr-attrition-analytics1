/* ==========================================================================
   HR Attrition & Workforce Analytics — SQL Analysis
   Table: employees  (loaded from data/hr_employee_data.csv)
   Dialect: ANSI SQL / SQLite compatible
   Note: deliberately uses a different function set than the churn project
   (CTEs, RANK/DENSE_RANK, CASE-based pivoting, correlated subqueries)
   ========================================================================== */

-- 1. Overall attrition rate
SELECT
    COUNT(*) AS total_employees,
    SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) AS attrited,
    ROUND(100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
FROM employees;

-- 2. Attrition rate by department, ranked highest to lowest (RANK/DENSE_RANK)
WITH dept_attrition AS (
    SELECT
        department,
        COUNT(*)                                                                    AS headcount,
        SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END)                          AS attrited,
        ROUND(100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
    FROM employees
    GROUP BY department
)
SELECT
    *,
    RANK() OVER (ORDER BY attrition_rate_pct DESC) AS risk_rank
FROM dept_attrition
ORDER BY risk_rank;

-- 3. Attrition by job role within each department (CASE-based pivot of counts)
SELECT
    department,
    job_role,
    COUNT(*)                                                                     AS headcount,
    SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END)                           AS attrited,
    ROUND(100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY department, job_role
HAVING COUNT(*) >= 10
ORDER BY attrition_rate_pct DESC;

-- 4. Overtime vs. attrition (single strongest driver check)
SELECT
    overtime,
    COUNT(*)                                                                     AS headcount,
    ROUND(100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY overtime;

-- 5. Attrition by tenure band (CASE-based bucketing)
SELECT
    CASE
        WHEN years_at_company <= 1  THEN '0-1 yr'
        WHEN years_at_company <= 3  THEN '2-3 yrs'
        WHEN years_at_company <= 6  THEN '4-6 yrs'
        WHEN years_at_company <= 10 THEN '7-10 yrs'
        ELSE '10+ yrs'
    END AS tenure_band,
    COUNT(*)                                                                     AS headcount,
    ROUND(100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY tenure_band
ORDER BY MIN(years_at_company);

-- 6. Salary comparison: attrited vs. retained employees, by department
SELECT
    department,
    ROUND(AVG(CASE WHEN attrition = 'Yes' THEN monthly_income END), 0) AS avg_income_left,
    ROUND(AVG(CASE WHEN attrition = 'No'  THEN monthly_income END), 0) AS avg_income_stayed
FROM employees
GROUP BY department;

-- 7. Employees below department-average salary who are still with the company
--    (correlated subquery — a different SQL technique from the churn project)
SELECT
    e.employee_id, e.department, e.job_role, e.monthly_income, e.years_at_company
FROM employees e
WHERE e.attrition = 'No'
  AND e.monthly_income < (
        SELECT AVG(e2.monthly_income)
        FROM employees e2
        WHERE e2.department = e.department
      )
ORDER BY e.department, e.monthly_income ASC;

-- 8. Job satisfaction + work-life balance combined risk score
SELECT
    job_satisfaction,
    work_life_balance,
    COUNT(*)                                                                     AS headcount,
    ROUND(100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
FROM employees
GROUP BY job_satisfaction, work_life_balance
ORDER BY attrition_rate_pct DESC;

-- 9. Employees overdue for promotion (5+ years since last promotion) who are flight risks
SELECT
    employee_id, department, job_role, years_since_last_promotion,
    job_satisfaction, monthly_income, attrition
FROM employees
WHERE years_since_last_promotion >= 5
ORDER BY years_since_last_promotion DESC, job_satisfaction ASC;

-- 10. Department headcount vs. attrition rate, with a DENSE_RANK on headcount size
WITH dept_summary AS (
    SELECT
        department,
        COUNT(*) AS headcount,
        ROUND(100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_rate_pct
    FROM employees
    GROUP BY department
)
SELECT
    *,
    DENSE_RANK() OVER (ORDER BY headcount DESC) AS size_rank
FROM dept_summary
ORDER BY size_rank;

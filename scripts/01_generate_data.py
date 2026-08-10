"""
01_generate_data.py

Generates a business-realistic synthetic HR employee dataset for the
HR Attrition & Workforce Analytics project. Attrition is driven by
business rules (overtime, satisfaction, tenure, salary hike, distance
from home) plus noise, so realistic patterns exist for SQL, Excel,
Python, and Tableau analysis downstream.
"""

import numpy as np
import pandas as pd

np.random.seed(7)
N = 1500

employee_id = [f"EMP{2000+i}" for i in range(N)]

departments = np.random.choice(
    ["Sales", "R&D", "HR", "Operations", "Finance"],
    size=N, p=[0.28, 0.32, 0.08, 0.20, 0.12]
)

job_role = []
for d in departments:
    if d == "Sales":
        job_role.append(np.random.choice(["Sales Executive", "Sales Manager", "Account Manager"], p=[0.6, 0.15, 0.25]))
    elif d == "R&D":
        job_role.append(np.random.choice(["Research Scientist", "Data Analyst", "R&D Manager"], p=[0.55, 0.30, 0.15]))
    elif d == "HR":
        job_role.append(np.random.choice(["HR Executive", "HR Manager"], p=[0.75, 0.25]))
    elif d == "Operations":
        job_role.append(np.random.choice(["Ops Executive", "Ops Manager", "Logistics Coordinator"], p=[0.5, 0.2, 0.3]))
    else:
        job_role.append(np.random.choice(["Financial Analyst", "Finance Manager"], p=[0.7, 0.3]))
job_role = np.array(job_role)

age = np.random.randint(21, 59, size=N)
gender = np.random.choice(["Male", "Female"], size=N, p=[0.6, 0.4])
marital_status = np.random.choice(["Single", "Married", "Divorced"], size=N, p=[0.32, 0.55, 0.13])

years_at_company = np.clip((age - 21) * np.random.uniform(0.05, 0.5, size=N), 0, 25).round().astype(int)
years_at_company = np.maximum(years_at_company, 0)

monthly_income = np.round(np.random.normal(55000, 22000, size=N).clip(15000, 180000), -2)

overtime = np.random.choice(["Yes", "No"], size=N, p=[0.30, 0.70])
distance_from_home_km = np.random.randint(1, 40, size=N)

job_satisfaction = np.random.randint(1, 5, size=N)          # 1-4 scale
env_satisfaction = np.random.randint(1, 5, size=N)          # 1-4 scale
work_life_balance = np.random.randint(1, 5, size=N)         # 1-4 scale
performance_rating = np.random.choice([3, 4], size=N, p=[0.85, 0.15])  # 1-4 scale, most are "meets expectations"

training_times_last_year = np.random.randint(0, 6, size=N)
percent_salary_hike = np.random.randint(11, 25, size=N)
num_companies_worked = np.random.randint(0, 8, size=N)
promotion_last_years = np.random.randint(0, 8, size=N)

business_travel = np.random.choice(
    ["Travel_Rarely", "Travel_Frequently", "Non-Travel"], size=N, p=[0.6, 0.22, 0.18]
)

# ---- business-driven attrition probability ----
attr_prob = np.full(N, 0.06)

attr_prob += np.where(overtime == "Yes", 0.18, 0.0)
attr_prob += np.where(job_satisfaction == 1, 0.20, 0.0)
attr_prob += np.where(job_satisfaction == 2, 0.08, 0.0)
attr_prob -= np.where(job_satisfaction == 4, 0.05, 0.0)

attr_prob += np.where(work_life_balance == 1, 0.15, 0.0)
attr_prob -= np.where(work_life_balance == 4, 0.05, 0.0)

attr_prob += (years_at_company <= 1) * 0.15
attr_prob -= (years_at_company >= 10) * 0.08

attr_prob += (distance_from_home_km > 25) * 0.08
attr_prob += (monthly_income < 30000) * 0.10
attr_prob += (promotion_last_years >= 5) * 0.07
attr_prob += np.where(business_travel == "Travel_Frequently", 0.06, 0.0)
attr_prob += (num_companies_worked >= 5) * 0.05

attr_prob = np.clip(attr_prob + np.random.normal(0, 0.05, size=N), 0.02, 0.9)
attrition = (np.random.uniform(0, 1, size=N) < attr_prob).astype(int)
attrition_label = np.where(attrition == 1, "Yes", "No")

df = pd.DataFrame({
    "employee_id": employee_id,
    "age": age,
    "gender": gender,
    "marital_status": marital_status,
    "department": departments,
    "job_role": job_role,
    "business_travel": business_travel,
    "years_at_company": years_at_company,
    "monthly_income": monthly_income,
    "percent_salary_hike": percent_salary_hike,
    "overtime": overtime,
    "distance_from_home_km": distance_from_home_km,
    "job_satisfaction": job_satisfaction,
    "environment_satisfaction": env_satisfaction,
    "work_life_balance": work_life_balance,
    "performance_rating": performance_rating,
    "training_times_last_year": training_times_last_year,
    "num_companies_worked": num_companies_worked,
    "years_since_last_promotion": promotion_last_years,
    "attrition": attrition_label,
})

out_path = "/home/claude/hr-attrition-project/data/hr_employee_data.csv"
df.to_csv(out_path, index=False)

print(f"Generated {len(df)} rows -> {out_path}")
print(f"Overall attrition rate: {(df['attrition']=='Yes').mean():.2%}")

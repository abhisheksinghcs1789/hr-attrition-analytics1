"""
02_sql_analysis.py

Loads the HR dataset into SQLite and runs the business-analyst SQL
queries from sql/hr_attrition_queries.sql, saving each result as a CSV.
"""

import sqlite3
import pandas as pd
import re
import os

DATA_PATH = "/home/claude/hr-attrition-project/data/hr_employee_data.csv"
SQL_PATH = "/home/claude/hr-attrition-project/sql/hr_attrition_queries.sql"
OUT_DIR = "/home/claude/hr-attrition-project/outputs"
DB_PATH = "/home/claude/hr-attrition-project/data/hr.db"

os.makedirs(OUT_DIR, exist_ok=True)

df = pd.read_csv(DATA_PATH)
conn = sqlite3.connect(DB_PATH)
df.to_sql("employees", conn, if_exists="replace", index=False)

with open(SQL_PATH, "r") as f:
    raw = f.read()

raw = re.sub(r"/\*.*?\*/", "", raw, flags=re.DOTALL)
statements = [s.strip() for s in raw.split(";") if s.strip()]

print(f"Found {len(statements)} SQL queries.\n")

for i, stmt in enumerate(statements, start=1):
    result = pd.read_sql_query(stmt, conn)
    out_file = os.path.join(OUT_DIR, f"sql_query_{i:02d}_result.csv")
    result.to_csv(out_file, index=False)
    print(f"Query {i}: {len(result)} rows -> {out_file}")

conn.close()
print("\nSQL analysis complete.")

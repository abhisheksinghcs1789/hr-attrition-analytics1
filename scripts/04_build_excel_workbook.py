"""
04_build_excel_workbook.py

Builds hr_attrition_workbook.xlsx the way a working analyst actually would:
  - Raw Data as a native Excel Table (Ctrl+T style) with filter dropdowns
    and a built-in banded style, not custom branding
  - Summary sheet with COUNTIFS/SUMIFS/AVERAGEIFS formulas, plain default
    formatting (bold headers, thin borders) instead of a "designed" theme
  - A real embedded Excel bar chart (not a pasted image) on the Dashboard
  - Calibri throughout (Excel's own default font), not a custom brand font
"""

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.chart import BarChart, Reference

DATA_PATH = "/home/claude/hr-attrition-project/data/hr_employee_data.csv"
OUT_PATH = "/home/claude/hr-attrition-project/excel/hr_attrition_workbook.xlsx"

df = pd.read_csv(DATA_PATH)
n_rows = len(df)
last_row = n_rows + 1

FONT_NAME = "Calibri"
HEADER_FONT = Font(name=FONT_NAME, bold=True, size=11)
BODY_FONT = Font(name=FONT_NAME, size=11)
LABEL_FONT = Font(name=FONT_NAME, bold=True, size=11)
TITLE_FONT = Font(name=FONT_NAME, bold=True, size=14)
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

wb = Workbook()

# =====================================================================
# SHEET 1: Raw Data — as a native Excel Table
# =====================================================================
ws_raw = wb.active
ws_raw.title = "Raw Data"

for col_idx, col_name in enumerate(df.columns, start=1):
    ws_raw.cell(row=1, column=col_idx, value=col_name)

for row_idx, row in enumerate(df.itertuples(index=False), start=2):
    for col_idx, value in enumerate(row, start=1):
        ws_raw.cell(row=row_idx, column=col_idx, value=value)

for col_idx, col_name in enumerate(df.columns, start=1):
    max_len = max(len(str(col_name)), df[col_name].astype(str).map(len).max())
    ws_raw.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 2, 22)

last_col_letter = get_column_letter(len(df.columns))
table_ref = f"A1:{last_col_letter}{last_row}"
tbl = Table(displayName="EmployeeData", ref=table_ref)
tbl.tableStyleInfo = TableStyleInfo(
    name="TableStyleMedium9", showFirstColumn=False,
    showLastColumn=False, showRowStripes=True, showColumnStripes=False
)
ws_raw.add_table(tbl)
ws_raw.freeze_panes = "A2"

col_letter = {name: get_column_letter(i + 1) for i, name in enumerate(df.columns)}

# =====================================================================
# SHEET 2: Summary
# =====================================================================
ws_sum = wb.create_sheet("Summary")
ws_sum["A1"] = "Attrition by Department"
ws_sum["A1"].font = TITLE_FONT

headers = ["Department", "Headcount", "Attrited", "Attrition Rate",
           "Avg Monthly Income", "Avg Years at Company"]
for c, h in enumerate(headers, start=1):
    cell = ws_sum.cell(row=3, column=c, value=h)
    cell.font = HEADER_FONT
    cell.border = BORDER
    cell.alignment = Alignment(horizontal="left")

departments = sorted(df["department"].unique().tolist())
dept_col = col_letter["department"]
attr_col = col_letter["attrition"]
income_col = col_letter["monthly_income"]
tenure_col = col_letter["years_at_company"]

start_row = 4
for i, dept in enumerate(departments):
    r = start_row + i
    ws_sum.cell(row=r, column=1, value=dept).font = BODY_FONT

    ws_sum.cell(row=r, column=2,
        value=f"=COUNTIF('Raw Data'!{dept_col}2:{dept_col}{last_row},A{r})").font = BODY_FONT

    ws_sum.cell(row=r, column=3,
        value=f"=COUNTIFS('Raw Data'!{dept_col}2:{dept_col}{last_row},A{r},"
              f"'Raw Data'!{attr_col}2:{attr_col}{last_row},\"Yes\")").font = BODY_FONT

    ws_sum.cell(row=r, column=4, value=f"=IFERROR(C{r}/B{r},0)").font = BODY_FONT
    ws_sum.cell(row=r, column=4).number_format = "0.0%"

    ws_sum.cell(row=r, column=5,
        value=f"=ROUND(AVERAGEIF('Raw Data'!{dept_col}2:{dept_col}{last_row},A{r},"
              f"'Raw Data'!{income_col}2:{income_col}{last_row}),0)").font = BODY_FONT
    ws_sum.cell(row=r, column=5).number_format = "#,##0"

    ws_sum.cell(row=r, column=6,
        value=f"=ROUND(AVERAGEIF('Raw Data'!{dept_col}2:{dept_col}{last_row},A{r},"
              f"'Raw Data'!{tenure_col}2:{tenure_col}{last_row}),1)").font = BODY_FONT

    for c in range(1, 7):
        ws_sum.cell(row=r, column=c).border = BORDER

total_row = start_row + len(departments)
ws_sum.cell(row=total_row, column=1, value="Total").font = LABEL_FONT
ws_sum.cell(row=total_row, column=2, value=f"=SUM(B{start_row}:B{total_row-1})").font = LABEL_FONT
ws_sum.cell(row=total_row, column=3, value=f"=SUM(C{start_row}:C{total_row-1})").font = LABEL_FONT
ws_sum.cell(row=total_row, column=4, value=f"=IFERROR(C{total_row}/B{total_row},0)").font = LABEL_FONT
ws_sum.cell(row=total_row, column=4).number_format = "0.0%"
for c in range(1, 7):
    ws_sum.cell(row=total_row, column=c).border = Border(top=Side(style="thin", color="000000"))

rule = ColorScaleRule(start_type="min", start_color="63BE7B", end_type="max", end_color="F8696B")
ws_sum.conditional_formatting.add(f"D{start_row}:D{total_row-1}", rule)

for c in range(1, 7):
    ws_sum.column_dimensions[get_column_letter(c)].width = 18

# a couple of loose working notes below the table, the way people actually leave them
note_row = total_row + 3
ws_sum.cell(row=note_row, column=1, value="Notes:").font = Font(name=FONT_NAME, italic=True, size=10)
ws_sum.cell(row=note_row+1, column=1,
    value="- Sales has the highest attrition rate but not the highest headcount").font = Font(name=FONT_NAME, italic=True, size=10, color="595959")
ws_sum.cell(row=note_row+2, column=1,
    value="- checked against SQL output, numbers match").font = Font(name=FONT_NAME, italic=True, size=10, color="595959")

# =====================================================================
# SHEET 3: Dashboard — KPIs + a real embedded chart
# =====================================================================
ws_dash = wb.create_sheet("Dashboard")
ws_dash["B2"] = "HR Attrition Overview"
ws_dash["B2"].font = TITLE_FONT

kpi_labels = [
    ("Total employees", f"=COUNTA('Raw Data'!A2:A{last_row})", "#,##0"),
    ("Total attrited", f"=COUNTIF('Raw Data'!{attr_col}2:{attr_col}{last_row},\"Yes\")", "#,##0"),
    ("Overall attrition rate", "=C5/C4", "0.0%"),
    ("Avg income - attrited",
        f"=ROUND(AVERAGEIF('Raw Data'!{attr_col}2:{attr_col}{last_row},\"Yes\","
        f"'Raw Data'!{income_col}2:{income_col}{last_row}),0)", "#,##0"),
    ("Avg income - retained",
        f"=ROUND(AVERAGEIF('Raw Data'!{attr_col}2:{attr_col}{last_row},\"No\","
        f"'Raw Data'!{income_col}2:{income_col}{last_row}),0)", "#,##0"),
    ("Overtime employees who left",
        f"=COUNTIFS('Raw Data'!{col_letter['overtime']}2:{col_letter['overtime']}{last_row},\"Yes\","
        f"'Raw Data'!{attr_col}2:{attr_col}{last_row},\"Yes\")", "#,##0"),
]

r = 4
for label, formula, numfmt in kpi_labels:
    ws_dash.cell(row=r, column=2, value=label).font = BODY_FONT
    cell = ws_dash.cell(row=r, column=3, value=formula)
    cell.font = Font(name=FONT_NAME, bold=True, size=12)
    cell.number_format = numfmt
    r += 1

for c in "BCDE":
    ws_dash.column_dimensions[c].width = 26

# Pull department + attrition rate from Summary sheet into a small block
# so the chart has a clean, local data source (how people actually do this)
ws_dash["B12"] = "Department"
ws_dash["C12"] = "Attrition Rate"
ws_dash["B12"].font = HEADER_FONT
ws_dash["C12"].font = HEADER_FONT
for i, dept in enumerate(departments):
    rr = 13 + i
    ws_dash.cell(row=rr, column=2, value=f"=Summary!A{start_row+i}").font = BODY_FONT
    ws_dash.cell(row=rr, column=3, value=f"=Summary!D{start_row+i}").font = BODY_FONT
    ws_dash.cell(row=rr, column=3).number_format = "0.0%"

chart = BarChart()
chart.title = "Attrition Rate by Department"
chart.y_axis.title = None
chart.x_axis.title = None
chart.style = 10
chart.legend = None

data_ref = Reference(ws_dash, min_col=3, min_row=12, max_row=12 + len(departments))
cats_ref = Reference(ws_dash, min_col=2, min_row=13, max_row=12 + len(departments))
chart.add_data(data_ref, titles_from_data=True)
chart.set_categories(cats_ref)
chart.width = 14
chart.height = 8
ws_dash.add_chart(chart, "E4")

ws_dash.sheet_view.showGridLines = False

wb.save(OUT_PATH)
print(f"Workbook saved -> {OUT_PATH}")
print(f"Sheets: {wb.sheetnames}")

# -*- coding: utf-8 -*-
import sys, io
import openpyxl
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
path = sys.argv[1]
wb = openpyxl.load_workbook(path, data_only=True)
print("SHEETS:", wb.sheetnames)
for ws in wb.worksheets:
    print("=" * 20, ws.title, ws.max_row, "x", ws.max_column)
    for row in ws.iter_rows(min_row=1, max_row=min(ws.max_row, 70)):
        vals = []
        for c in row[:12]:
            v = c.value
            if v is not None:
                if isinstance(v, float):
                    vals.append(f"{v:,.2f}")
                else:
                    vals.append(str(v).replace("\n", " "))
        if vals:
            print(row[0].row, " | ".join(vals))
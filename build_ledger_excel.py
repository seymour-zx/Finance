import json
from collections import defaultdict, OrderedDict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, NamedStyle
from openpyxl.utils import get_column_letter

rows = json.load(open("parsed_journal.json", encoding="utf-8"))

# ---------- styling ----------
HEAD_FILL = PatternFill("solid", fgColor="1F4E78")
HEAD_FONT = Font(color="FFFFFF", bold=True, size=11)
TITLE_FONT = Font(color="1F4E78", bold=True, size=14)
SUB_FONT = Font(color="404040", italic=True, size=9)
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
CENTER = Alignment(horizontal="center", vertical="center")
LEFT = Alignment(horizontal="left", vertical="center")
RIGHT = Alignment(horizontal="right", vertical="center")
NUMFMT = "#,##0.00"
DATEFMT = "yyyy-mm-dd"

wb = Workbook()

# ================= Sheet 1: 序时账 =================
ws = wb.active
ws.title = "序时账"
headers = ["序号", "日期", "凭证号", "凭证类型", "科目编码", "科目名称", "摘要", "借方", "贷方", "来源页"]
# title
ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
ws.cell(1, 1, "GY SOLAR (THAILAND) CO., LTD.  —  序时账（日记账）Journal Listing")
ws.cell(1, 1).font = TITLE_FONT
ws.cell(1, 1).alignment = LEFT
ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(headers))
ws.cell(2, 1, "会计期间：2568（佛历）= 2025 年  |  币别：THB  |  借贷合计校验见“汇总校验”表")
ws.cell(2, 1).font = SUB_FONT
ws.cell(2, 1).alignment = LEFT

HROW = 3
for c, h in enumerate(headers, 1):
    cell = ws.cell(HROW, c, h)
    cell.fill = HEAD_FILL
    cell.font = HEAD_FONT
    cell.alignment = CENTER
    cell.border = BORDER

# data
r = HROW + 1
first_data_row = r
for i, row in enumerate(rows, 1):
    ws.cell(r, 1, i).alignment = CENTER
    dcell = ws.cell(r, 2, row["date"])
    dcell.number_format = DATEFMT
    dcell.alignment = CENTER
    ws.cell(r, 3, row["jv"]).alignment = CENTER
    ws.cell(r, 4, row["jvtype"]).alignment = CENTER
    ws.cell(r, 5, row["acct"]).alignment = CENTER
    ws.cell(r, 6, row["acct_name"]).alignment = LEFT
    ws.cell(r, 7, row["desc"]).alignment = LEFT
    dc = ws.cell(r, 8, row["debit"]); dc.number_format = NUMFMT; dc.alignment = RIGHT
    cc = ws.cell(r, 9, row["credit"]); cc.number_format = NUMFMT; cc.alignment = RIGHT
    ws.cell(r, 10, row["page"]).alignment = CENTER
    for c in range(1, len(headers) + 1):
        ws.cell(r, c).border = BORDER
    r += 1
last_data_row = r - 1

# total row
ws.cell(r, 7, "合计").alignment = RIGHT
td = ws.cell(r, 8, f"=SUM(H{first_data_row}:H{last_data_row})"); td.number_format = NUMFMT; td.font = Font(bold=True); td.alignment = RIGHT
tc = ws.cell(r, 9, f"=SUM(I{first_data_row}:I{last_data_row})"); tc.number_format = NUMFMT; tc.font = Font(bold=True); tc.alignment = RIGHT
for c in range(1, len(headers) + 1):
    ws.cell(r, c).border = BORDER

# widths
widths = [6, 12, 14, 9, 11, 34, 46, 16, 16, 8]
for c, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(c)].width = w
ws.freeze_panes = f"A{HROW+1}"
ws.auto_filter.ref = f"A{HROW}:{get_column_letter(len(headers))}{last_data_row}"

# ================= Sheet 2: 凭证类型汇总 =================
ws2 = wb.create_sheet("凭证类型汇总")
ws2.merge_cells("A1:D1")
ws2.cell(1, 1, "按凭证类型汇总").font = TITLE_FONT
t_head = ["凭证类型", "笔数(分录行)", "借方合计", "贷方合计"]
for c, h in enumerate(t_head, 1):
    cell = ws2.cell(3, c, h); cell.fill = HEAD_FILL; cell.font = HEAD_FONT; cell.alignment = CENTER; cell.border = BORDER

# distinct jv -> count lines
type_lines = defaultdict(int)
type_debit = defaultdict(float)
type_credit = defaultdict(float)
for row in rows:
    t = row["jvtype"]
    type_lines[t] += 1
    type_debit[t] += row["debit"]
    type_credit[t] += row["credit"]

rr = 4
DATA_SHEET = "序时账"
for t in sorted(type_lines):
    ws2.cell(rr, 1, t).alignment = CENTER
    ws2.cell(rr, 2, type_lines[t]).alignment = CENTER
    # live SUMIF over data sheet (cross-sheet => green font)
    f_d = f'=SUMIF(D{first_data_row}:D{last_data_row},A{rr},H{first_data_row}:H{last_data_row})'
    f_c = f'=SUMIF(D{first_data_row}:D{last_data_row},A{rr},I{first_data_row}:I{last_data_row})'
    cd = ws2.cell(rr, 3, f_d); cd.number_format = NUMFMT; cd.font = Font(color="006100"); cd.alignment = RIGHT
    cc = ws2.cell(rr, 4, f_c); cc.number_format = NUMFMT; cc.font = Font(color="006100"); cc.alignment = RIGHT
    for c in range(1, 5):
        ws2.cell(rr, c).border = BORDER
    rr += 1
# totals
ws2.cell(rr, 1, "合计").alignment = RIGHT; ws2.cell(rr, 1).font = Font(bold=True)
ws2.cell(rr, 2, f"=SUM(B4:B{rr-1})").alignment = CENTER; ws2.cell(rr, 2).font = Font(bold=True)
td = ws2.cell(rr, 3, f"=SUM(C4:C{rr-1})"); td.number_format = NUMFMT; td.font = Font(bold=True); td.alignment = RIGHT
tc = ws2.cell(rr, 4, f"=SUM(D4:D{rr-1})"); tc.number_format = NUMFMT; tc.font = Font(bold=True); tc.alignment = RIGHT
for c in range(1, 5):
    ws2.cell(rr, c).border = BORDER
for c, w in enumerate([12, 14, 20, 20], 1):
    ws2.column_dimensions[get_column_letter(c)].width = w

# ================= Sheet 3: 科目汇总 =================
ws3 = wb.create_sheet("科目汇总")
ws3.merge_cells("A1:E1")
ws3.cell(1, 1, "按科目编码汇总（借贷发生额）").font = TITLE_FONT
a_head = ["科目编码", "科目名称", "借方合计", "贷方合计", "借贷净额"]
for c, h in enumerate(a_head, 1):
    cell = ws3.cell(3, c, h); cell.fill = HEAD_FILL; cell.font = HEAD_FONT; cell.alignment = CENTER; cell.border = BORDER

acct_debit = OrderedDict()
acct_credit = OrderedDict()
acct_name = {}
order = []
for row in rows:
    a = row["acct"]
    if a not in acct_debit:
        acct_debit[a] = 0.0; acct_credit[a] = 0.0; order.append(a)
        acct_name[a] = row["acct_name"]
    acct_debit[a] += row["debit"]
    acct_credit[a] += row["credit"]

rr = 4
for a in order:
    ws3.cell(rr, 1, a).alignment = CENTER
    ws3.cell(rr, 2, acct_name[a]).alignment = LEFT
    fd = f'=SUMIF(E{first_data_row}:E{last_data_row},A{rr},H{first_data_row}:H{last_data_row})'
    fc = f'=SUMIF(E{first_data_row}:E{last_data_row},A{rr},I{first_data_row}:I{last_data_row})'
    cd = ws3.cell(rr, 3, fd); cd.number_format = NUMFMT; cd.font = Font(color="006100"); cd.alignment = RIGHT
    cc = ws3.cell(rr, 4, fc); cc.number_format = NUMFMT; cc.font = Font(color="006100"); cc.alignment = RIGHT
    cn = ws3.cell(rr, 5, f"=C{rr}-D{rr}"); cn.number_format = NUMFMT; cn.alignment = RIGHT
    for c in range(1, 6):
        ws3.cell(rr, c).border = BORDER
    rr += 1
ws3.cell(rr, 1, "合计").font = Font(bold=True); ws3.cell(rr, 1).alignment = RIGHT
for col, letter in [(3, "C"), (4, "D"), (5, "E")]:
    c = ws3.cell(rr, col, f"=SUM({letter}4:{letter}{rr-1})")
    c.number_format = NUMFMT; c.font = Font(bold=True); c.alignment = RIGHT
for c in range(1, 6):
    ws3.cell(rr, c).border = BORDER
for c, w in enumerate([12, 36, 20, 20, 18], 1):
    ws3.column_dimensions[get_column_letter(c)].width = w
ws3.freeze_panes = "A4"
ws3.auto_filter.ref = f"A3:E{rr-1}"

# ================= Sheet 4: 汇总校验 =================
ws4 = wb.create_sheet("汇总校验")
ws4.merge_cells("A1:C1")
ws4.cell(1, 1, "平衡校验 / 数据来源说明").font = TITLE_FONT
checks = [
    ("校验项", "数值", "说明"),
    ("总借方发生额", f"=SUM(序时账!H{first_data_row}:H{last_data_row})", "序时账借方合计"),
    ("总贷方发生额", f"=SUM(序时账!I{first_data_row}:I{last_data_row})", "序时账贷方合计"),
    ("借贷差额", "=B3-B4", "应为 0（凭证均平衡）"),
    ("分录行数", f"=COUNTA(序时账!A{first_data_row}:A{last_data_row})", "序时账明细行数"),
    ("凭证笔数", len(set(r["jv"] for r in rows)), "去重凭证号数量"),
    ("期间起始", rows[0]["date"], "首笔业务日期"),
    ("期间结束", rows[-1]["date"], "末笔业务日期"),
    ("数据来源", "2025 GY Journal.pdf", "原始 PDF：Journal Listing by Date"),
    ("公司主体", "GY SOLAR (THAILAND) CO., LTD.", "PDF 页眉公司名"),
]
for i, (a, b, c) in enumerate(checks, 3):
    if i == 3:
        for j, v in enumerate([a, b, c], 1):
            cell = ws4.cell(i, j, v); cell.fill = HEAD_FILL; cell.font = HEAD_FONT; cell.alignment = CENTER; cell.border = BORDER
        continue
    ca = ws4.cell(i, 1, a); ca.font = Font(bold=True); ca.border = BORDER; ca.alignment = LEFT
    cb = ws4.cell(i, 2, b)
    if isinstance(b, (int, float)):
        cb.number_format = NUMFMT
    cb.border = BORDER; cb.alignment = RIGHT if isinstance(b, (int, float)) else LEFT
    cc = ws4.cell(i, 3, c); cc.border = BORDER; cc.alignment = LEFT
    # color the formula cells green (cross-sheet refs)
    if isinstance(b, str) and b.startswith("="):
        cb.font = Font(color="006100")
for c, w in enumerate([22, 28, 34], 1):
    ws4.column_dimensions[get_column_letter(c)].width = w

# remark
note_row = 3 + len(checks) + 1
ws4.cell(note_row, 1, "说明：本表由 PDF 序时账逐行解析生成；日期按佛历2568转为公历2025；")
ws4.cell(note_row, 1).font = SUB_FONT
ws4.cell(note_row + 1, 1, "借方/贷方依据原表借贷列坐标判定；借贷合计相等，账证平衡。")
ws4.cell(note_row + 1, 1).font = SUB_FONT

OUT = "2025 GY Journal_序时账.xlsx"
wb.save(OUT)
print("SAVED:", OUT)
print("rows:", len(rows), "accounts:", len(order), "types:", len(type_lines))
print("debit total:", f"{sum(r['debit'] for r in rows):,.2f}")
print("credit total:", f"{sum(r['credit'] for r in rows):,.2f}")

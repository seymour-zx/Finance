# -*- coding: utf-8 -*-
"""以 2025 v2 账套为基底，生成 2026 空白明细副本（2025年终承接 + 三期间报表）"""
import datetime
from copy import copy
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

BASE = r"D:/Universal Space/Finance/04_财务账套/GY_泰国子公司财务账套_2025_v2_20261221.xlsx"
OUT = r"D:/Universal Space/Finance/04_财务账套/GY_泰国子公司财务账套_2026_v1_20261222.xlsx"

# 读取 2025 年终缓存值（来自 v2）
V25 = openpyxl.load_workbook(BASE, data_only=True)
wb = openpyxl.load_workbook(OUT, data_only=False)

FONT = "微软雅黑"
F_TITLE = Font(name=FONT, size=14, bold=True, color="1F3864")
F_SUB = Font(name=FONT, size=9, color="595959")
F_HEAD = Font(name=FONT, size=10, bold=True, color="FFFFFF")
F_BODY = Font(name=FONT, size=10)
F_BOLD = Font(name=FONT, size=10, bold=True)
F_SECT = Font(name=FONT, size=10, bold=True, color="1F3864")
FILL_HEAD = PatternFill("solid", fgColor="2F5597")
FILL_INPUT = PatternFill("solid", fgColor="FFF2CC")
FILL_SECT = PatternFill("solid", fgColor="E9EDF4")
FILL_TOTAL = PatternFill("solid", fgColor="D9E2F3")
FILL_OK = PatternFill("solid", fgColor="E2EFDA")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
MONEY = "#,##0.00;[Red](#,##0.00);\"-\""
PCT = "0.00%"
RATIO = "0.0000"
DATE = "yyyy-mm-dd"
AL_C = Alignment(horizontal="center", vertical="center", wrap_text=True)
AL_L = Alignment(horizontal="left", vertical="center", wrap_text=True)
AL_R = Alignment(horizontal="right", vertical="center")
CATS = ["现金", "应收", "存货", "固定资产", "应付", "借款", "销售收入",
        "其他收入", "销售成本", "销售费用", "管理费用", "财务费用", "销售折扣"]

# ------------------------------------------------------------------ 1. 序时账清空为 2026 录入区
j = wb["序时账"]
for r in range(4, 4002):
    for c in range(1, 15):
        j.cell(r, c).value = None
j["A1"] = "序时账（凭证分录流水）— 2026年度（空白录入区）"
j["A2"] = "主键=中国科目编码；2025年明细已由 2025_v2 账套完整承接为期初；浅黄行录入2026分录；M列选13类报表行项目；借贷须平衡"
dv = DataValidation(type="list", formula1='"' + ",".join(CATS) + '"', allow_blank=True)
wb["序时账"].add_data_validation(dv)
dv.add("M4:M4001")

# ------------------------------------------------------------------ 2. 科目余额表 F 列承接 2025 年终数
tb = wb["科目余额表"]
tb25 = V25["科目余额表"]
for r in range(4, 262):
    tb.cell(r, 6).value = tb25.cell(r, 9).value  # F = 原 I(2025期末)
tb["A1"] = "科目余额表（2026年度）— 泰国准则口径"
tb["A2"] = "期初余额F列=2025年终数承接（浅黄可调整）；本期借贷自动SUMIF引用本簿序时账(2026)；期末余额=F+G-H"

# ------------------------------------------------------------------ 3. 资产负债表：C列切 2026，D列=2025年终对比
bs = wb["资产负债表"]
bs25 = V25["资产负债表"]
BS_CONST = {"C6": "C6", "C7": "C7", "C8": "C8", "C11": "C11",
            "C17": "C17", "C18": "C18", "C23": "C23"}
for co, src in BS_CONST.items():
    old = bs[co].value
    v25 = bs25[src].value
    assert isinstance(old, str) and old.startswith("="), (co, old)
    # 替换公式开头的 2024 期初常量为 2025 年终数
    import re
    new = re.sub(r"^=?-?\d+\.\d+", lambda m: ("=" if m.group(0).startswith("=") else "") + ("-" if m.group(0).startswith("-") else "") + f"{v25:.2f}", old)
    assert new != old, (co, old)
    bs[co] = new
for co in ["D6", "D7", "D8", "D11", "D17", "D18", "D23"]:
    bs[co] = bs25[co.replace("D", "C")].value
bs["A1"] = "财务状况表（资产负债表） As of 31 December 2026"
bs["A2"] = "单位:泰铢(THB)｜C列=2026(2025年终承接+本簿序时账汇总)；浅黄D列=2025年终数对比"
bs["C3"] = "2026"
bs["D3"] = "2025(年终)"

# ------------------------------------------------------------------ 4. 利润表：C列切 2026，D列=2025审计对比
pl = wb["利润表"]
pl25 = V25["利润表"]
for co in ["D5", "D6", "D9", "D10", "D11", "D14", "D16"]:
    pl[co] = pl25[co.replace("D", "C")].value
pl["A1"] = "损益表（利润表） For the year ended 31 December 2026"
pl["A2"] = "单位:泰铢(THB)｜C列=2026序时账汇总(空表为0)；浅黄D列=2025审计数对比"
pl["C3"] = "2026"
pl["D3"] = "2025(审计)"

# ------------------------------------------------------------------ 5. 现金流量表公式无需改（C=2026期末 D=2025年终期初）
cf = wb["现金流量表"]
cf["A1"] = "现金流量表（间接法）— 2026年度"
cf["A2"] = "单位:泰铢(THB)｜TFRS for NPAEs不强制,应母公司需要编制；B20期初现金自动引用2025年终数"
cf["C3"] = "2026"
cf["A24"] = "现金流量表补充明细 — 2026年度（单位:THB；按本簿序时账取数）"

# ------------------------------------------------------------------ 6. 附注：C列切 2026，D列=2025年终对比
nt = wb["附注"]
nt25 = V25["附注"]
import re
for co in ["C8", "C11", "C31"]:
    old = nt[co].value
    v25 = (bs25["C7"].value if co == "C11" else nt25[co].value)
    new = re.sub(r"^=?-?\d+\.\d+", lambda m: ("=" if m.group(0).startswith("=") else "") + ("-" if m.group(0).startswith("-") else "") + f"{v25:.2f}", old)
    assert new != old, (co, old)
    nt[co] = new
nt["C24"] = "=现金流量表!C32"  # 本年折旧费用联动2026折旧明细
for r in range(4, 44):
    co = f"D{r}"
    if isinstance(nt[co].value, (int, float)):
        nt[co] = nt25[f"C{r}"].value
nt["A1"] = "财务报表附注（2026 / 2025）— TFRS for NPAEs"
nt["A2"] = "单位:泰铢(THB)｜C列=2026(2025年终承接+2026序时账)；浅黄D列=2025年终数对比"
nt["C3"] = "2026"
nt["D3"] = "2025(年终)"
nt["A35"] = "附注11 汇兑损益（汇率影响）— 2026年按本簿6603.03归集"

for sn in ["资产负债表", "利润表", "附注", "现金流量表"]:
    for col in ["C", "D"]:
        cur = wb[sn].column_dimensions[col].width or 0
        if cur < 19:
            wb[sn].column_dimensions[col].width = 20
if (wb["现金流量表"].column_dimensions["B"].width or 0) < 19:
    wb["现金流量表"].column_dimensions["B"].width = 20

# ------------------------------------------------------------------ 7. 勾稽校验：改为 2026 结构性 + 2025年终承接校验
gc = wb["勾稽校验"]
CHECKS = [
    ("序时账借贷平衡(2026)", "=序时账!J4002-序时账!K4002"),
    ("资产负债表平衡2026", "=资产负债表!C13-资产负债表!C25"),
    ("资产负债表平衡2025(年终)", "=资产负债表!D13-资产负债表!D25"),
    ("2026净利润=权益滚动", "=利润表!C17-(资产负债表!C23-资产负债表!D23)"),
    ("2025年终现金承接=附注", "=资产负债表!D6-附注!D9"),
    ("2025年终应收承接=附注", "=资产负债表!D7-附注!D14"),
    ("2025年终存货承接=附注", "=资产负债表!D8-附注!D19"),
    ("2025年终固定资产承接=附注", "=资产负债表!D11-附注!D23"),
    ("2025年终应付承接=附注", "=资产负债表!D17-附注!D29"),
    ("2025年终借款承接=附注", "=资产负债表!D18-附注!D31"),
    ("现金流量表闭合", "=现金流量表!B22"),
    ("附注11汇兑损益=利润表汇兑损益", "=附注!C43"),
    ("附注4现金=资产负债表", "=附注!C9-资产负债表!C6"),
    ("附注5应收=资产负债表", "=附注!C14-资产负债表!C7"),
    ("附注6存货=资产负债表", "=附注!C19-资产负债表!C8"),
    ("附注7固定资产净值=资产负债表", "=附注!C23-资产负债表!C11"),
    ("附注8应付=资产负债表", "=附注!C29-资产负债表!C17"),
    ("2026期末权益=期初权益+净利润", "=资产负债表!C24-(资产负债表!D24+利润表!C17)"),
    ("科目余额表2026借贷差额", "=科目余额表!F265"),
    ("期末现金=现金流量表期末现金", "=现金流量表!B21-资产负债表!C6"),
]
gc["A2"] = "单位:泰铢(THB)｜2026账套结构性与2025年终承接校验（全部应为0 / OK）"
for i, (lbl, f) in enumerate(CHECKS, 4):
    gc.cell(i, 1, lbl)
    gc.cell(i, 2, f)
    gc.cell(i, 3, f'=IF(ABS(B{i})<1,"OK","检查")')

# 溯源表标注历史身份（不改数据）；冻结审计底稿溯源跨表公式为2025实算值，避免2026空表引发#DIV/0!与口径混淆
wb["序时账溯源"]["A2"] = "【2025历史溯源】记录2025年度3798条明细统计；本2026副本序时账已清空为2026录入区，2025明细见 GY_泰国子公司财务账套_2025_v2_20261221.xlsx"
adt = wb["审计底稿溯源"]
adt25 = V25["审计底稿溯源"]
for co in ["C21", "B23", "B27", "B28", "B29", "B30", "B31", "B32", "B33", "B34"]:
    if isinstance(adt[co].value, str) and adt[co].value.startswith("="):
        adt[co] = adt25[co].value
adt["A2"] = "【2025历史溯源】2025年度审计元数据、权益变动表与财务指标（已固化为2025值）；本2026副本仅作历史参考，不参与2026勾稽"

# ------------------------------------------------------------------ 8. 新增「期间参数」
ws = wb.create_sheet("期间参数")
ws.merge_cells("A1:E1")
ws["A1"] = "2026年度期间参数与期间速查（月报 / 半年报 / 年报）"
ws["A1"].font = F_TITLE
ws.row_dimensions[1].height = 28
ws.merge_cells("A2:E2")
ws["A2"] = "本表为总控与速查；下方「月报」「半年报」「年报」各自按本表 B7/B8 联动取数；2026明细录于「序时账」"
ws["A2"].font = F_SUB
ws["A2"].alignment = AL_L
ws.row_dimensions[2].height = 26
for col, w in {"A": 20, "B": 40, "C": 16, "D": 16, "E": 42}.items():
    ws.column_dimensions[col].width = w
P = [
    ("公司名称", "GY SOLAR (THAILAND) CO., LTD.", False),
    ("准则口径", "TFRS for NPAEs（泰国非公众责任实体准则）", False),
    ("记账本位币", "THB（泰铢）", False),
    ("当前报告类型", "月报", True),
    ("月报月份(1-12)", 1, True),
    ("半年报期间", "上半年", True),
    ("期间起始日", '=IF(B6="月报",DATE(2026,B7,1),IF(B6="半年报",IF(B8="上半年",DATE(2026,1,1),DATE(2026,7,1)),DATE(2026,1,1)))', False),
    ("期间结束日", '=IF(B6="月报",DATE(2026,B7+1,0),IF(B6="半年报",IF(B8="上半年",DATE(2026,6,30),DATE(2026,12,31)),DATE(2026,12,31)))', False),
    ("本年起始日", "=DATE(2026,1,1)", False),
    ("期间标签", '=IF(B6="月报","2026年"&B7&"月月报",IF(B6="半年报","2026年"&B8,"2026年度年报"))', False),
    ("期间校验", '=IF(B9<=B10,"OK","检查期间设置")', False),
]
for i, (k, v, is_in) in enumerate(P, 3):
    a = ws.cell(i, 1, k); a.font = F_BOLD; a.border = BORDER; a.alignment = AL_L
    c = ws.cell(i, 2, v); c.border = BORDER
    c.alignment = AL_C if i >= 6 else AL_L
    if is_in:
        c.fill = FILL_INPUT; c.font = F_BODY
    else:
        c.font = F_BODY
    if i in (9, 10, 11):
        c.number_format = DATE
for rng, f1 in [("B6", '"月报,半年报,年报"'), ("B7", '"1,2,3,4,5,6,7,8,9,10,11,12"'), ("B8", '"上半年,下半年"')]:
    d = DataValidation(type="list", formula1=f1, allow_blank=False)
    ws.add_data_validation(d); d.add(ws[rng])

ws.cell(15, 1, "2026期间速查（配置参考，非财务数据）").font = F_TITLE
style_h = ["报告类型", "期间", "起始日", "结束日", "说明"]
for ci, h in enumerate(style_h, 1):
    c = ws.cell(16, ci, h); c.font = F_HEAD; c.fill = FILL_HEAD; c.alignment = AL_C; c.border = BORDER
r = 17
for m in range(1, 13):
    st = datetime.date(2026, m, 1)
    en = (datetime.date(2026, m + 1, 1) - datetime.timedelta(days=1)) if m < 12 else datetime.date(2026, 12, 31)
    for ci, v in enumerate(["月报", f"2026年{m}月", st, en, "当月1日至月末"], 1):
        c = ws.cell(r, ci, v); c.font = F_BODY; c.border = BORDER; c.alignment = AL_C if ci <= 4 else AL_L
        if ci in (3, 4): c.number_format = DATE
    r += 1
for typ, label, st, en, note in [
    ("半年报", "2026年上半年", datetime.date(2026, 1, 1), datetime.date(2026, 6, 30), "1月1日至6月30日"),
    ("半年报", "2026年下半年", datetime.date(2026, 7, 1), datetime.date(2026, 12, 31), "7月1日至12月31日"),
    ("年报", "2026年度", datetime.date(2026, 1, 1), datetime.date(2026, 12, 31), "1月1日至12月31日")]:
    for ci, v in enumerate([typ, label, st, en, note], 1):
        c = ws.cell(r, ci, v); c.font = F_BODY; c.border = BORDER; c.alignment = AL_C if ci <= 4 else AL_L
        if ci in (3, 4): c.number_format = DATE
    r += 1

ws.cell(r + 1, 1, "2025年终承接关键数（只读引用本簿资产负债表D列）").font = F_TITLE
r += 2
for lbl, ref in [("现金及现金等价物", "D6"), ("应收账款及其他应收款", "D7"), ("存货", "D8"),
                 ("固定资产", "D11"), ("资产总计", "D13"), ("应付及其他应付款", "D16"),
                 ("短期借款(董事借款)", "D17"), ("实收资本", "D21"), ("未分配利润(累计亏损)", "D22"),
                 ("股东权益合计", "D23")]:
    a = ws.cell(r, 1, lbl); a.font = F_BODY; a.border = BORDER; a.alignment = AL_L
    b = ws.cell(r, 2, f"=资产负债表!{ref}"); b.font = F_BODY; b.border = BORDER; b.number_format = MONEY
    r += 1
ws.freeze_panes = "A3"

# ------------------------------------------------------------------ 9. 新增 月报 / 半年报 / 年报
def sumifs(col_sum, cat, st, en):
    s = "'序时账'"
    return (f"SUMIFS({s}!${col_sum}$4:${col_sum}$4001,"
            f"{s}!$B$4:$B$4001,\">=\"&{st},"
            f"{s}!$B$4:$B$4001,\"<=\"&{en},"
            f"{s}!$M$4:$M$4001,\"{cat}\")")


def build_period_sheet(name, period_kind):
    ws = wb.create_sheet(name)
    ws.merge_cells("A1:E1")
    ws["A1"] = f'="{name}（"&B6&"）— GY SOLAR (THAILAND) CO., LTD."' if period_kind != "年报" else f'="{name}（2026年度）— GY SOLAR (THAILAND) CO., LTD."'
    ws["A1"].font = F_TITLE
    ws.row_dimensions[1].height = 28
    ws.merge_cells("A2:E2")
    ws["A2"] = "单位:泰铢(THB)｜期初承接2025年终数；按「序时账」日期区间与13类报表行项目自动取数；期初/参数可按需调整(浅黄)"
    ws["A2"].font = F_SUB; ws["A2"].alignment = AL_L
    ws.row_dimensions[2].height = 26
    for col, w in {"A": 30, "B": 18, "C": 18, "D": 18, "E": 42}.items():
        ws.column_dimensions[col].width = w

    # 参数区
    if period_kind == "月报":
        ws["A3"] = "报告月份(1-12)"; ws["B3"] = "='期间参数'!B7"
        d = DataValidation(type="list", formula1='"1,2,3,4,5,6,7,8,9,10,11,12"', allow_blank=False)
        ws.add_data_validation(d); d.add(ws["B3"])
        ws["A4"] = "期间起始日"; ws["B4"] = "=DATE(2026,B3,1)"
        ws["A5"] = "期间结束日"; ws["B5"] = "=DATE(2026,B3+1,0)"
    elif period_kind == "半年报":
        ws["A3"] = "半年度"; ws["B3"] = "='期间参数'!B8"
        d = DataValidation(type="list", formula1='"上半年,下半年"', allow_blank=False)
        ws.add_data_validation(d); d.add(ws["B3"])
        ws["A4"] = "期间起始日"; ws["B4"] = '=IF(B3="上半年",DATE(2026,1,1),DATE(2026,7,1))'
        ws["A5"] = "期间结束日"; ws["B5"] = '=IF(B3="上半年",DATE(2026,6,30),DATE(2026,12,31))'
    else:
        ws["A3"] = "报告年度"; ws["B3"] = 2026
        ws["A4"] = "期间起始日"; ws["B4"] = "=DATE(2026,1,1)"
        ws["A5"] = "期间结束日"; ws["B5"] = "=DATE(2026,12,31)"
    ws["A6"] = "本年起始日"; ws["B6"] = "=DATE(2026,1,1)"
    ws["A7"] = "期间校验"; ws["B7"] = '=IF(B4<=B5,"OK","检查")'
    for rr in range(3, 8):
        ws.cell(rr, 1).font = F_BOLD; ws.cell(rr, 1).border = BORDER; ws.cell(rr, 1).alignment = AL_L
        c = ws.cell(rr, 2); c.border = BORDER; c.alignment = AL_C
        if rr in (3,): c.fill = FILL_INPUT; c.font = F_BODY
        else: c.font = F_BODY
        if rr in (4, 5, 6): c.number_format = DATE

    # 说明：期间起止以 B4/B5 为准，标题用 B3 拼接
    ws["A1"] = f'=IFERROR("{name}（"&TEXT(B4,"yyyy年m月d日")&" 至 "&TEXT(B5,"yyyy年m月d日")&"）", "{name}")'

    ST, EN, YST = "$B$4", "$B$5", "$B$6"

    # 区块一：资产负债表
    r = 9
    ws.cell(r, 1, "一、财务状况表（资产负债表）— 期末=2025年终承接+年初至期末发生额").font = F_TITLE
    r += 1
    for ci, h in enumerate(["项目", "2025年终(期初)", "期末余额", "本年累计发生额", "取数口径"], 1):
        c = ws.cell(r, ci, h); c.font = F_HEAD; c.fill = FILL_HEAD; c.alignment = AL_C; c.border = BORDER
    r += 1
    bs_start = r
    BS_ITEMS = [
        ("现金及现金等价物", "现金", 1, "资产负债表!D6"),
        ("应收账款及其他应收款", "应收", 1, "资产负债表!D7"),
        ("存货", "存货", 1, "资产负债表!D8"),
        ("流动资产合计", None, None, None),
        ("固定资产", "固定资产", 1, "资产负债表!D11"),
        ("非流动资产合计", None, None, None),
        ("资产总计", None, None, None),
        ("应付及其他应付款", "应付", -1, "资产负债表!D17"),
        ("短期借款(董事借款)", "借款", -1, "资产负债表!D18"),
        ("流动负债合计", None, None, None),
        ("负债合计", None, None, None),
        ("实收资本", None, None, "资产负债表!D22"),
        ("未分配利润(累计亏损)", None, None, None),
        ("股东权益合计", None, None, None),
        ("负债和股东权益总计", None, None, None),
        ("平衡校验:资产-负债权益", None, None, None),
    ]
    bs_row = {}
    for idx, (lbl, cat, sign, init_ref) in enumerate(BS_ITEMS):
        rr = bs_start + idx
        bs_row[lbl] = rr
        ws.cell(rr, 1, lbl)
        b, c, d, e = [ws.cell(rr, ci) for ci in range(2, 6)]
        for x in (ws.cell(rr, 1), b, c, d, e):
            x.border = BORDER; x.font = F_BODY; x.alignment = AL_L if x.column in (1, 5) else AL_C
            if x.column in (2, 3, 4): x.number_format = MONEY
        if cat:
            dr, cr = ("J", "K") if sign > 0 else ("K", "J")
            b.value = f"={init_ref}"
            c.value = f"=B{rr}+{sumifs(dr, cat, YST, EN)}-{sumifs(cr, cat, YST, EN)}"
            d.value = f"={sumifs(dr, cat, YST, EN)}-{sumifs(cr, cat, YST, EN)}"
            e.value = f"期初+年初至期末「{cat}」借−贷" if sign > 0 else f"期初+年初至期末「{cat}」贷−借"
        elif lbl == "流动资产合计":
            c.value = f"=SUM(C{bs_row['现金及现金等价物']}:C{rr-1})"; d.value = f"=SUM(D{bs_row['现金及现金等价物']}:D{rr-1})"
            b.value = f"=SUM(B{bs_row['现金及现金等价物']}:B{rr-1})"; e.value = "流动资产合计"
        elif lbl == "非流动资产合计":
            c.value = f"=C{bs_row['固定资产']}"; d.value = f"=D{bs_row['固定资产']}"
            b.value = f"=B{bs_row['固定资产']}"; e.value = "非流动资产合计"
        elif lbl == "资产总计":
            c.value = f"=C{bs_row['流动资产合计']}+C{bs_row['非流动资产合计']}"
            b.value = f"=B{bs_row['流动资产合计']}+B{bs_row['非流动资产合计']}"
            d.value = f"=D{bs_row['流动资产合计']}+D{bs_row['非流动资产合计']}"; e.value = "资产总计"
        elif lbl == "流动负债合计":
            c.value = f"=SUM(C{bs_row['应付及其他应付款']}:C{rr-1})"
            b.value = f"=SUM(B{bs_row['应付及其他应付款']}:B{rr-1})"
            d.value = f"=SUM(D{bs_row['应付及其他应付款']}:D{rr-1})"; e.value = "流动负债合计"
        elif lbl == "负债合计":
            c.value = f"=C{bs_row['流动负债合计']}"; b.value = f"=B{bs_row['流动负债合计']}"
            d.value = f"=D{bs_row['流动负债合计']}"; e.value = "负债合计"
        elif lbl == "实收资本":
            b.value = f"={init_ref}"; c.value = f"=B{rr}"; d.value = 0; e.value = "沿用2025年终实收资本"
        elif lbl == "未分配利润(累计亏损)":
            b.value = "=资产负债表!D23"
            c.value = f"=B{rr}+D{pl_net_row(bs_start, len(BS_ITEMS))}" if False else None
            e.value = "期初累计亏损+本年累计净利润"
        elif lbl == "股东权益合计":
            c.value = f"=SUM(C{bs_row['实收资本']}:C{bs_row['未分配利润(累计亏损)']})"
            b.value = f"=SUM(B{bs_row['实收资本']}:B{bs_row['未分配利润(累计亏损)']})"
            d.value = f"=SUM(D{bs_row['实收资本']}:D{bs_row['未分配利润(累计亏损)']})"; e.value = "股东权益合计"
        elif lbl == "负债和股东权益总计":
            c.value = f"=C{bs_row['负债合计']}+C{bs_row['股东权益合计']}"
            b.value = f"=B{bs_row['负债合计']}+B{bs_row['股东权益合计']}"
            d.value = f"=D{bs_row['负债合计']}+D{bs_row['股东权益合计']}"; e.value = "负债和股东权益总计"
        elif lbl == "平衡校验:资产-负债权益":
            c.value = f"=C{bs_row['资产总计']}-C{bs_row['负债和股东权益总计']}"
            b.value = f"=B{bs_row['资产总计']}-B{bs_row['负债和股东权益总计']}"
            d.value = f"=D{bs_row['资产总计']}-D{bs_row['负债和股东权益总计']}"; e.value = "应为0"
        if lbl in ("流动资产合计", "非流动资产合计", "资产总计", "流动负债合计", "负债合计",
                   "股东权益合计", "负债和股东权益总计", "平衡校验:资产-负债权益"):
            for x in (ws.cell(rr, 1), b, c, d, e):
                x.font = F_BOLD; x.fill = FILL_TOTAL

    # 区块二：利润表
    r = bs_start + len(BS_ITEMS) + 2
    ws.cell(r, 1, "二、损益表（利润表）— C列=本期间、D列=本年累计").font = F_TITLE
    r += 1
    for ci, h in enumerate(["项目", "本期间", "本年累计", "2025同期(审计参考)", "取数口径"], 1):
        c = ws.cell(r, ci, h); c.font = F_HEAD; c.fill = FILL_HEAD; c.alignment = AL_C; c.border = BORDER
    r += 1
    pl_start = r
    PL_ITEMS = [
        ("销售收入", [("销售收入", +1)], "利润表!C5"),
        ("其他收入", [("其他收入", +1), ("销售折扣", +1)], "利润表!C6"),
        ("收入合计", None, None),
        ("销售成本", [("销售成本", -1)], "利润表!C9"),
        ("销售费用", [("销售费用", -1)], "利润表!C10"),
        ("管理费用", [("管理费用", -1)], "利润表!C11"),
        ("费用合计", None, None),
        ("营业利润", None, None),
        ("财务费用", [("财务费用", -1)], "利润表!C14"),
        ("税前利润(亏损)", None, None),
        ("所得税费用", None, None),
        ("净利润(亏损)", None, None),
    ]
    pl_row = {}
    for idx, (lbl, cats, ref25) in enumerate(PL_ITEMS):
        rr = pl_start + idx
        pl_row[lbl] = rr
        ws.cell(rr, 1, lbl)
        b, c, d, e = [ws.cell(rr, ci) for ci in range(2, 6)]
        for x in (ws.cell(rr, 1), b, c, d, e):
            x.border = BORDER; x.font = F_BODY; x.alignment = AL_L if x.column in (1, 5) else AL_C
            if x.column in (2, 3, 4): x.number_format = MONEY
        if cats:
            pc = []
            pd = []
            for cat, direction in cats:
                ca, cb = ("K", "J") if direction > 0 else ("J", "K")
                pc.append(f"{sumifs(ca, cat, ST, EN)}-{sumifs(cb, cat, ST, EN)}")
                pd.append(f"{sumifs(ca, cat, YST, EN)}-{sumifs(cb, cat, YST, EN)}")
            b.value = "=" + "+".join(pc)
            c.value = "=" + "+".join(pd)
            d.value = f"={ref25}" if period_kind == "年报" else None
            e.value = "；".join(x[0] + ("(贷−借)" if x[1] > 0 else "(借−贷)") for x in cats)
        elif lbl == "收入合计":
            b.value = f"=SUM(B{pl_row['销售收入']}:B{pl_row['其他收入']})"
            c.value = f"=SUM(C{pl_row['销售收入']}:C{pl_row['其他收入']})"
            d.value = f"=利润表!D7" if period_kind == "年报" else None
        elif lbl == "费用合计":
            b.value = f"=SUM(B{pl_row['销售成本']}:B{pl_row['管理费用']})"
            c.value = f"=SUM(C{pl_row['销售成本']}:C{pl_row['管理费用']})"
            d.value = f"=利润表!D12" if period_kind == "年报" else None
        elif lbl == "营业利润":
            b.value = f"=B{pl_row['收入合计']}-B{pl_row['费用合计']}"
            c.value = f"=C{pl_row['收入合计']}-C{pl_row['费用合计']}"
            d.value = f"=利润表!D13" if period_kind == "年报" else None
        elif lbl == "税前利润(亏损)":
            b.value = f"=B{pl_row['营业利润']}-B{pl_row['财务费用']}"
            c.value = f"=C{pl_row['营业利润']}-C{pl_row['财务费用']}"
            d.value = f"=利润表!D15" if period_kind == "年报" else None
        elif lbl == "所得税费用":
            b.fill = FILL_INPUT; c.fill = FILL_INPUT
            e.value = "浅黄手工输入"
        elif lbl == "净利润(亏损)":
            b.value = f"=B{pl_row['税前利润(亏损)']}-B{pl_row['所得税费用']}"
            c.value = f"=C{pl_row['税前利润(亏损)']}-C{pl_row['所得税费用']}"
            d.value = f"=利润表!D17" if period_kind == "年报" else None
            e.value = "税前利润−所得税费用"
        if lbl in ("收入合计", "费用合计", "营业利润", "税前利润(亏损)", "净利润(亏损)"):
            for x in (ws.cell(rr, 1), b, c, d, e):
                x.font = F_BOLD; x.fill = FILL_TOTAL
    net_row = pl_row["净利润(亏损)"]
    # 回填未分配利润期末 = 期初 + 本年累计净利润
    ws.cell(bs_row["未分配利润(累计亏损)"], 3).value = f"=B{bs_row['未分配利润(累计亏损)']}+C{net_row}"
    ws.cell(bs_row["未分配利润(累计亏损)"], 4).value = f"=C{net_row}"

    # 区块三：现金流量表（间接法）
    r = net_row + 2
    ws.cell(r, 1, "三、现金流量表（间接法）— 本期间").font = F_TITLE
    r += 1
    for ci, h in enumerate(["项目", "本期间", "口径", "数据来源", "说明"], 1):
        c = ws.cell(r, ci, h); c.font = F_HEAD; c.fill = FILL_HEAD; c.alignment = AL_C; c.border = BORDER
    r += 1
    CF_ITEMS = [
        ("净利润", f"=B{net_row}", "引用本期间净利润", "自动"),
        ("加:折旧费用", None, "按累计折旧贷方发生额手工填列", "浅黄输入"),
        ("存货的减少(增加)", f"=B{bs_row['存货']}-C{bs_row['存货']}", "期初存货−期末存货", "自动"),
        ("经营性应收的减少(增加)", f"=B{bs_row['应收账款及其他应收款']}-C{bs_row['应收账款及其他应收款']}", "期初应收−期末应收", "自动"),
        ("经营性应付的增加(减少)", f"=C{bs_row['应付及其他应付款']}-B{bs_row['应付及其他应付款']}", "期末应付−期初应付", "自动"),
        ("其他经营性调整(轧差,自动)", None, "自动轧平至现金净变动", "自动"),
        ("经营活动现金流量净额", None, "经营活动合计", "自动"),
        ("购建固定资产支付的现金(正数)", None, "支付金额填正数", "浅黄输入"),
        ("投资活动现金流量净额", None, "取负：购建支出", "自动"),
        ("借款净增加", f"=C{bs_row['短期借款(董事借款)']}-B{bs_row['短期借款(董事借款)']}", "期末借款−期初借款", "自动"),
        ("筹资活动现金流量净额", None, "借款净增加", "自动"),
        ("汇率影响", None, "汇兑净额(收益为正)", "浅黄输入"),
        ("现金净增加额", None, "经营+投资+筹资+汇率", "自动"),
        ("加:期初现金", f"=B{bs_row['现金及现金等价物']}", "引用期初现金", "自动"),
        ("期末现金及现金等价物", None, "现金净增加额+期初现金", "自动"),
        ("校验:期末现金=资产负债表", None, "应为0", "自动"),
    ]
    cf_row = {lbl: r + idx for idx, (lbl, _f, _d, _s) in enumerate(CF_ITEMS)}
    for idx, (lbl, f, desc, src) in enumerate(CF_ITEMS):
        rr = r + idx
        ws.cell(rr, 1, lbl)
        b, c, d, e = [ws.cell(rr, ci) for ci in range(2, 6)]
        for x in (ws.cell(rr, 1), b, c, d, e):
            x.border = BORDER; x.font = F_BODY; x.alignment = AL_L if x.column != 2 else AL_R
        c.value = desc; d.value = src
        if f is None:
            b.fill = FILL_INPUT
        else:
            b.value = f
        b.number_format = MONEY
        # 公式填充
        if lbl == "其他经营性调整(轧差,自动)":
            b.value = (f"=(C{bs_row['现金及现金等价物']}-B{bs_row['现金及现金等价物']})"
                       f"-B{cf_row['投资活动现金流量净额']}-B{cf_row['筹资活动现金流量净额']}"
                       f"-B{cf_row['汇率影响']}-(SUM(B{cf_row['净利润']}:B{rr-1}))")
            b.fill = PatternFill(fill_type=None)
        elif lbl == "经营活动现金流量净额":
            b.value = f"=SUM(B{cf_row['净利润']}:B{rr-1})"
        elif lbl == "投资活动现金流量净额":
            b.value = f"=-B{cf_row['购建固定资产支付的现金(正数)']}"
        elif lbl == "筹资活动现金流量净额":
            b.value = f"=B{cf_row['借款净增加']}"
        elif lbl == "现金净增加额":
            b.value = (f"=B{cf_row['经营活动现金流量净额']}+B{cf_row['投资活动现金流量净额']}"
                       f"+B{cf_row['筹资活动现金流量净额']}+B{cf_row['汇率影响']}")
        elif lbl == "期末现金及现金等价物":
            b.value = f"=B{cf_row['现金净增加额']}+B{cf_row['加:期初现金']}"
        elif lbl == "校验:期末现金=资产负债表":
            b.value = f"=B{cf_row['期末现金及现金等价物']}-C{bs_row['现金及现金等价物']}"
        if lbl in ("经营活动现金流量净额", "投资活动现金流量净额", "筹资活动现金流量净额",
                   "现金净增加额", "期末现金及现金等价物", "校验:期末现金=资产负债表"):
            for x in (ws.cell(rr, 1), b, c, d, e):
                x.font = F_BOLD; x.fill = FILL_TOTAL

    # 区块四：勾稽校验
    r = rr + 2
    ws.cell(r, 1, "四、勾稽校验（全部应为0 / OK）").font = F_TITLE
    r += 1
    for ci, h in enumerate(["校验项", "差额", "结论", "说明", ""], 1):
        c = ws.cell(r, ci, h); c.font = F_HEAD; c.fill = FILL_HEAD; c.alignment = AL_C; c.border = BORDER
    r += 1
    checks = [
        ("资产负债平衡(期末)", f"=C{bs_row['平衡校验:资产-负债权益']}"),
        ("资产负债平衡(期初)", f"=B{bs_row['平衡校验:资产-负债权益']}"),
        ("现金流闭合", f"=B{cf_row['校验:期末现金=资产负债表']}"),
        ("期间日期校验", '=IF(B7="OK",0,1)'),
    ]
    for lbl, f in checks:
        ws.cell(r, 1, lbl).border = BORDER; ws.cell(r, 1).font = F_BODY; ws.cell(r, 1).alignment = AL_L
        b = ws.cell(r, 2, f); b.border = BORDER; b.font = F_BODY; b.number_format = MONEY
        c = ws.cell(r, 3, f'=IF(ABS(B{r})<1,"OK","检查")'); c.border = BORDER; c.font = F_BOLD; c.fill = FILL_OK; c.alignment = AL_C
        r += 1
    ws.freeze_panes = "B9"
    return ws

build_period_sheet("月报", "月报")
build_period_sheet("半年报", "半年报")
build_period_sheet("年报", "年报")

# ------------------------------------------------------------------ 10. 使用说明追加 2026 副本说明
u = wb["使用说明"]
u.cell(40, 1, "【2026年度副本说明（2026-12-22）】").font = F_BOLD
notes = [
    ("文件定位", "本文件以 GY_泰国子公司财务账套_2025_v2_20261221.xlsx 为基底新建，原16表结构与样式不变；2025年终数作为2026期初承接，序时账已清空为2026空白录入区。"),
    ("可填2025年终数", "科目余额表F列(期初)、资产负债表D列(2025年终对比)、附注D列为浅黄承接输入；如需调整2025年终数，改这些输入格后全簿联动。"),
    ("可填2026序时账", "在「序时账」第4–4001行录入2026分录（日期/凭证号/中国科目编码/借贷），M列选13类报表行项目；J4002/K4002自动合计，J4003校验借贷平衡。"),
    ("月报/半年报/年报", "新增「期间参数」与「月报」「半年报」「年报」三张取数表：月报选月份1–12、半年报选上/下半年、年报固定全年；三表按期间自动出资产负债表+利润表+现金流量表+勾稽。"),
    ("2025历史溯源", "「序时账溯源」「审计底稿溯源」保留为2025历史记录，其表内统计指向已清空的序时账将显示0；2025完整明细与审计数据请以 2025_v2 账套为准。"),
    ("勾稽口径", "「勾稽校验」20项已切换为2026结构性校验与2025年终承接一致性校验，空白态全部OK；三期间报表各自另含4项期间勾稽。"),
    ("回档", "上一轮独立空白报告文件已回档至 98_备份/备份_归档删除前_GY_泰国子公司财务报告_2026_v1_20261222.xlsx；本副本改前基底见 2025_v2 原文件。"),
]
r = 41
for k, v in notes:
    u.cell(r, 1, k).font = F_BOLD; u.cell(r, 1).border = BORDER; u.cell(r, 1).alignment = AL_L
    u.cell(r, 2, v).font = F_BODY; u.cell(r, 2).border = BORDER; u.cell(r, 2).alignment = AL_L
    u.row_dimensions[r].height = 34
    r += 1

wb.save(OUT)
print("SAVED", OUT)
print("SHEETS", len(wb.sheetnames), wb.sheetnames)

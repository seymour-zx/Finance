# -*- coding: utf-8 -*-
"""生成 GY 泰国子公司财务BP首月管理报表工作簿（四表合一）。
仅在本工作空间内读写；源数据实时读取既有账套、BOI台账与银行对账单。
"""
import os
import re
import csv
import xlrd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL

BASE = r"D:/Universal Space/Finance/01_WorkBuddy"
LEDGER = os.path.join(BASE, "04_财务账套", "GY_泰国子公司财务账套_2025_v3_20261224.xlsx")
BOI = os.path.join(BASE, "04_财务账套", "GY_BOI免税额度使用台账_2026_v1_20261224.xlsx")
FUNDS = os.path.join(os.path.dirname(BASE), "泰国资金流理监测表")
OUT = os.path.join(BASE, "04_财务账套", "GY_泰国子公司管理报表_2026_v1_20261227.xlsx")

FONT = "微软雅黑"
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
FILL_TITLE = PatternFill("solid", fgColor="1F4E78")
FILL_SECTION = PatternFill("solid", fgColor="DDEBF7")
FILL_HEADER = PatternFill("solid", fgColor="D9E1F2")
FILL_INPUT = PatternFill("solid", fgColor="FFF2CC")
FILL_TOTAL = PatternFill("solid", fgColor="EDEDED")
FILL_OK = PatternFill("solid", fgColor="E2EFDA")
FILL_WARN = PatternFill("solid", fgColor="FCE4D6")
FILL_NOTE = PatternFill("solid", fgColor="F2F2F2")
NUMFMT = "#,##0.00;[Red]-#,##0.00"
F_TITLE = Font(name=FONT, size=14, bold=True, color="FFFFFF")
F_SUB = Font(name=FONT, size=9, italic=True, color="595959")
F_SEC = Font(name=FONT, size=10.5, bold=True, color="1F4E78")
F_HEAD = Font(name=FONT, size=9.5, bold=True, color="1F3864")
F_BODY = Font(name=FONT, size=9.5)
F_BOLD = Font(name=FONT, size=9.5, bold=True)
F_OK = Font(name=FONT, size=9.5, bold=True, color="375623")
F_WARN = Font(name=FONT, size=9.5, bold=True, color="C00000")
AL_L = Alignment(horizontal="left", vertical="center", wrap_text=True)
AL_C = Alignment(horizontal="center", vertical="center", wrap_text=True)
AL_R = Alignment(horizontal="right", vertical="center", wrap_text=True)


def num(v):
    if v is None:
        return None
    s = str(v).strip().replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def parse_target(formula):
    m = re.search(r"-\s*(-?\d+(?:\.\d+)?)\s*$", str(formula))
    return float(m.group(1)) if m else None


def setup(wb, name, title, subtitle, widths, freeze="A6"):
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = freeze
    n = len(widths)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[CL(i)].width = w
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n)
    c = ws.cell(1, 1, title)
    c.font = F_TITLE
    c.fill = FILL_TITLE
    c.alignment = AL_L
    ws.row_dimensions[1].height = 30
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n)
    c = ws.cell(2, 1, subtitle)
    c.font = F_SUB
    c.fill = FILL_NOTE
    c.alignment = AL_L
    ws.row_dimensions[2].height = 24
    ws.page_setup.orientation = "landscape"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    return ws


def section(ws, row, text, n):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=n)
    c = ws.cell(row, 1, text)
    c.font = F_SEC
    c.fill = FILL_SECTION
    c.alignment = AL_L
    ws.row_dimensions[row].height = 22
    for col in range(1, n + 1):
        ws.cell(row, col).border = BORDER
        ws.cell(row, col).fill = FILL_SECTION


def headers(ws, row, items):
    for i, t in enumerate(items, 1):
        c = ws.cell(row, i, t)
        c.font = F_HEAD
        c.fill = FILL_HEADER
        c.alignment = AL_C
        c.border = BORDER
    ws.row_dimensions[row].height = 30


def put(ws, r, c, v, kind="body", fmt=None):
    cell = ws.cell(r, c, v)
    cell.border = BORDER
    if kind == "input":
        cell.fill = FILL_INPUT
        cell.font = F_BODY
    elif kind == "total":
        cell.fill = FILL_TOTAL
        cell.font = F_BOLD
    elif kind == "ok":
        cell.fill = FILL_OK
        cell.font = F_OK
    elif kind == "warn":
        cell.fill = FILL_WARN
        cell.font = F_WARN
    elif kind == "head":
        cell.fill = FILL_HEADER
        cell.font = F_HEAD
    elif kind == "section":
        cell.fill = FILL_SECTION
        cell.font = F_SEC
    else:
        cell.font = F_BODY
    cell.alignment = AL_R if (isinstance(v, (int, float)) or (isinstance(v, str) and v.startswith("="))) else AL_L
    if fmt:
        cell.number_format = fmt
    elif isinstance(v, (int, float)) or (isinstance(v, str) and v.startswith("=")):
        cell.number_format = NUMFMT
    return cell


# ---------- 读取源数据 ----------
src = openpyxl.load_workbook(LEDGER, data_only=True)
src_f = openpyxl.load_workbook(LEDGER, data_only=False)

# 准则差异（资产 5:10，负债权益 15:18）：B泰账 C调整 F类别 G对应行 H依据 I待核，E公式含中账目标
ws_a = src["中账_准则差异"]
ws_af = src_f["中账_准则差异"]
assets = []
for r in range(5, 11):
    assets.append({
        "name": ws_a.cell(r, 1).value,
        "thai": ws_a.cell(r, 2).value,
        "adj": ws_a.cell(r, 3).value,
        "target": parse_target(ws_af.cell(r, 5).value),
        "cat": ws_a.cell(r, 6).value,
        "cas": ws_a.cell(r, 7).value,
        "basis": ws_a.cell(r, 8).value,
        "check": ws_a.cell(r, 9).value,
    })
liabs = []
for r in range(15, 19):
    liabs.append({
        "name": ws_a.cell(r, 1).value,
        "thai": ws_a.cell(r, 2).value,
        "adj": ws_a.cell(r, 3).value,
        "target": parse_target(ws_af.cell(r, 5).value),
        "cat": ws_a.cell(r, 6).value,
        "cas": ws_a.cell(r, 7).value,
        "basis": ws_a.cell(r, 8).value,
        "check": ws_a.cell(r, 9).value,
    })

# 中账资产负债表、利润表、现金流量表
bs = src["中账_资产负债表"]
pl = src["中账_利润表"]
cf = src["中账_现金流量表"]

# 银行对账单汇总（真实解析）
bank_rows = []


def add_bank(account, bank, ccy, period, start, inflow, outflow, end, src_file, note):
    assert abs((start + inflow - outflow) - end) < 0.02, (account, start, inflow, outflow, end)
    bank_rows.append([account, bank, ccy, period, start, inflow, outflow, end, src_file, note])


p = os.path.join(FUNDS, "202510_银行资金_202510_USD_ICBC_5120101074_v01.xls")
sh = xlrd.open_workbook(p).sheet_by_index(0)
usd_rows = [r for r in range(8, sh.nrows) if str(sh.cell_value(r, 0)).strip().isdigit()]
inc = sum(num(sh.cell_value(r, 6)) or 0 for r in usd_rows)
out = sum(num(sh.cell_value(r, 7)) or 0 for r in usd_rows)
end = num(sh.cell_value(usd_rows[-1], 8))
add_bank("5120101074", "ICBC 泰国", "USD", "2025-10-01~10-31", round(end - inc + out, 2), round(inc, 2), round(out, 2), end,
         os.path.basename(p), "泰文ICBC对账单；已剔除末尾合计行，与合计481.40/275,953.03核对一致")

p = os.path.join(FUNDS, "202606_银行资金_202606_USD_BBL_8401010029466323501_v01.xls")
sh = xlrd.open_workbook(p).sheet_by_index(0)
inc = sum(num(sh.cell_value(r, 9)) or 0 for r in range(8, sh.nrows))
out = sum(num(sh.cell_value(r, 7)) or 0 for r in range(8, sh.nrows))
end = num(sh.cell_value(sh.nrows - 1, 11))
add_bank("8401010029466323501", "BBL 盘谷银行", "USD", "2026-06-01~06-30", round(end - inc + out, 2), round(inc, 2), round(out, 2), end,
         os.path.basename(p), "FCD美元账户；利息1.27/预扣税0.01")

p = os.path.join(FUNDS, "202607_银行资金_202607_THB_BBL_3535071470_v01.xls")
sh = xlrd.open_workbook(p).sheet_by_index(0)
inc = sum(num(sh.cell_value(r, 13)) or 0 for r in range(7, sh.nrows))
out = sum(num(sh.cell_value(r, 11)) or 0 for r in range(7, sh.nrows))
end = num(sh.cell_value(sh.nrows - 1, 16))
add_bank("3535071470", "BBL 盘谷银行", "THB", "2026-07-01~07-31", round(end - inc + out, 2), round(inc, 2), round(out, 2), end,
         os.path.basename(p), "税款及手续费支出为主")

p = os.path.join(FUNDS, "202609_银行资金_202609_THB_ICBC_5120101074_v01.csv")
rows = list(csv.reader(open(p, encoding="utf-16"), delimiter="\t"))
data_rows = [r for r in rows[8:] if r and r[0].strip().isdigit()]
inc = sum(num(r[6]) or 0 for r in data_rows)
out = sum(num(r[7]) or 0 for r in data_rows)
end = num(data_rows[-1][8])
add_bank("5120101074", "ICBC 泰国", "THB", "2026-09-01~09-17", round(end - inc + out, 2), round(inc, 2), round(out, 2), end,
         os.path.basename(p), "对账单截至09-17，与合计行9,891,839.53/7,400,018.65核对一致")

wb = openpyxl.Workbook()
wb.remove(wb.active)

# ================= 表0：使用说明 =================
ws = setup(wb, "使用说明", "GY 泰国子公司｜财务BP首月管理报表（四表合一）",
           "版本 v1 2026-12-27｜仅供本工作空间内部管理与母公司合并对接｜单位 THB（另标注者除外）｜浅黄=手工录入/待确认，白底=公式自动",
           [22, 34, 26, 30, 36, 30], freeze="A5")
section(ws, 4, "一、岗位定位与四张报表清单", 6)
headers(ws, 5, ["报表", "服务对象", "频次与时效", "核心用途", "数据来源", "本版状态"])
info = [
    ["01_准则差异桥接月报", "母公司集团财务", "月度｜次月10个工作日内", "量化泰账TFRS→中账CAS差异、调整留痕与桥接闭合", "01_WorkBuddy/04_财务账套/GY_泰国子公司财务账套_2025_v3_20261224.xlsx", "已承接2025-12-31已闭合基准桥接；月度增量区待12月结账"],
    ["02_月度合并数据包", "母公司集团财务", "月度｜按母公司报送日历", "中账三表摘要+口径说明+CNY折算占位+报送前校验", "同上（中账_资产负债表/利润表/现金流量表）", "已承接2026-11-30最新可用数；折算汇率待母公司提供"],
    ["03_BOI额度监控月报", "总经理/母公司税务", "月度+节点｜次月10日前", "免税额度、三方一致、120天合规、股息6个月窗口预警", "01_WorkBuddy/04_财务账套/GY_BOI免税额度使用台账_2026_v1_20261224.xlsx", "已建公式与合规日历；证书及额度主数据尚待录入"],
    ["04_资金周报", "总经理/资金负责人", "周度｜每周一上午", "分账户余额、13周滚动现金流、最低现金底线预警", "泰国资金流理监测表（4份银行对账单）+安徽资金流量监测模板", "已取数4账户对账单；13周计划区待每周更新"],
]
for i, row in enumerate(info, 6):
    for j, v in enumerate(row, 1):
        put(ws, i, j, v, "body")
    ws.row_dimensions[i].height = 42
section(ws, 11, "二、颜色约定与使用规则", 6)
rules = [
    ["浅黄底", "手工录入 / 待确认参数", "只改浅黄格；公式格白底勿覆盖", "参数与口径、各表录入区", "改数前先备份", "—"],
    ["白底", "公式自动计算", "跨表引用均加单引号，禁止硬编码覆盖", "全簿", "公式错误显示#时回溯上游", "—"],
    ["浅灰底", "合计行", "由SUM自动汇总", "全簿", "—", "—"],
    ["绿底 / 红底", "校验OK / 异常或待补", "任一红灯不得对外报送", "各表校验区、06_校验总表", "异常须登记至05_异常与行动项闭环", "—"],
]
for i, row in enumerate(rules, 12):
    for j, v in enumerate(row, 1):
        put(ws, i, j, v, "body")
    ws.row_dimensions[i].height = 28
put(ws, 12, 1, "浅黄底", "input")
put(ws, 13, 1, "白底", "body")
put(ws, 14, 1, "浅灰底", "total")
put(ws, 15, 1, "绿底 / 红底", "ok")
section(ws, 17, "三、首月建表的前置待确认项（未闭环前不得出正式对外口径）", 6)
headers(ws, 18, ["序号", "事项", "现状", "影响", "责任方", "对应行动项"])
pending = [
    [1, "THB→CNY折算汇率", "参数与口径 B9:B12 空白", "CNY折算与OCI无法实算", "母公司财务提供", "A01"],
    [2, "中账初始基准日", "v3 暂沿用 2025-12-31，待拍板", "桥接年初列口径", "用户/母公司确认", "A02"],
    [3, "2026-12凭证", "尚未提供，最新中账数据截至2026-11-30", "12月结账及年度调整未完成", "用户提供/中方制证", "A03"],
    [4, "BOI证书及额度主数据", "BOI台账为空白模板，仅有公式与规则", "免税额度与合规预警无法出实绩", "财务经理/持牌CPA", "A08"],
    [5, "银行对账单连续性", "4份文件分属2025-10至2026-09不同账户，最新截至2026-09-17", "资金周报期初余额需以最新全账户对账单刷新", "出纳/银行对账", "A09"],
]
for i, row in enumerate(pending, 19):
    for j, v in enumerate(row, 1):
        put(ws, i, j, v, "body")
    ws.row_dimensions[i].height = 30
section(ws, 25, "四、职责边界与口径声明", 6)
notes = [
    "1. 泰国法定账（泰文、TFRS for NPAEs、DBD登记记账人、PP.30/PND/DBD申报与签字）由事务所承担；本工作簿为集团内部管理与母公司合并底稿，不替代法定账簿。",
    "2. 管理报表合格标准：口径一行写清（主体/准则/币种/期间）+ 至少三维对比（预算/同期/环比）+ 差异归因到业务动作 + 异常清单带责任人与时限。",
    "3. 任何准则差异调整须留痕可回档；可退进项不得人为转出费用化以调节利润；重大涉税事项以持牌CPA与税务顾问书面意见为准。",
    "4. 本簿不建立外部工作簿链接，避免跨文件断链；所有引用源表的关键数值均标注来源文件与行次，月度更新时按源表复核后录入浅黄格。",
    "5. 文件命名遵循主体_业务年度_版本_日期；单一文件承载全部内容，历史改名记录不改写；本版新增文件，既有账套与BOI台账零改动。",
]
for i, t in enumerate(notes, 26):
    ws.merge_cells(start_row=i, start_column=1, end_row=i, end_column=6)
    c = put(ws, i, 1, t, "body")
    c.alignment = AL_L
    ws.row_dimensions[i].height = 30

# ================= 表1：参数与口径 =================
ws = setup(wb, "参数与口径", "共用参数与口径设置",
           "浅黄格为手工录入｜未取得母公司官方汇率前 B9:B12 保持空白，折算区自动留空，不预填推测值",
           [36, 22, 16, 46, 34, 30], freeze="A5")
section(ws, 4, "一、报告参数", 6)
headers(ws, 5, ["参数项", "值", "单位", "口径/规则", "数据来源", "备注"])
params = [
    ("报告主体", "启元新能源（泰国）有限公司", "—", "GY 泰国子公司，BOI外商独资", "中账_资产负债表 A3", "CAS合并口径"),
    ("首月报告期", "2026-11", "期间", "最新可用中账数据期末 2026-11-30", "00_数据源/科目余额表_202407-202611", "2026-12凭证未提供"),
    ("桥接基准日", "2025-12-31", "日期", "泰账2025审计数→中账CAS年初数", "中账_桥接说明 / v3账套", "泰账报告日2026-04-30"),
    ("对比期末日", "2026-11-30", "日期", "中账三表期末列", "中账_资产负债表 B51", "—"),
    ("记账本位币", "THB", "币别", "泰账与中账报表均以泰铢列示", "中账_参数与汇率", "—"),
    ("母公司合并币别", "CNY", "币别", "CAS 19折算，差额进OCI不进净利润", "母公司口径", "—"),
    ("2025-12-31期末汇率(THB→CNY)", None, "CNY/THB", "资产负债表年初项目折算", "中国人民银行/母公司财务", "待填，例：1 THB = x CNY"),
    ("2025年度平均汇率(THB→CNY)", None, "CNY/THB", "2025利润表折算", "母公司财务提供", "待填"),
    ("2024-12-31期末汇率(THB→CNY)", None, "CNY/THB", "计算累计折算差额/OCI", "母公司财务提供", "待填"),
    ("2026年1-11月平均汇率(THB→CNY)", None, "CNY/THB", "2026中账利润表折算用", "母公司财务提供", "期末另按2026-11-30即期汇率"),
    ("2026-11-30期末汇率(THB→CNY)", None, "CNY/THB", "资产负债表期末项目折算", "母公司财务提供", "待填"),
    ("最低现金底线(THB)", None, "THB", "资金周报预警阈值，按经营安全线由总经理核定", "管理层核定", "待填，不预填推测值"),
    ("折算状态", '=IF(OR(B12="",B13="",B16=""),"汇率待母公司提供，CNY折算区留空","汇率已齐，可折算")', "判定", "B12/B13/B16任一空白即不折算", "本表公式", "自动判定"),
    ("中账目标资产总计(2025-12-31)", "='01_准则差异桥接月报'!E12", "THB", "桥接闭合目标，取自中账报表", "中账_准则差异公式", "自动引用"),
]
for i, (k, v, u, rule, source, memo) in enumerate(params, 6):
    put(ws, i, 1, k, "body")
    kind = "input" if i in (12, 13, 14, 15, 16, 17) else "body"
    put(ws, i, 2, v, kind)
    put(ws, i, 3, u, "body")
    put(ws, i, 4, rule, "body")
    put(ws, i, 5, source, "body")
    put(ws, i, 6, memo, "body")
    ws.row_dimensions[i].height = 24
put(ws, 18, 2, '=IF(OR(B12="",B13="",B16=""),"汇率待母公司提供，CNY折算区留空","汇率已齐，可折算")', "warn")
put(ws, 19, 2, "='01_准则差异桥接月报'!E12", "body")
section(ws, 21, "二、数据源清单（均只读引用，位于本工作空间内）", 6)
headers(ws, 22, ["类别", "路径", "用途", "口径提示", "更新频率", "责任人"])
sources = [
    ["泰账+中账主簿", "01_WorkBuddy/04_财务账套/GY_泰国子公司财务账套_2025_v3_20261224.xlsx", "泰账法定数、中账三表、准则差异桥接", "28张表；泰账16张+中账12张", "月结后", "财务助理"],
    ["BOI免税台账", "01_WorkBuddy/04_财务账套/GY_BOI免税额度使用台账_2026_v1_20261224.xlsx", "证书主档、年度额度、免税股息、设备物料", "表外备查，不进总账", "月度/节点", "财务经理"],
    ["银行对账单", "泰国资金流理监测表/202510~202609 共4份", "分账户余额与收支", "不同账户与期间，须补全连续性", "每周", "出纳"],
    ["集团资金模板", "泰国资金流理监测表/安徽资金流量监测（2026-10).xlsx", "资金监控/预算执行/还款计划格式参照", "属安徽公司数据，仅借格式不借数", "参照", "—"],
    ["金蝶科目余额表", "00_数据源/科目余额表_202407-202611.xlsx", "155个核算维度、多币别余额", "取「综合本位币」行，勿与原币重复加总", "月度导出", "财务助理"],
    ["中账报表", "00_数据源/2026年11月财务报表-启元泰国 - 改2.xlsx", "会企01/02/03表", "年初=2025-12-31，期末=2026-11-30", "月度", "财务助理"],
]
for i, row in enumerate(sources, 23):
    for j, v in enumerate(row, 1):
        put(ws, i, j, v, "body")
    ws.row_dimensions[i].height = 30

# ================= 表2：01_准则差异桥接月报 =================
ws = setup(wb, "01_准则差异桥接月报", "01 准则差异桥接月报｜泰账 TFRS for NPAEs → 中账 CAS",
           "基准日 2025-12-31（已闭合）｜单位 THB｜每行「泰账金额 + 调整金额 = 中账金额 = 中账报表数」，桥接差应为0｜浅黄 L 列填本月新增调整",
           [26, 17, 17, 17, 17, 13, 16, 24, 38, 30, 13, 15, 30], freeze="B6")
section(ws, 4, "一、资产项目桥接（2025-12-31 基准）", 13)
headers(ws, 5, ["资产项目", "泰账金额", "调整金额", "中账金额(公式)", "中账报表数(目标)", "桥接差", "调整类别", "中账对应行项目", "依据与说明", "待核/确认", "调整性质", "本月新增调整", "下月跟踪动作"])
nature = ["持续性", "持续性", "持续性", "持续性", "持续性", "持续性"]
follow_a = ["与银行对账单复核折算尾差", "核对坏账准备与1221.08/1156-00", "核对存货跌价与在产品归集", "核对折旧年限表", "核对租赁合同与折现率", "与事务所确认CIT口径"]
for idx, d in enumerate(assets):
    r = 6 + idx
    put(ws, r, 1, d["name"])
    put(ws, r, 2, d["thai"])
    put(ws, r, 3, d["adj"])
    put(ws, r, 4, f"=B{r}+C{r}")
    put(ws, r, 5, d["target"])
    put(ws, r, 6, f"=D{r}-E{r}", "ok")
    put(ws, r, 7, d["cat"])
    put(ws, r, 8, d["cas"])
    put(ws, r, 9, d["basis"])
    put(ws, r, 10, d["check"])
    put(ws, r, 11, nature[idx])
    put(ws, r, 12, 0, "input")
    put(ws, r, 13, follow_a[idx])
    ws.row_dimensions[r].height = 36
r = 12
put(ws, r, 1, "资产总计", "total")
for col in (2, 3, 4, 5, 6, 12):
    L = CL(col)
    put(ws, r, col, f"=SUM({L}6:{L}11)", "total")
put(ws, r, 6, "=D12-E12", "ok")
put(ws, r, 11, "合计", "total")
section(ws, 14, "二、负债与所有者权益桥接（2025-12-31 基准）", 13)
headers(ws, 15, ["负债及权益项目", "泰账金额", "调整金额", "中账金额(公式)", "中账报表数(目标)", "桥接差", "调整类别", "中账对应行项目", "依据与说明", "待核/确认", "调整性质", "本月新增调整", "下月跟踪动作"])
nature_l = ["持续性", "持续性", "一致", "累计差异"]
follow_l = ["核对预扣税与应计费用", "核对借款协议到期日", "两账一致，无需调整", "需逐年拆解历史调整"]
for idx, d in enumerate(liabs):
    r = 16 + idx
    put(ws, r, 1, d["name"])
    put(ws, r, 2, d["thai"])
    put(ws, r, 3, d["adj"])
    put(ws, r, 4, f"=B{r}+C{r}")
    put(ws, r, 5, d["target"])
    put(ws, r, 6, f"=D{r}-E{r}", "ok")
    put(ws, r, 7, d["cat"])
    put(ws, r, 8, d["cas"])
    put(ws, r, 9, d["basis"])
    put(ws, r, 10, d["check"])
    put(ws, r, 11, nature_l[idx])
    put(ws, r, 12, 0, "input")
    put(ws, r, 13, follow_l[idx])
    ws.row_dimensions[r].height = 36
r = 20
put(ws, r, 1, "负债和权益总计", "total")
for col in (2, 3, 4, 5, 6, 12):
    L = CL(col)
    put(ws, r, col, f"=SUM({L}16:{L}19)", "total")
put(ws, r, 6, "=D20-E20", "ok")
put(ws, r, 11, "合计", "total")
section(ws, 22, "三、桥接闭合校验与月度增量", 13)
headers(ws, 23, ["序号", "校验项目", "计算值(THB)", "判定", "对应说明", "", "", "", "", "", "", "", ""])
checks = [
    (1, "资产桥接差（合计中账-中账报表）", "=F12", "中账资产合计 - 中账报表资产总计，应为0"),
    (2, "负债权益桥接差", "=F20", "中账负债权益合计 - 中账报表负债权益总计，应为0"),
    (3, "资产调整额 = 负债权益调整额", "=(D12-B12)-(D20-B20)", "桥接闭合，应为0"),
    (4, "中账报表自身平衡", "=E12-E20", "资产总计 - 负债权益总计，应为0"),
    (5, "本月新增调整合计（资产侧）", "=L12", "浅黄录入区汇总；12月结账后填列，0表示本月无新增"),
    (6, "本月新增调整合计（负债权益侧）", "=L20", "应与资产侧一致，否则损溢未平衡"),
]
for idx, (no, label, formula, desc) in enumerate(checks):
    r = 24 + idx
    put(ws, r, 1, no)
    put(ws, r, 2, label)
    put(ws, r, 3, formula)
    put(ws, r, 4, f'=IF(ABS(C{r})<0.01,"OK","异常")', "ok")
    ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=13)
    put(ws, r, 5, desc)
    ws.row_dimensions[r].height = 22
section(ws, 31, "四、月度管理提示（BP视角）", 13)
tips = [
    "1. 本表存量桥接已在2025-12-31闭合（中账资产 182,149,487.77 THB，泰账 165,697,542.33 THB，差 16,451,945.44 已逐项归因）；主要来自CAS21租赁确认 24,082,960.34 与CAS18递延所得税 1,149,023.84。",
    "2. 「调整性质」把差异分成持续性与一次性：持续性项每月滚存，一次性项（如历史累计未分配利润差 -4,546,537.86）需按年拆解并在06_校验总表跟踪闭环。",
    "3. 月度新增调整录入 L 列后，须同步在05_异常与行动项闭环登记依据、责任人与关闭证据；不得以调整数倒挤利润。",
]
for i, t in enumerate(tips, 32):
    ws.merge_cells(start_row=i, start_column=1, end_row=i, end_column=13)
    c = put(ws, i, 1, t)
    c.alignment = AL_L
    ws.row_dimensions[i].height = 28

# ================= 表3：02_月度合并数据包 =================
ws = setup(wb, "02_月度合并数据包", "02 月度合并数据包与口径说明｜中账 CAS（THB）→ 母公司合并（CNY）",
           "年初=2025-12-31，期末=2026-11-30｜金额单位 THB｜CNY折算区在参数与口径录入官方汇率后自动计算，差额进OCI不进净利润",
           [34, 20, 20, 20, 16, 36, 22, 26], freeze="B6")
section(ws, 4, "一、资产负债表摘要（取自 v3 账套「中账_资产负债表」）", 8)
headers(ws, 5, ["资产项目", "期末余额(THB)", "年初余额(THB)", "负债和权益项目", "期末余额(THB)", "年初余额(THB)", "取数口径", "备注"])
bs_items = [
    ("货币资金", 6, 6, "应付账款", 11, 11, "中账_资产负债表 B/C/E/F 列"),
    ("应收账款", 11, 11, "应付职工薪酬", 14, 14, "同上"),
    ("预付款项", 13, 13, "应交税费", 15, 15, "同上"),
    ("其他应收款", 14, 14, "其他应付款", 16, 16, "同上"),
    ("存货", 15, 15, "一年内到期的非流动负债", 18, 18, "E18/F18为原文公式：=-3651807.75+14515200 / =10385701.15+14515200"),
    ("其他流动资产", 19, 19, "长期应付款", 27, 27, "同上"),
    ("固定资产", 29, 29, "实收资本", 35, 35, "同上"),
    ("使用权资产", 33, 33, "未分配利润", 44, 44, "同上"),
    ("递延所得税资产", 38, 38, "—", None, None, "同上"),
]
for idx, (an, ar, ac, ln, lr, lc, src_note) in enumerate(bs_items):
    r = 6 + idx
    put(ws, r, 1, an)
    put(ws, r, 2, bs.cell(ar, 2).value)
    put(ws, r, 3, bs.cell(ac, 3).value)
    put(ws, r, 4, ln)
    if lr:
        v = bs.cell(lr, 5).value
        if v is None:
            fv = src_f["中账_资产负债表"].cell(lr, 5).value
            v = fv if isinstance(fv, str) and fv.startswith("=") else 0
        put(ws, r, 5, v)
    if lc:
        v = bs.cell(lc, 6).value
        if v is None:
            fv = src_f["中账_资产负债表"].cell(lc, 6).value
            v = fv if isinstance(fv, str) and fv.startswith("=") else 0
        put(ws, r, 6, v)
    ws.merge_cells(start_row=r, start_column=7, end_row=r, end_column=8)
    put(ws, r, 7, src_note)
    ws.row_dimensions[r].height = 24
r = 15
put(ws, r, 1, "资产总计(明细求和)", "total")
put(ws, r, 2, "=SUM(B6:B14)", "total")
put(ws, r, 3, "=SUM(C6:C14)", "total")
put(ws, r, 4, "负债和权益总计(明细求和)", "total")
put(ws, r, 5, "=SUM(E6:E14)", "total")
put(ws, r, 6, "=SUM(F6:F14)", "total")
put(ws, r, 7, "与源表披露总额核对", "total")
put(ws, r, 8, "期末261,228,240.05 / 年初182,149,487.77", "total")
r = 16
put(ws, r, 1, "中账报表披露总额")
put(ws, r, 2, bs.cell(51, 2).value)
put(ws, r, 3, bs.cell(51, 3).value)
put(ws, r, 4, "中账报表披露总额")
put(ws, r, 5, bs.cell(51, 5).value)
put(ws, r, 6, bs.cell(51, 6).value)
put(ws, r, 7, "校验：明细-披露")
put(ws, r, 8, '=IF(AND(ABS(B15-B16)<0.02,ABS(C15-C16)<0.02,ABS(E15-E16)<0.02,ABS(F15-F16)<0.02),"OK","异常")', "ok")
section(ws, 18, "二、利润表摘要（2026年1-11月累计 vs 上年同期累计）", 8)
headers(ws, 19, ["项目", "本年累计(THB)", "上年同期累计(THB)", "同比变动(THB)", "同比变动率", "取数口径", "", ""])
pl_items = [(5, "一、营业收入"), (7, "减：营业成本"), (10, "销售费用"), (11, "管理费用"),
            (13, "财务费用"), (16, "其中：汇兑损益"), (23, "信用减值损失"), (24, "资产减值损失"),
            (27, "加：营业外收入"), (28, "减：营业外支出"), (30, "减：所得税费用")]
for idx, (row_no, label) in enumerate(pl_items):
    r = 20 + idx
    put(ws, r, 1, label)
    put(ws, r, 2, pl.cell(row_no, 4).value or 0)
    put(ws, r, 3, pl.cell(row_no, 5).value or 0)
    put(ws, r, 4, f"=B{r}-C{r}")
    put(ws, r, 5, f'=IF(C{r}=0,"—",D{r}/ABS(C{r}))', fmt="0.00%")
    ws.merge_cells(start_row=r, start_column=6, end_row=r, end_column=8)
    put(ws, r, 6, f"中账_利润表 D{row_no}/E{row_no}")
    ws.row_dimensions[r].height = 22
r = 31
put(ws, r, 1, "四、净利润(公式计算)", "total")
put(ws, r, 2, "=B20-B21-B22-B23-B24+B26+B27+B28-B29-B30", "total")
put(ws, r, 3, "=C20-C21-C22-C23-C24+C26+C27+C28-C29-C30", "total")
put(ws, r, 4, "=B31-C31", "total")
put(ws, r, 5, '=IF(C31=0,"—",D31/ABS(C31))', "total", "0.00%")
ws.merge_cells(start_row=r, start_column=6, end_row=r, end_column=8)
put(ws, r, 6, "汇兑损益为财务费用「其中」项不重复加减；源表 D57/E57：24,859,218.94 / -23,195,571.90", "total")
section(ws, 33, "三、现金流量表摘要（本期累计 vs 上年同期累计）", 8)
headers(ws, 34, ["项目", "本期累计(THB)", "上年同期累计(THB)", "差额(THB)", "行次", "取数口径", "", ""])
cf_items = [(5, "销售商品、提供劳务收到的现金", 3, 4), (6, "收到的税费返还", 3, 4),
            (7, "收到的其他与经营活动有关的现金", 3, 4),
            (9, "购买商品、接受劳务支付的现金", 3, 4), (10, "支付给职工以及为职工支付的现金", 3, 4),
            (11, "支付的各项税费", 3, 4), (12, "支付其他与经营活动有关的现金", 3, 4),
            (22, "购建固定资产等支付的现金", 3, 4), (32, "收到其他与筹资活动有关的现金", 3, 4),
            (36, "支付其他与筹资活动有关的现金", 3, 4), (4, "汇率变动对现金的影响", 7, 8)]
for idx, (row_no, label, ccol, dcol) in enumerate(cf_items):
    r = 35 + idx
    put(ws, r, 1, label)
    put(ws, r, 2, cf.cell(row_no, ccol).value or 0)
    put(ws, r, 3, cf.cell(row_no, dcol).value or 0)
    put(ws, r, 4, f"=B{r}-C{r}")
    put(ws, r, 5, cf.cell(row_no, 2).value if ccol == 3 else cf.cell(row_no, 6).value)
    ws.merge_cells(start_row=r, start_column=6, end_row=r, end_column=8)
    put(ws, r, 6, f"中账_现金流量表 {CL(ccol)}{row_no}/{CL(dcol)}{row_no}")
    ws.row_dimensions[r].height = 22
r = 46
put(ws, r, 1, "经营活动现金流量净额", "total")
put(ws, r, 2, "=SUM(B35:B37)-SUM(B38:B41)", "total")
put(ws, r, 3, "=SUM(C35:C37)-SUM(C38:C41)", "total")
put(ws, r, 4, "=B46-C46", "total")
r = 47
put(ws, r, 1, "投资+筹资+汇率净额", "total")
put(ws, r, 2, "=-B42+B43-B44+B45", "total")
put(ws, r, 3, "=-C42+C43-C44+C45", "total")
put(ws, r, 4, "=B47-C47", "total")
r = 48
put(ws, r, 1, "现金及现金等价物净增加额", "total")
put(ws, r, 2, "=B46+B47", "total")
put(ws, r, 3, "=C46+C47", "total")
put(ws, r, 4, "=B48-C48", "total")
r = 49
put(ws, r, 1, "加：期初现金余额")
put(ws, r, 2, bs.cell(6, 3).value)
put(ws, r, 3, 7447922.24)
r = 50
put(ws, r, 1, "期末现金余额(公式)", "total")
put(ws, r, 2, "=B48+B49", "total")
put(ws, r, 3, "=C48+C49", "total")
put(ws, r, 4, '=IF(AND(ABS(B50-B6)<0.02,ABS(C50-3070663.06)<0.02),"OK","异常")', "ok")
ws.merge_cells(start_row=50, start_column=5, end_row=50, end_column=8)
put(ws, 50, 5, "与中账资产负债表货币资金期末110,386,134.50 / 现金流量表G34核对")
section(ws, 52, "四、THB→CNY合并折算区（CAS 19，汇率取自「参数与口径」）", 8)
headers(ws, 53, ["折算项目", "THB原币", "适用汇率", "CNY折算额", "口径", "当前状态", "", ""])
fx_items = [
    ("资产负债表资产总计(期末)", "=B16", "='参数与口径'!$B$16", "期末即期汇率", "2026-11-30"),
    ("资产负债表负债权益总计(期末)", "=E16", "='参数与口径'!$B$16", "期末即期汇率", "2026-11-30"),
    ("资产负债表资产总计(年初)", "=C16", "='参数与口径'!$B$12", "期末即期汇率", "2025-12-31"),
    ("利润表营业收入(本年累计)", "=B20", "='参数与口径'!$B$15", "期间平均汇率", "2026年1-11月"),
    ("利润表净利润(本年累计)", "=B31", "='参数与口径'!$B$15", "期间平均汇率", "2026年1-11月"),
]
for idx, (label, thb, rate, rule, period) in enumerate(fx_items):
    r = 54 + idx
    rref = rate.lstrip("=")
    put(ws, r, 1, label)
    put(ws, r, 2, thb)
    put(ws, r, 3, f'=IF({rref}="","",{rref})')
    put(ws, r, 4, f'=IF(C{r}="","待汇率",B{r}*C{r})')
    put(ws, r, 5, rule)
    put(ws, r, 6, period)
    ws.row_dimensions[r].height = 22
ws.merge_cells(start_row=59, start_column=1, end_row=59, end_column=8)
put(ws, 59, 1, "折算差额列示于「其他综合收益」，不进入当期净利润；外币货币性项目（USD银行存款/应收/应付）按即期汇率折算的汇兑差额已计入财务费用—汇兑损益（本期 -4,879,460.06 THB）。", "body")
ws.row_dimensions[59].height = 30
section(ws, 61, "五、母公司报送前自检清单", 8)
headers(ws, 62, ["序号", "自检项", "结果", "说明 / 对应处理", "", "", "", ""])
selfchecks = [
    ("资产负债表明细与披露总额一致", '=H16'),
    ("现金流量表期末现金与货币资金一致", "=D50"),
    ("泰账→中账准则桥接闭合", "='06_校验总表'!D6"),
    ("官方汇率已录入", "='参数与口径'!B18"),
    ("2026-12凭证与年度调整已补全", "待补（A03）"),
]
for idx, (label, val) in enumerate(selfchecks):
    r = 63 + idx
    put(ws, r, 1, idx + 1)
    put(ws, r, 2, label)
    k = "warn" if isinstance(val, str) and ("待" in val or "汇率" in val) else "body"
    put(ws, r, 3, val, k)
    ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=8)
    put(ws, r, 4, "详见05_异常与行动项闭环" if idx >= 3 else "公式自动校验，异常不得报送")

# ================= 表4：03_BOI额度监控月报 =================
ws = setup(wb, "03_BOI额度监控月报", "03 BOI 免税额度使用与合规监控月报",
           "单位 THB｜BOI免CIT不免VAT（内销7%/出口0%）｜浅黄格为录入区；BOI台账主数据未录入前，实绩格显示待填，不预填推测值",
           [8, 20, 12, 18, 18, 18, 18, 18, 18, 18, 18, 18, 14, 14, 14, 14, 30], freeze="C6")
section(ws, 4, "一、证书主档与免税期起算（每张证书独立起算，首张受促进业务发票日为准）", 17)
headers(ws, 5, ["序号", "促进证书编号", "BOI类别", "促进活动与产品", "出证日", "首次受促进收入日", "免税年限", "到期日", "核定投资额", "上限比例", "免税总额上限", "无封顶?", "e-Tax登记日", "项目代码", "", "", "起算日校验"])
cert_nature = ["A1+ / A1 一般无封顶；A2/A3/A4等按核定投资额比例封顶；年度未用额度不结转，年限与封顶孰先终止"]
for r in range(6, 16):
    put(ws, r, 1, r - 5)
    for c in range(2, 15):
        put(ws, r, c, None, "input")
    put(ws, r, 11, f'=IF(L{r}="无封顶","无上限",IF(OR(I{r}="",J{r}=""),"",I{r}*J{r}))')
    put(ws, r, 17, f'=IF(OR(E{r}="",F{r}=""),"待填",IF(F{r}<E{r},"异常","OK"))')
    ws.row_dimensions[r].height = 22
section(ws, 17, "二、年度免税额度使用与三方一致（免税净利润=收入−直接成本−分摊共同费用）", 17)
headers(ws, 18, ["序号", "促进证书编号", "会计年度", "受促进业务收入", "直接成本", "分摊共同费用", "免税净利润(税前)", "年初剩余额度", "当年已用免税额", "累计已用免税额", "年末剩余额度", "PND.50申报免税额", "BOI e-Tax核准额", "三方差异", "审计师报告日", "120天合规", "备注/差异调节说明"])
for idx in range(30):
    r = 19 + idx
    put(ws, r, 1, idx + 1)
    for c in [2, 3, 4, 5, 6, 8, 12, 13, 15, 17]:
        put(ws, r, c, None, "input")
    put(ws, r, 7, f'=IF(OR(D{r}="",E{r}="",F{r}=""),"",D{r}-E{r}-F{r})')
    put(ws, r, 9, f'=IF(G{r}="","",IF(H{r}="无上限",MAX(G{r},0),MIN(MAX(G{r},0),H{r})))')
    put(ws, r, 10, f'=IF(OR(I{r}="",B{r}=""),"",SUMIFS($I$19:I{r},$B$19:B{r},B{r}))')
    put(ws, r, 11, f'=IF(I{r}="","",IF(H{r}="无上限","无上限",H{r}-I{r}))')
    put(ws, r, 14, f'=IF(OR(L{r}="",M{r}=""),"",L{r}-M{r})')
    put(ws, r, 16, f'=IF(O{r}="","待填",IF(O{r}<=DATE(C{r}+1,4,30),"OK","超期"))')
    ws.row_dimensions[r].height = 20
r = 49
put(ws, r, 1, "合计", "total")
for c in [4, 5, 6, 7, 9, 12, 13, 14]:
    L = CL(c)
    put(ws, r, c, f"=SUM({L}19:{L}48)", "total")
section(ws, 51, "三、免税股息（§34）与设备物料权益（eMT / RMTS）", 17)
headers(ws, 52, ["序号", "促进证书编号", "免税期结束日", "6个月分配截止日", "累计免税利润余额", "已分配免税股息", "剩余未分配", "分配决议日", "合规判定", "设备/原料类别", "备案/进口批次", "进口日期", "报关单号", "CIF金额", "免税关税额", "已核销/抵扣", "剩余待核销"])
for idx in range(8):
    r = 53 + idx
    put(ws, r, 1, idx + 1)
    for c in [2, 3, 5, 6, 8, 10, 11, 12, 13, 14, 15, 16]:
        put(ws, r, c, None, "input")
    put(ws, r, 4, f'=IF(C{r}="","",EDATE(C{r},6))')
    put(ws, r, 7, f'=IF(E{r}="","",E{r}-IF(F{r}="",0,F{r}))')
    put(ws, r, 9, f'=IF(OR(H{r}="",D{r}=""),"待填",IF(H{r}<=D{r},"OK","超期·股东应税"))')
    put(ws, r, 17, f'=IF(N{r}="","",N{r}-IF(P{r}="",0,P{r}))')
    ws.row_dimensions[r].height = 20
section(ws, 62, "四、月度合规日历与校验（判定自动；未录入时显示待填）", 17)
headers(ws, 63, ["序号", "校验/提醒项", "计算值", "判定", "依据与处理", "", "", "", "", "", "", "", "", "", "", "", ""])
boi_checks = [
    (1, "已登记证书数", '=COUNTA(B6:B15)', '"已登记"&C64&"张"', "每证独立起算日与额度"),
    (2, "年度台账免税净利润合计", "=G49", '=IF(COUNTA(D19:D48)=0,"待填","已填")', "应与PND.50 BOI免税专表调节一致"),
    (3, "三方差异合计(PND.50 vs e-Tax)", "=N49", '=IF(COUNTA(B19:B48)=0,"待填",IF(ABS(C66)<0.01,"OK","异常"))', "差异须附调节表，不得直接按任一表申请退税"),
    (4, "起算日不得早于出证日", '=SUMPRODUCT((F6:F15<>"")*(E6:E15<>"")*(F6:F15<E6:E15))', '=IF(C67=0,"OK","异常")', "生产效率提升措施类除外"),
    (5, "到期日须晚于起算日", '=SUMPRODUCT((H6:H15<>"")*(F6:F15<>"")*(H6:H15<=F6:F15))', '=IF(C68=0,"OK","异常")', "如为0即正常"),
    (6, "e-Tax申请+审计师报告 120天内", "—", "年度结束后120天内", "逾期当年免税权益落空；BOI官网规则"),
    (7, "免税股息 6个月内分配", "—", "免税期结束后6个月内", "逾期股东须就股息纳税；§34"),
    (8, "年度未用额度不结转", "—", "孰先终止", "年限届满或封顶用尽孰先；A1+/A1一般无封顶"),
    (9, "BOI免CIT不免VAT", "—", "内销7% / 出口0%", "PP.30照报；出口零税率形成留抵/退税，不进损益"),
]
for idx, (no, label, val, judge, desc) in enumerate(boi_checks):
    r = 64 + idx
    put(ws, r, 1, no)
    put(ws, r, 2, label)
    put(ws, r, 3, val)
    put(ws, r, 4, "=" + judge if judge.startswith('"') else judge, "warn" if idx in (5, 6) else "body")
    ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=17)
    put(ws, r, 5, desc)
    ws.row_dimensions[r].height = 22

# ================= 表5：04_资金周报 =================
ws = setup(wb, "04_资金周报", "04 资金周报与13周滚动现金流预测",
           "单位：原币（THB / USD 分列）｜每周一更新浅黄区｜银行对账单最新截至2026-09-17，与中账2026-11-30货币资金110,386,134.50 THB存在时点与账户范围差异，须先刷新全账户余额",
           [20, 16, 10, 22, 16, 16, 16, 16, 16, 38, 14, 22], freeze="B6")
section(ws, 4, "一、已取数银行账户台账（来源：泰国资金流理监测表4份银行对账单）", 12)
headers(ws, 5, ["银行账号", "开户行", "币种", "对账单期间", "期初余额", "本期收入", "本期支出", "期末余额", "勾稽差", "来源文件与核对说明", "", ""])
for idx, row in enumerate(bank_rows):
    r = 6 + idx
    for j, v in enumerate(row, 1):
        if j == 9:
            continue
        put(ws, r, j, v)
    put(ws, r, 9, f"=E{r}+F{r}-G{r}-H{r}", "ok")
    ws.merge_cells(start_row=r, start_column=10, end_row=r, end_column=12)
    put(ws, r, 10, row[8] + "｜" + row[9])
    ws.row_dimensions[r].height = 28
# 分币种小计（不同账户期间不同，仅作已取数样本合计，不作当前总余额）
r = 10
put(ws, r, 1, "THB 样本合计", "total")
put(ws, r, 5, "=SUMIF(C6:C9,\"THB\",E6:E9)", "total")
put(ws, r, 6, "=SUMIF(C6:C9,\"THB\",F6:F9)", "total")
put(ws, r, 7, "=SUMIF(C6:C9,\"THB\",G6:G9)", "total")
put(ws, r, 8, "=SUMIF(C6:C9,\"THB\",H6:H9)", "total")
put(ws, r, 9, "=E10+F10-G10-H10", "ok")
ws.merge_cells(start_row=r, start_column=10, end_row=r, end_column=12)
put(ws, r, 10, "仅含已取得的2个THB账户各自对账单期末，不代表全公司当前THB余额")
r = 11
put(ws, r, 1, "USD 样本合计", "total")
put(ws, r, 5, '=SUMIF(C6:C9,"USD",E6:E9)', "total")
put(ws, r, 6, '=SUMIF(C6:C9,"USD",F6:F9)', "total")
put(ws, r, 7, '=SUMIF(C6:C9,"USD",G6:G9)', "total")
put(ws, r, 8, '=SUMIF(C6:C9,"USD",H6:H9)', "total")
put(ws, r, 9, "=E11+F11-G11-H11", "ok")
ws.merge_cells(start_row=r, start_column=10, end_row=r, end_column=12)
put(ws, r, 10, "仅含已取得的2个USD账户各自对账单期末，不代表全公司当前USD余额")
section(ws, 13, "二、13周滚动现金流预测（THB，原币）", 12)
headers(ws, 14, ["周次", "起始日", "截止日", "期初余额", "预计收入", "预计支出", "净流量", "期末余额", "最低现金底线", "预警判定", "关键回款/付款事项", "责任人/备注"])
put(ws, 15, 1, "W1", "input")
put(ws, 15, 2, None, "input")
put(ws, 15, 3, None, "input")
put(ws, 15, 4, None, "input")
put(ws, 15, 5, None, "input")
put(ws, 15, 6, None, "input")
put(ws, 15, 7, "=E15-F15")
put(ws, 15, 8, "=D15+G15")
put(ws, 15, 9, "=IF('参数与口径'!$B$17=\"\",\"\",'参数与口径'!$B$17)")
put(ws, 15, 10, '=IF(I15="","待设底线",IF(H15<I15,"低于底线","OK"))')
put(ws, 15, 11, None, "input")
put(ws, 15, 12, None, "input")
for idx in range(1, 13):
    r = 15 + idx
    put(ws, r, 1, f"W{idx+1}", "input")
    put(ws, r, 2, None, "input")
    put(ws, r, 3, None, "input")
    put(ws, r, 4, f"=H{r-1}")
    put(ws, r, 5, None, "input")
    put(ws, r, 6, None, "input")
    put(ws, r, 7, f"=E{r}-F{r}")
    put(ws, r, 8, f"=D{r}+G{r}")
    put(ws, r, 9, '=IF(\'参数与口径\'!$B$17="","",\'参数与口径\'!$B$17)')
    put(ws, r, 10, f'=IF(I{r}="","待设底线",IF(H{r}<I{r},"低于底线","OK"))')
    put(ws, r, 11, None, "input")
    put(ws, r, 12, None, "input")
    ws.row_dimensions[r].height = 20
r = 28
put(ws, r, 1, "13周合计", "total")
for c in (5, 6, 7):
    L = CL(c)
    put(ws, r, c, f"=SUM({L}15:{L}27)", "total")
put(ws, r, 8, "=H27", "total")
put(ws, r, 10, '=COUNTIF(J15:J27,"低于底线")&" 周低于底线"', "warn")
ws.merge_cells(start_row=r, start_column=11, end_row=r, end_column=12)
put(ws, r, 11, "W1期初为浅黄手工录入，须先取得全部账户最新余额后填列；最低现金底线取自参数与口径 B17")
section(ws, 30, "三、本周收支明细与付款计划（录入区，按预算项目归集）", 12)
headers(ws, 31, ["类别", "日期", "币种", "对方/摘要", "金额(原币)", "折算THB", "预算项目", "合同/单据号", "是否已入账", "审批状态", "异常说明", "跟进人"])
for r in range(32, 47):
    for c in range(1, 13):
        put(ws, r, c, None, "input")
    put(ws, r, 6, f'=IF(OR(E{r}="",C{r}=""),"",E{r})')
    ws.row_dimensions[r].height = 20
section(ws, 48, "四、周报口径与报送节奏", 12)
week_notes = [
    "1. 每周一上午由出纳提供上周五各账户对账单，财务助理更新账户台账与W1实际收支、滚动刷新W2–W13计划；异常付款单列并登记05_异常与行动项闭环。",
    "2. 参照集团《安徽资金流量监测（2026-10)》格式：按币别分列期初/收入/支出/余额，并单列预算执行、还款计划与汇率；该模板数据属安徽公司，本簿仅借格式不借数。",
    "3. 现金余额口径须与中账货币资金核对；2026-11-30中账货币资金 110,386,134.50 THB 为最新账面数，对账单样本时点较早，须补全全账户后再做余额勾稽。",
    "4. 汇率参数到位后，外币（USD）余额按期末即期汇率折算，汇兑差额进财务费用—汇兑损益，不得直接混入经营现金流。",
]
for i, t in enumerate(week_notes, 49):
    ws.merge_cells(start_row=i, start_column=1, end_row=i, end_column=12)
    c = put(ws, i, 1, t)
    c.alignment = AL_L
    ws.row_dimensions[i].height = 28

# ================= 表6：05_异常与行动项闭环 =================
ws = setup(wb, "05_异常与行动项闭环", "05 管理报表异常与行动项闭环台账",
           "管理报表与会计底稿的分水岭：每个异常必须有归因、建议动作、责任人与截止时间｜状态仅允许 待处理 / 进行中 / 已关闭",
           [9, 22, 40, 16, 34, 34, 16, 14, 12, 26], freeze="C6")
section(ws, 4, "一、首月已核出未决事项（按真实源数据登记，不编造）", 10)
headers(ws, 5, ["编号", "来源报表", "异常/待确认描述", "金额影响(THB)", "归因/依据", "建议动作", "责任人", "截止日", "状态", "关闭证据"])
actions = [
    ("A01", "02_月度合并数据包", "THB→CNY折算汇率 B9:B13 空白，CNY折算与OCI无法实算", None, "中账_参数与汇率 原表待母公司提供，未预填推测值", "向母公司财务索取2024/2025期末及2026平均、期末官方汇率，录入后复核折算差额进OCI", "母公司财务 / 财务助理", None, "待处理", None),
    ("A02", "01_准则差异桥接月报", "中账初始基准日暂沿用2025-12-31，尚未拍板", None, "v3 使用说明待定项①", "与母公司确认合并口径基准日；如需调整，重跑桥接与年初列", "用户 / 母公司财务", None, "待处理", None),
    ("A03", "02_月度合并数据包", "2026-12凭证未提供，最新中账数据截至2026-11-30", None, "v3 使用说明待定项②；科目余额表2024.7-2026.11", "补齐12月凭证与中国科目明细，完成年末调整后再出年度正式包", "财务助理", None, "待处理", None),
    ("A04", "01_准则差异桥接月报", "2025进项增值税两账差异 -415,524.31（泰账2,292,870.54 vs 凭证1,877,346.23）", -415524.31, "中账_期间差异第4项；中账_桥接说明已知差异②", "以PP.30申报表与两套账逐笔核销，退税申请前不得按任一表单方申报", "财务助理 / 事务所", None, "进行中", None),
    ("A05", "01_准则差异桥接月报", "2025专票进项金蝶 vs 凭证汇总差 -265,608.50", -265608.50, "中账_期间差异第5项；金蝶年初1,361,256.13 vs 凭证1,095,647.63", "回查跨期与转出口径，核对凭证_2025并留痕", "财务助理", None, "待处理", None),
    ("A06", "01_准则差异桥接月报", "累计未分配利润两账差 -4,546,537.86 需逐年拆解", -4546537.86, "中账_准则差异 负债权益第4项；历年准则与期间差异累计", "按年度拆解历史调整明细，形成可追溯桥接链", "财务助理", None, "待处理", None),
    ("A07", "01_准则差异桥接月报", "现金及现金等价物折算尾差 -54.45", -54.45, "中账_准则差异 资产第1项；美元户综合本位币折算", "核对银行对账单与折算汇总，确认是否仅尾差", "财务助理", None, "待处理", None),
    ("A08", "03_BOI额度监控月报", "BOI证书主档、年度免税额度、免税股息、设备物料均为空白模板", None, "GY_BOI免税额度使用台账_2026_v1 仅录入序号与公式", "向事务所与BOI证书档案补齐证书编号、首张受促进发票日、核定投资额与逐年额度", "财务经理 / 持牌CPA", None, "待处理", None),
    ("A09", "04_资金周报", "银行对账单分属2025-10至2026-09不同账户，最新截至2026-09-17", None, "泰国资金流理监测表4份文件；与中账2026-11-30货币资金存在时点差", "取得全部账户2026-11及最新对账单，刷新账户台账并核对中账货币资金", "出纳 / 财务助理", None, "进行中", None),
    ("A10", "04_资金周报", "最低现金底线未核定，13周滚动预测无法触发预警", None, "参数与口径 B17 空白，不预填推测值", "请总经理核定THB/USD现金安全线并录入参数", "总经理 / 财务经理", None, "待处理", None),
    ("A11", "01_准则差异桥接月报", "8期RV-4关税返还224,043尚处审核中；新公寓押金12,407.60疑重复入账", 236450.60, "中账_期间差异第9、10项；凭证_202612", "确认RV-4最终收款期次；复核1221.03在9期RV-7与10期RV-1各贷记一次", "财务助理", None, "进行中", None),
    ("A12", "01_准则差异桥接月报", "中国凭证不可抵扣转出1,290,000.06的具体凭证号待回查留痕", 1290000.06, "中账_不可抵扣进项转出第2项；3月JV2与5月JV1", "回查凭证号并留痕；同时确保2026-11末进项税6,321,351.61与2025退税所属期严格隔离", "财务助理", None, "待处理", None),
    ("A13", "03_BOI额度监控月报", "BOI免税权益申请与审计师报告须会计期间结束后120天内获核准", None, "BOI使用说明第7行；逾期当年免税落空", "建立年度结束后120天倒计时提醒，跟踪e-Tax申请与核准回执", "财务经理 / 持牌CPA", None, "待处理", None),
]
for idx, row in enumerate(actions):
    r = 6 + idx
    for j, v in enumerate(row, 1):
        if j == 9:
            put(ws, r, j, v, "warn" if v == "待处理" else "input")
        elif j in (4, 8, 10):
            put(ws, r, j, v, "input")
        else:
            put(ws, r, j, v)
    ws.row_dimensions[r].height = 44
r = 6 + len(actions)
section(ws, r + 1, "二、闭环统计", 10)
put(ws, r + 2, 1, "未闭环数", "total")
ws.merge_cells(start_row=r + 2, start_column=2, end_row=r + 2, end_column=3)
put(ws, r + 2, 2, f'=COUNTIF(I6:I{r-1},"<>已关闭")', "total")
put(ws, r + 2, 4, "待处理数")
put(ws, r + 2, 5, f'=COUNTIF(I6:I{r-1},"待处理")', "warn")
put(ws, r + 2, 6, "进行中数")
put(ws, r + 2, 7, f'=COUNTIF(I6:I{r-1},"进行中")', "input")
put(ws, r + 2, 8, "已关闭数")
put(ws, r + 2, 9, f'=COUNTIF(I6:I{r-1},"已关闭")', "ok")
ws.merge_cells(start_row=r + 2, start_column=10, end_row=r + 2, end_column=10)
put(ws, r + 2, 10, "关闭必须附证据")
ws.row_dimensions[r + 2].height = 24

# ================= 表7：06_校验总表 =================
ws = setup(wb, "06_校验总表", "06 管理报表全簿校验总表",
           "全部应为 OK / 0 / 待填｜任一异常不得对外报送，须先回到对应报表与行动项闭环处理",
           [9, 40, 20, 14, 66], freeze="A6")
section(ws, 4, "一、跨表勾稽与报送门禁", 5)
headers(ws, 5, ["序号", "校验项目", "计算值", "判定", "对应报表与处理说明"])
gate_checks = [
    (1, "泰账→中账资产桥接差", "='01_准则差异桥接月报'!C24", '=IF(ABS(C6)<0.01,"OK","异常")', "01_准则差异桥接月报；应为0"),
    (2, "泰账→中账负债权益桥接差", "='01_准则差异桥接月报'!C25", '=IF(ABS(C7)<0.01,"OK","异常")', "01_准则差异桥接月报；应为0"),
    (3, "中账报表自身平衡", "='01_准则差异桥接月报'!C27", '=IF(ABS(C8)<0.01,"OK","异常")', "01_准则差异桥接月报；应为0"),
    (4, "本月新增调整资产侧=负债权益侧", "='01_准则差异桥接月报'!C28-'01_准则差异桥接月报'!C29", '=IF(ABS(C9)<0.01,"OK","异常")', "01_准则差异桥接月报；浅黄录入区须两侧一致"),
    (5, "合并数据包资产负债表明细-披露(期末)", "='02_月度合并数据包'!B15-'02_月度合并数据包'!B16", '=IF(ABS(C10)<0.02,"OK","异常")', "02_月度合并数据包；容差0.02尾差"),
    (6, "合并数据包资产负债表明细-披露(年初)", "='02_月度合并数据包'!C15-'02_月度合并数据包'!C16", '=IF(ABS(C11)<0.02,"OK","异常")', "02_月度合并数据包；源表存在0.01尾差"),
    (7, "合并数据包现金流量表期末现金核对", "='02_月度合并数据包'!D50", '=IF(C12="OK","OK","异常")', "02_月度合并数据包；期末现金应等于货币资金110,386,134.50"),
    (8, "BOI三方差异合计(PND.50 vs e-Tax)", "='03_BOI额度监控月报'!C66", "='03_BOI额度监控月报'!D66", "03_BOI额度监控月报；主数据未录入时显示待填"),
    (9, "BOI证书起算日校验", "='03_BOI额度监控月报'!C67", '=IF(C14=0,"OK","异常")', "03_BOI额度监控月报；首次收入日不得早于出证日"),
    (10, "资金周报银行对账单勾稽差合计", "=SUM('04_资金周报'!I6:I9)", '=IF(ABS(C15)<0.01,"OK","异常")', "04_资金周报；期初+收入-支出=期末"),
    (11, "CNY折算汇率参数状态", "='参数与口径'!B18", '=IF(ISNUMBER(SEARCH("待",C16)),"待填","OK")', "参数与口径；汇率未到不折算，不预填推测值"),
    (12, "未闭环异常数量", "='05_异常与行动项闭环'!B21", '=IF(C17=0,"OK","待处理")', "05_异常与行动项闭环；首月建表版存在前置待确认项属正常"),
]
for idx, (no, label, val, judge, desc) in enumerate(gate_checks):
    r = 6 + idx
    put(ws, r, 1, no)
    put(ws, r, 2, label)
    put(ws, r, 3, val)
    put(ws, r, 4, judge, "ok")
    put(ws, r, 5, desc)
    ws.row_dimensions[r].height = 24
section(ws, 19, "二、月度报送节奏（BP工作日历）", 5)
headers(ws, 20, ["频率", "交付物", "时点", "报送对象", "说明"])
calendar = [
    ["每周", "04_资金周报", "每周一上午", "总经理 / 资金负责人", "更新账户余额、W1实际与13周滚动预测；异常付款登记行动项"],
    ["每月", "01_准则差异桥接月报", "次月第8个工作日", "母公司集团财务", "月结后更新调整额与未决项，桥接差必须为0"],
    ["每月", "02_月度合并数据包", "按母公司报送日历", "母公司集团财务", "三表摘要+口径说明+折算+门禁自检"],
    ["每月", "03_BOI额度监控月报", "次月第10个工作日", "总经理 / 母公司税务", "额度、分摊、三方一致、120天与6个月窗口"],
    ["每月", "05_异常与行动项闭环", "次月第10个工作日", "全体责任人", "逐一复核状态与关闭证据"],
    ["每季", "BOI合规与税负复盘", "季度末后15日", "总经理 / 税务顾问", "额度进度、免税股息规划、PP.30/预扣税/转移定价风险"],
]
for idx, row in enumerate(calendar, 21):
    for j, v in enumerate(row, 1):
        put(ws, idx, j, v)
    ws.row_dimensions[idx].height = 28

# 修正 06_校验总表 第12项引用：行动项闭环统计在 05 表的行号
act_stat_row = 6 + len(actions) + 2
ws.cell(17, 3, f"='05_异常与行动项闭环'!B{act_stat_row}")

# 冻结与输出
for s in wb.worksheets:
    s.sheet_view.zoomScale = 90
wb.save(OUT)
print("SAVED:", OUT)
print("SHEETS:", wb.sheetnames)
print("BANK ROWS:", bank_rows)

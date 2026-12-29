# -*- coding: utf-8 -*-
"""静态公式检查 + 关键勾稽独立复算验证。"""
import re
import openpyxl

OUT = r"D:/Universal Space/Finance/01_WorkBuddy/04_财务账套/GY_泰国子公司管理报表_2026_v1_20261227.xlsx"
SRC = r"D:/Universal Space/Finance/01_WorkBuddy/04_财务账套/GY_泰国子公司财务账套_2025_v3_20261224.xlsx"

wb = openpyxl.load_workbook(OUT, data_only=False)
names = set(wb.sheetnames)
errors = []
formula_count = 0
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            v = c.value
            if isinstance(v, str) and v.startswith("="):
                formula_count += 1
                if "#REF" in v or "#NAME" in v or "IF(=" in v or "(=" in v or ",=" in v or "=IF(==" in v:
                    errors.append(f"{ws.title}!{c.coordinate}: 含错误语法/标记 {v}")
                if v.count("(") != v.count(")"):
                    errors.append(f"{ws.title}!{c.coordinate}: 括号不平衡 {v}")
                for ref in re.findall(r"'([^']+)'!", v):
                    if ref not in names:
                        errors.append(f"{ws.title}!{c.coordinate}: 引用不存在的工作表 {ref}")
print("公式总数:", formula_count)
print("静态公式错误:", len(errors))
for e in errors[:20]:
    print("  ", e)

def val(sheet, coord):
    v = wb[sheet][coord].value
    if isinstance(v, str) and v.startswith("=") and re.fullmatch(r"-?[\d.+\-*/ ]+", v[1:]):
        return eval(v[1:], {"__builtins__": {}}, {})
    return v

# 01 准则差异桥接复算
a_thai = sum(val("01_准则差异桥接月报", f"B{r}") for r in range(6, 12))
a_adj = sum(val("01_准则差异桥接月报", f"C{r}") for r in range(6, 12))
a_tgt = sum(val("01_准则差异桥接月报", f"E{r}") for r in range(6, 12))
l_thai = sum(val("01_准则差异桥接月报", f"B{r}") for r in range(16, 20))
l_adj = sum(val("01_准则差异桥接月报", f"C{r}") for r in range(16, 20))
l_tgt = sum(val("01_准则差异桥接月报", f"E{r}") for r in range(16, 20))
print("01 资产桥接差:", round(a_thai + a_adj - a_tgt, 4), "负债权益桥接差:", round(l_thai + l_adj - l_tgt, 4),
      "中账平衡:", round(a_tgt - l_tgt, 4))

# 02 合并数据包复算
b15 = sum(val("02_月度合并数据包", f"B{r}") or 0 for r in range(6, 15))
c15 = sum(val("02_月度合并数据包", f"C{r}") or 0 for r in range(6, 15))
e15 = sum(val("02_月度合并数据包", f"E{r}") or 0 for r in range(6, 15))
f15 = sum(val("02_月度合并数据包", f"F{r}") or 0 for r in range(6, 15))
b16, c16, e16, f16 = [val("02_月度合并数据包", x) for x in ("B16", "C16", "E16", "F16")]
print("02 资产负债明细-披露:", [round(x - y, 4) for x, y in [(b15, b16), (c15, c16), (e15, e16), (f15, f16)]])

def pl_sum(col):
    g = lambda r: val("02_月度合并数据包", f"{col}{r}") or 0
    return g(20) - g(21) - g(22) - g(23) - g(24) + g(26) + g(27) + g(28) - g(29) - g(30)
print("02 净利润公式复算:", round(pl_sum("B"), 2), round(pl_sum("C"), 2), "源表: 24859218.94 / -23195571.90")

def cf_sum(col):
    g = lambda r: val("02_月度合并数据包", f"{col}{r}") or 0
    op = sum(g(r) for r in range(35, 38)) - sum(g(r) for r in range(38, 42))
    inv = -g(42) + g(43) - g(44) + g(45)
    net = op + inv
    end = net + g(49)
    return op, inv, net, end
print("02 现金流复算:", [tuple(round(x, 2) for x in cf_sum(c)) for c in ("B", "C")],
      "期末应为 110386134.50 / 3070663.06")

# 04 银行勾稽
bank_diffs = []
for r in range(6, 10):
    e, f, g, h = [val("04_资金周报", f"{c}{r}") for c in ("E", "F", "G", "H")]
    bank_diffs.append(round(e + f - g - h, 4))
print("04 银行对账单勾稽差:", bank_diffs)

# 05 行动项
act_rows = [r for r in range(6, 40) if isinstance(val("05_异常与行动项闭环", f"A{r}"), str) and val("05_异常与行动项闭环", f"A{r}").startswith("A")]
print("05 行动项数量:", len(act_rows), "首末:", val("05_异常与行动项闭环", "A6"), val("05_异常与行动项闭环", f"A{act_rows[-1]}"))
print("05 未闭环统计格:", val("05_异常与行动项闭环", "B21"))

# 06 门禁引用检查
for r in range(6, 18):
    print("06 门禁", r - 5, val("06_校验总表", f"B{r}"), "|", val("06_校验总表", f"C{r}"), "|", val("06_校验总表", f"D{r}"))

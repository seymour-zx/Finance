# -*- coding: utf-8 -*-
"""独立重算工作簿内的 Excel 公式，验证 '录凭证->TB->三大报表' 公式链路真实成立。
不依赖 Excel/LibreOffice，自行实现最小公式引擎（SUM/SUMIFS/IF/ABS/+ - * / 比较、跨表引用、区间）。
"""
import re, os, openpyxl

FN = "泰国子公司财务套件_TFRS.xlsx"
wb = openpyxl.load_workbook(FN, data_only=False)

SHEETS = ["科目余额表TB", "序时账", "资产负债表", "利润表", "现金流量表"]
cellmap = {}
for s in SHEETS:
    ws = wb[s]
    d = {}
    for row in ws.iter_rows():
        for c in row:
            if c.value is not None:
                d[c.coordinate] = c.value
    cellmap[s] = d

CURSHEET = [None]
CURRENT = [None]

def col_to_num(col):
    n = 0
    for ch in col:
        n = n * 26 + (ord(ch) - 64)
    return n

def num_to_col(n):
    s = ""
    while n > 0:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s

def split_ref(ref):
    ref = ref.strip().replace("$", "")
    sheet = None
    if "!" in ref:
        sheet, ref = ref.split("!", 1)
        sheet = sheet.strip().strip("'").strip('"')
    m = re.match(r"^([A-Za-z]+)(\d+)$", ref)
    return sheet, m.group(1), int(m.group(2))

class RangeNode:
    def __init__(self, sheet, ca, ra, cb, rb):
        self.sheet = sheet
        self.ca, self.ra, self.cb, self.rb = ca, ra, cb, rb
        self.ncols = col_to_num(cb) - col_to_num(ca) + 1
        self.nrows = rb - ra + 1
        self.size = self.ncols * self.nrows
    def coord_at(self, idx):
        r = self.ra + idx // self.ncols
        c = col_to_num(self.ca) + (idx % self.ncols)
        return num_to_col(c), r
    def value_at(self, idx):
        col, row = self.coord_at(idx)
        return get_cell_value(self.sheet, col, row)
    def scalar(self):
        # 单单元格区间 -> 数值
        return self.value_at(0)
    def total(self):
        t = 0.0
        for i in range(self.size):
            v = self.value_at(i)
            if isinstance(v, (int, float)):
                t += v
        return t

def get_cell_value(sheet, col, row):
    raw = cellmap[sheet].get(f"{col}{row}", None)
    if raw is None:
        return 0.0
    if isinstance(raw, (int, float)):
        return float(raw)
    if isinstance(raw, str) and raw.startswith("="):
        prev = CURSHEET[0]; CURSHEET[0] = sheet
        v = eval_expr(raw[1:], sheet)
        CURSHEET[0] = prev
        if isinstance(v, RangeNode):
            return v.scalar()
        return v
    return raw  # 字符串（如账户名）

# ---------- 词法 ----------
def tokenize(s):
    toks = []; i = 0; n = len(s)
    while i < n:
        ch = s[i]
        if ch == " ": i += 1; continue
        if ch == "'":
            # 先尝试匹配 带引号工作表名的跨表引用： 'Sheet'!A1 或 'Sheet'!A1:B2
            m = re.match(r"^'[^']*'!(?:\$?[A-Za-z]+\$?\d+)(?::(?:\$?[A-Za-z]+\$?\d+))?", s[i:])
            if m:
                toks.append(("RANGE", m.group(0))); i += m.end(); continue
            j = i + 1; buf = ""
            while j < n and s[j] != ch: buf += s[j]; j += 1
            toks.append(("STR", buf)); i = j + 1; continue
        if ch in "\"" :
            j = i + 1; buf = ""
            while j < n and s[j] != ch: buf += s[j]; j += 1
            toks.append(("STR", buf)); i = j + 1; continue
        if ch.isdigit():
            j = i
            while j < n and (s[j].isdigit() or s[j] == "."): j += 1
            toks.append(("NUM", float(s[i:j]))); i = j; continue
        if ch.isalpha() or ch == "_":
            # 函数名？
            j = i
            while j < n and (s[j].isalnum() or s[j] in "._"): j += 1
            word = s[i:j]
            if j < n and s[j] == "(":
                toks.append(("FUNC", word)); i = j; continue
            # 引用/区间： sheet!A1 或 A1 或 sheet!A1:B2
            SHEET = r"(?:'[^']*'|\w+)!"
            CELL = r"\$?[A-Za-z]+\$?\d+"
            RPAT = r"^(?:" + SHEET + r")?" + CELL + r"(?::(?:" + SHEET + r")?" + CELL + r")?"
            m = re.match(RPAT, s[i:])
            if m and m.group(0):
                toks.append(("RANGE", m.group(0))); i = i + m.end(); continue
            toks.append(("WORD", word)); i = j; continue
        if ch in "+-*/()<>=,":
            toks.append(("OP", ch)); i += 1; continue
        i += 1
    return toks

# ---------- 递归下降 ----------
class P:
    def __init__(self, toks): self.t = toks; self.i = 0
    def peek(self): return self.t[self.i] if self.i < len(self.t) else (None, None)
    def next(self):
        v = self.t[self.i]; self.i += 1; return v
    def parse(self): return self.cmp()
    def cmp(self):
        left = self.add()
        while self.peek() in [("OP","<"),("OP",">"),("OP","=")]:
            op = self.next()[1]; right = self.add()
            a, b = as_num(left), as_num(right)
            if op=="<": left = a < b
            elif op==">": left = a > b
            elif op=="=": left = (a == b)
        return left
    def add(self):
        left = self.mul()
        while self.peek() in [("OP","+"),("OP","-")]:
            op=self.next()[1]; right=self.mul()
            a, b = as_num(left), as_num(right)
            left = a+b if op=="+" else a-b
        return left
    def mul(self):
        left = self.unary()
        while self.peek() in [("OP","*"),("OP","/")]:
            op=self.next()[1]; right=self.unary()
            a, b = as_num(left), as_num(right)
            left = a*b if op=="*" else a/b
        return left
    def unary(self):
        if self.peek()==("OP","-"): self.next(); return -self.unary()
        if self.peek()==("OP","+"): self.next(); return self.unary()
        return self.primary()
    def primary(self):
        typ, val = self.peek()
        if typ=="NUM": self.next(); return val
        if typ=="STR": self.next(); return val
        if typ=="OP" and val=="(":
            self.next(); v=self.parse(); self.next(); return v
        if typ=="FUNC":
            self.next(); self.next()  # (
            args = self.args()
            self.next()  # )
            return call_func(val, args)
        if typ=="RANGE":
            self.next(); return make_range(val)
        if typ=="WORD":
            self.next(); return val
        # 调试：打印上下文
        rest = " ".join(f"{t[0]}:{t[1]}" for t in self.t[self.i:self.i+4])
        raise Exception(f"无法解析 {typ} {val!r}  当前cell={CURRENT[0]}  剩余token={rest}")
    def args(self):
        out=[]
        if self.peek()==("OP",")"): return out
        out.append(self.parse())
        while self.peek()==("OP",","):
            self.next(); out.append(self.parse())
        return out

def make_range(ref):
    if ":" in ref:
        a, b = ref.split(":")
        sa, ca, ra = split_ref(a); sb, cb, rb = split_ref(b)
        sheet = sa or sb or CURSHEET[0]
        return RangeNode(sheet, ca, ra, cb, rb)
    sheet, col, row = split_ref(ref)
    sheet = sheet or CURSHEET[0]
    return RangeNode(sheet, col, row, col, row)

def as_num(x):
    if isinstance(x, RangeNode):
        return as_num(x.scalar())
    if isinstance(x, bool): return 1.0 if x else 0.0
    if x is None: return 0.0
    if isinstance(x, (int, float)): return float(x)
    if isinstance(x, str):
        try: return float(x)
        except:
            if CURRENT[0] and os.environ.get("VF_DEBUG"):
                print(f"[as_num] 非数字字符串参与运算: {x!r}  当前公式 cell={CURRENT[0]}")
            return 0.0
    return 0.0

def as_val(x):
    if isinstance(x, RangeNode): return x.scalar()
    return x

def match_crit(cval, crit):
    crit = as_val(crit)
    if isinstance(crit, str):
        if crit.startswith("<>") : return str(cval) != crit[2:]
        if crit.startswith(">="): return as_num(cval) >= float(crit[2:])
        if crit.startswith("<="): return as_num(cval) <= float(crit[2:])
        if crit.startswith(">") : return as_num(cval) > float(crit[1:])
        if crit.startswith("<") : return as_num(cval) < float(crit[1:])
        return str(cval) == crit
    return cval == crit

def call_func(name, args):
    name = name.upper()
    if name == "SUM":
        total = 0.0
        for a in args:
            if isinstance(a, RangeNode): total += a.total()
            else: total += as_num(a)
        return total
    if name == "SUMIFS":
        if CURRENT[0] and os.environ.get("VF_DEBUG"):
            print(f"[SUMIFS] cell={CURRENT[0]} nargs={len(args)} types={[type(a).__name__ for a in args]}")
        sum_r = args[0]
        pairs = args[1:]
        total = 0.0
        for idx in range(sum_r.size):
            ok = True
            for k in range(0, len(pairs), 2):
                crit_r = pairs[k]; crit = pairs[k+1]
                cval = crit_r.value_at(idx)
                if not match_crit(cval, crit):
                    ok = False; break
            if ok:
                v = sum_r.value_at(idx)
                if isinstance(v, (int, float)): total += v
        return total
    if name == "IF":
        return args[1] if as_num(args[0]) else args[2]
    if name == "ABS":
        return abs(as_num(args[0]))
    raise Exception("未知函数 " + name)

def eval_expr(formula, sheet):
    CURSHEET[0] = sheet
    CURRENT[0] = (sheet, formula)
    return P(tokenize(formula)).parse()

def ev(sheet, cell):
    raw = cellmap[sheet].get(cell, None)
    if raw is None: return 0.0
    if isinstance(raw, (int, float)): return float(raw)
    if isinstance(raw, str) and raw.startswith("="):
        r = eval_expr(raw[1:], sheet)
        return r.scalar() if isinstance(r, RangeNode) else r
    return raw

# ---------- 验证 ----------
bs_asset = ev("资产负债表", "B22")
bs_le    = ev("资产负债表", "E26")
bs_le_b  = ev("资产负债表", "F26")
bs_check = ev("资产负债表", "B27")
is_ni    = ev("利润表", "B19")
is_check = ev("利润表", "B23")
cf_end   = ev("现金流量表", "C30")
cf_check = ev("现金流量表", "C31")
tb_cash  = ev("科目余额表TB", "E5")
# 未分配利润（资产负债表）：期末 E24 / 期初 F24
re_e = ev("资产负债表", "E24")
re_f = ev("资产负债表", "F24")
DIVIDEND = 1_000_000.0
# 净利润 = 未分配利润(期末-期初) + 已分配股利
ni_from_re = (re_e - re_f) + DIVIDEND
re_tie_ok = abs(is_ni - ni_from_re) < 1.0

print("="*64)
print(f"资产负债表 资产总计(B22)            = {bs_asset:,.2f}")
print(f"资产负债表 负债权益总计(E26,期末)  = {bs_le:,.2f}")
print(f"资产负债表 负债权益总计(F26,期初)  = {bs_le_b:,.2f}")
print(f"资产负债表 勾稽校验(B27)           = {bs_check!r}")
print(f"利润表 净利润(B19)                = {is_ni:,.2f}")
print(f"利润表 勾稽校验(B23)              = {is_check!r}")
print(f"现金流量表 期末现金(C30)          = {cf_end:,.2f}")
print(f"现金流量表 勾稽校验(C31)          = {cf_check!r}")
print(f"TB 货币资金期末(E5)               = {tb_cash:,.2f}")
print("-"*64)
print(f"未分配利润 期末(E24)              = {re_e:,.2f}")
print(f"未分配利润 期初(F24)              = {re_f:,.2f}")
print(f"由未分配利润推算净利润(增额+股利) = {ni_from_re:,.2f}")
print(f"利润表↔未分配利润 勾稽            = {'OK' if re_tie_ok else 'ERR'}")
print("="*64)
ok = (abs(bs_asset - bs_le) < 1.0 and bs_check == "平衡 OK"
      and is_check == "OK" and cf_check == "OK"
      and abs(cf_end - tb_cash) < 1.0 and re_tie_ok)
print("公式链路验证:", "✅ 全部通过（Excel 公式重算结果自洽）" if ok else "❌ 存在异常")

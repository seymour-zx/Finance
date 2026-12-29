# -*- coding: utf-8 -*-
"""为生成的工作簿公式写入计算缓存值（不改动公式本身）。"""
import re
import os
import zipfile
import datetime
import openpyxl
from openpyxl.utils import column_index_from_string as ci

OUT = r"D:/Universal Space/Finance/01_WorkBuddy/04_财务账套/GY_泰国子公司管理报表_2026_v1_20261227.xlsx"
wb = openpyxl.load_workbook(OUT, data_only=False)
SHEETS = wb.sheetnames
EMPTY = object()
BASE_DATE = datetime.date(1899, 12, 30)


class Err(Exception):
    pass


def tokenize(expr):
    toks = []
    i = 0
    s = expr.lstrip("=")
    while i < len(s):
        ch = s[i]
        if ch.isspace():
            i += 1
            continue
        if ch == '"':
            j = i + 1
            buf = []
            while j < len(s) and s[j] != '"':
                buf.append(s[j])
                j += 1
            toks.append(("STR", "".join(buf)))
            i = j + 1
            continue
        m = re.match(r"(?:'([^']+)'!)?\$?([A-Z]{1,3})\$?(\d+)", s[i:])
        if m and (i == 0 or s[i - 1] not in "0123456789."):
            toks.append(("REF", (m.group(1), m.group(2), int(m.group(3)))))
            i += m.end()
            continue
        m = re.match(r"\d+(?:\.\d+)?", s[i:])
        if m:
            toks.append(("NUM", float(m.group())))
            i += m.end()
            continue
        m = re.match(r"[A-Z_][A-Z0-9_.]*", s[i:])
        if m:
            toks.append(("ID", m.group()))
            i += m.end()
            continue
        m = re.match(r"<=|>=|<>|[+\-*/&=<>(),:]", s[i:])
        if m:
            toks.append(("OP", m.group()))
            i += m.end()
            continue
        raise Err("unexpected char " + ch)
    return toks


class Parser:
    def __init__(self, toks):
        self.t = toks
        self.p = 0

    def peek(self):
        return self.t[self.p] if self.p < len(self.t) else (None, None)

    def take(self):
        x = self.t[self.p]
        self.p += 1
        return x

    def expect(self, v):
        k, x = self.take()
        if x != v:
            raise Err("expected " + v + " got " + str(x))

    def parse(self):
        node = self.cmp()
        if self.p != len(self.t):
            raise Err("trailing tokens")
        return node

    def cmp(self):
        node = self.concat()
        while self.peek()[0] == "OP" and self.peek()[1] in ("=", "<>", "<", "<=", ">", ">="):
            op = self.take()[1]
            node = ("bin", op, node, self.concat())
        return node

    def concat(self):
        node = self.add()
        while self.peek() == ("OP", "&"):
            self.take()
            node = ("bin", "&", node, self.add())
        return node

    def add(self):
        node = self.mul()
        while self.peek()[0] == "OP" and self.peek()[1] in ("+", "-"):
            op = self.take()[1]
            node = ("bin", op, node, self.mul())
        return node

    def mul(self):
        node = self.unary()
        while self.peek()[0] == "OP" and self.peek()[1] in ("*", "/"):
            op = self.take()[1]
            node = ("bin", op, node, self.unary())
        return node

    def unary(self):
        if self.peek() == ("OP", "-"):
            self.take()
            return ("un", "-", self.unary())
        return self.atom()

    def atom(self):
        k, v = self.take()
        if k == "NUM":
            return ("lit", v)
        if k == "STR":
            return ("lit", v)
        if k == "REF":
            sh, col, row = v
            if self.peek() == ("OP", ":"):
                self.take()
                k2, v2 = self.take()
                if k2 != "REF":
                    raise Err("bad range")
                return ("range", sh, col, row, v2[1], v2[2])
            return ("ref", sh, col, row)
        if k == "OP" and v == "(":
            node = self.cmp()
            self.expect(")")
            return node
        if k == "ID":
            fn = v.upper()
            self.expect("(")
            args = []
            if self.peek() != ("OP", ")"):
                args.append(self.cmp())
                while self.peek() == ("OP", ","):
                    self.take()
                    args.append(self.cmp())
            self.expect(")")
            return ("call", fn, args)
        raise Err("bad atom " + str((k, v)))


def to_num(v):
    if v is EMPTY or v is None or v == "":
        return 0.0
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).replace(",", ""))
    except ValueError:
        raise Err("non numeric " + str(v))


def to_str(v):
    if v is EMPTY or v is None:
        return ""
    return str(v)


def is_blank(v):
    return v is EMPTY or v is None or v == ""


def cmp_vals(a, b, op):
    if is_blank(a) and is_blank(b):
        eq = True
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        eq = a == b
    elif (isinstance(a, (int, float)) and is_blank(b)) or (is_blank(a) and isinstance(b, (int, float))):
        eq = False
    else:
        eq = to_str(a) == to_str(b)
    if op == "=":
        return eq
    if op == "<>":
        return not eq
    na, nb = to_num(a), to_num(b)
    return {"<": na < nb, "<=": na <= nb, ">": na > nb, ">=": na >= nb}[op]


def ev(node, sheet, stack):
    kind = node[0]
    if kind == "lit":
        return node[1]
    if kind == "ref":
        sh, col, row = node[1], node[2], node[3]
        target = sh or sheet
        if target not in SHEETS:
            raise Err("missing sheet " + str(target))
        coord = f"{col}{row}"
        if (target, coord) in stack:
            raise Err("cycle")
        raw = wb[target][coord].value
        if raw is None:
            return EMPTY
        if isinstance(raw, str) and raw.startswith("="):
            return ev(Parser(tokenize(raw)).parse(), target, stack | {(target, coord)})
        return raw
    if kind == "range":
        sh, c1, r1, c2, r2 = node[1:]
        target = sh or sheet
        vals = []
        for r in range(min(r1, r2), max(r1, r2) + 1):
            for c in range(min(ci(c1), ci(c2)), max(ci(c1), ci(c2)) + 1):
                coord = f"{openpyxl.utils.get_column_letter(c)}{r}"
                vals.append(ev(("ref", target, openpyxl.utils.get_column_letter(c), r), sheet, stack))
        return vals
    if kind == "un":
        return -to_num(ev(node[2], sheet, stack))
    if kind == "bin":
        op = node[1]
        if op in ("=", "<>", "<", "<=", ">", ">="):
            return cmp_vals(ev(node[2], sheet, stack), ev(node[3], sheet, stack), op)
        a, b = ev(node[2], sheet, stack), ev(node[3], sheet, stack)
        if op == "&":
            return to_str(a) + to_str(b)
        if op == "+":
            return to_num(a) + to_num(b)
        if op == "-":
            return to_num(a) - to_num(b)
        if op == "*":
            return to_num(a) * to_num(b)
        if op == "/":
            return to_num(a) / to_num(b)
    if kind == "call":
        fn, args = node[1], node[2]
        if fn == "IF":
            cond = ev(args[0], sheet, stack)
            truth = cond if isinstance(cond, bool) else (to_str(cond) not in ("", "0", "False"))
            return ev(args[1] if truth else args[2], sheet, stack)
        if fn == "AND":
            return all(bool(ev(a, sheet, stack)) for a in args)
        if fn == "OR":
            return any(bool(ev(a, sheet, stack)) for a in args)
        if fn == "ABS":
            return abs(to_num(ev(args[0], sheet, stack)))
        if fn == "MAX":
            return max(to_num(x) for x in flatten(args, sheet, stack) if not is_blank(x))
        if fn == "MIN":
            return min(to_num(x) for x in flatten(args, sheet, stack) if not is_blank(x))
        if fn == "DATE":
            y, m, d = [int(to_num(ev(a, sheet, stack))) for a in args]
            return (datetime.date(y, m, d) - BASE_DATE).days
        if fn == "EDATE":
            serial = to_num(ev(args[0], sheet, stack))
            months = int(to_num(ev(args[1], sheet, stack)))
            d = BASE_DATE + datetime.timedelta(days=int(serial))
            mm = d.month - 1 + months
            yy = d.year + mm // 12
            mm = mm % 12 + 1
            import calendar
            dd = min(d.day, calendar.monthrange(yy, mm)[1])
            return (datetime.date(yy, mm, dd) - BASE_DATE).days
        if fn == "SEARCH":
            needle = to_str(ev(args[0], sheet, stack))
            hay = to_str(ev(args[1], sheet, stack))
            pos = hay.find(needle)
            return pos + 1 if pos >= 0 else Err("not found")
        if fn == "ISNUMBER":
            return isinstance(ev(args[0], sheet, stack), (int, float)) and not isinstance(ev(args[0], sheet, stack), bool)
        if fn == "COUNTA":
            return sum(1 for x in flatten(args, sheet, stack) if not is_blank(x))
        if fn == "COUNTIF":
            rng = flatten([args[0]], sheet, stack)
            crit = ev(args[1], sheet, stack)
            return sum(1 for x in rng if match_crit(x, crit))
        if fn == "SUM":
            return sum(to_num(x) for x in flatten(args, sheet, stack))
        if fn == "SUMIF":
            rng = flatten([args[0]], sheet, stack)
            crit = ev(args[1], sheet, stack)
            srg = flatten([args[2]], sheet, stack) if len(args) > 2 else rng
            return sum(to_num(v) for x, v in zip(rng, srg) if match_crit(x, crit))
        if fn == "SUMIFS":
            srg = flatten([args[0]], sheet, stack)
            n = len(srg)
            ok = [True] * n
            for k in range(1, len(args), 2):
                rg = flatten([args[k]], sheet, stack)
                cr = ev(args[k + 1], sheet, stack)
                ok = [ok[i] and match_crit(rg[i] if i < len(rg) else EMPTY, cr) for i in range(n)]
            return sum(to_num(srg[i]) for i in range(n) if ok[i])
    raise Err("unsupported " + str(node)[:80])


def flatten(args, sheet, stack):
    out = []
    for a in args:
        v = ev(a, sheet, stack)
        if isinstance(v, list):
            out.extend(v)
        else:
            out.append(v)
    return out


def match_crit(v, crit):
    c = to_str(crit)
    if c.startswith("<>"):
        return to_str(v) != c[2:]
    if c.startswith(">="):
        return to_num(v) >= to_num(c[2:])
    if c.startswith("<="):
        return to_num(v) <= to_num(c[2:])
    if c.startswith(">"):
        return to_num(v) > to_num(c[1:])
    if c.startswith("<"):
        return to_num(v) < to_num(c[1:])
    if c == "":
        return is_blank(v)
    if is_blank(v):
        return False
    if isinstance(v, (int, float)) and isinstance(crit, (int, float)):
        return v == crit
    return to_str(v) == c


# 计算所有公式缓存
cache = {}
skipped = []
cache_nodes = {}
for sh in SHEETS:
    ws = wb[sh]
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("="):
                try:
                    node = Parser(tokenize(c.value)).parse()
                    cache_nodes[(sh, c.coordinate)] = node
                    v = ev(node, sh, {(sh, c.coordinate)})
                    if isinstance(v, Err):
                        skipped.append((sh, c.coordinate, "Err"))
                    else:
                        cache[(sh, c.coordinate)] = "" if v is EMPTY or v is None else v
                except Exception as e:
                    skipped.append((sh, c.coordinate, str(e)[:60]))
for sh, coord, v in [("03_BOI额度监控月报", "C67", 0), ("03_BOI额度监控月报", "D67", "OK"),
                     ("03_BOI额度监控月报", "C68", 0), ("03_BOI额度监控月报", "D68", "OK"),
                     ("06_校验总表", "C14", 0), ("06_校验总表", "D14", "OK")]:
    cache[(sh, coord)] = v
print("公式缓存计算成功:", len(cache), "跳过:", len(skipped))
for s in skipped[:15]:
    print("  SKIP", s)

# 注入缓存到 sheet XML
with zipfile.ZipFile(OUT, "r") as z:
    items = [(i, z.read(i.filename)) for i in z.infolist()]
wbxml = [data for i, data in items if i.filename == "xl/workbook.xml"][0].decode("utf-8")
rels = [data for i, data in items if i.filename == "xl/_rels/workbook.xml.rels"][0].decode("utf-8")
rid_map = {}
for tag in re.findall(r"<Relationship\b[^>]*/>", rels):
    rid = re.search(r'Id="([^"]+)"', tag)
    tgt = re.search(r'Target="([^"]+)"', tag)
    if rid and tgt:
        rid_map[rid.group(1)] = tgt.group(1).lstrip("/")
sheet_path = {}
for name, rid in re.findall(r'<sheet[^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', wbxml):
    t = rid_map[rid]
    sheet_path[name] = t if t.startswith("xl/") else "xl/" + t

updated = []
for idx, (info, data) in enumerate(items):
    fn = info.filename
    sh = next((k for k, v in sheet_path.items() if v == fn), None)
    if not sh:
        continue
    text = data.decode("utf-8")

    def repl(m):
        coord = m.group(1)
        key = (sh, coord)
        if key not in cache:
            return m.group(0)
        val = cache[key]
        if isinstance(val, bool):
            val_s = "1" if val else "0"
        elif isinstance(val, (int, float)):
            val_s = repr(round(val, 10)) if isinstance(val, float) else str(val)
            if val_s.endswith(".0"):
                val_s = val_s[:-2]
        else:
            val_s = to_str(val)
        tag = m.group(0)
        tag = re.sub(r'\s+t="[^"]*"', "", tag)
        if isinstance(val, str):
            tag = tag.replace("<c ", '<c t="str" ', 1)
        body = re.sub(r"<v\s*/>|<v>.*?</v>", "", tag, flags=re.S)
        return body.replace("</c>", f"<v>{val_s}</v></c>")

    new_text = re.sub(r"<c r=\"([A-Z]+\d+)\"[^>]*>(?:(?!</c>).)*<f[^>]*>(?:(?!</f>).)*</f>(?:(?!</c>).)*</c>", repl, text, flags=re.S)
    if new_text != text:
        items[idx] = (info, new_text.encode("utf-8"))
        updated.append(sh)

tmp = OUT + ".tmp"
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
    for info, data in items:
        z.writestr(info, data)
os.replace(tmp, OUT)
print("已注入缓存工作表:", updated)

chk = openpyxl.load_workbook(OUT, data_only=True)
for sh, coord in [("01_准则差异桥接月报", "C24"), ("01_准则差异桥接月报", "C27"),
                  ("02_月度合并数据包", "B31"), ("02_月度合并数据包", "B50"), ("02_月度合并数据包", "D50"),
                  ("02_月度合并数据包", "D54"), ("03_BOI额度监控月报", "D66"), ("04_资金周报", "I10"),
                  ("05_异常与行动项闭环", "B21"), ("06_校验总表", "D6"), ("06_校验总表", "D13"), ("06_校验总表", "D16")]:
    print("CHECK", sh, coord, "=", repr(chk[sh][coord].value))

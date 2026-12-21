# -*- coding: utf-8 -*-
"""在原表上: (1)补K列21行 (2)追加旧COA独有6列 (3)重建'使用说明'sheet, 保证零信息丢失"""
import json, re, os, shutil, zipfile
from xml.sax.saxutils import escape, unescape

BASE = r"C:/Universal Space/Finance/04_科目与规则"
REF = BASE + r"/.GY_泰国子公司财务全套_2025_v1_含COA·账务·报表·审计·结账_20261218.ref"
TARGET = BASE + r"/GY_泰国子公司财务全套_2025_v1_含COA·账务·报表·审计·结账_20261218.xlsx"
TMP = REF + "/_merged_tmp.xlsx"

M = json.load(open(REF + "/merge.json", encoding="utf-8"))
OLD = json.load(open(REF + "/old.json", encoding="utf-8"))
COLS = M["cols"]          # [(新列字母, 旧列字母, 标题)]
ROWS = M["rows"]          # 257行, 含 row/code/M..R
KFIX = {x["row"]: x["val"] for x in M["kfix"]}

# 备份当前文件(工作空间内, 便于回退)
shutil.copyfile(TARGET, REF + "/backup_before_merge.xlsx")

zin = zipfile.ZipFile(TARGET)
parts = {i.filename: zin.read(i.filename) for i in zin.infolist()}
infos = zin.infolist()
zin.close()

ss = parts["xl/sharedStrings.xml"].decode("utf-8")
sx = parts["xl/worksheets/sheet1.xml"].decode("utf-8")

# ---------- sharedStrings: 建索引并按需追加 ----------
si_texts = []
for m in re.finditer(r"<si>([\s\S]*?)</si>", ss):
    t = "".join(re.findall(r"<t[^>]*>([\s\S]*?)</t>", m.group(1)))
    si_texts.append(unescape(t, {"&#10;": "\n"}))
idx = {t: i for i, t in enumerate(si_texts)}
new_items = []
def sidx(text):
    if text in idx: return idx[text]
    i = len(si_texts) + len(new_items)
    idx[text] = i
    new_items.append(text)
    return i

def ccell(ref, style, text):
    if not text:
        return '<c r="%s" s="%s" t="s"/>' % (ref, style)
    return '<c r="%s" s="%s" t="s"><v>%d</v></c>' % (ref, style, sidx(text))

# 预分配表头索引(保证顺序)
HEADERS = [(nc, title) for nc, oc, title in COLS]
for nc, title in HEADERS: sidx(title)
for x in KFIX.values(): sidx(x)

# ---------- 逐行改写 sheet1 ----------
refcount = [0]
count = [0]
def fix_row(m):
    count[0] += 1
    open_tag, rstr, body, close_tag = m.group(1), m.group(2), m.group(3), m.group(4)
    r = int(rstr)
    # 补 K 列
    if r in KFIX:
        pat = r'(<c r="K%d"[^>]*?)\s*/>' % r
        new, n = re.subn(pat, lambda mm: mm.group(1) + '><v>%d</v></c>' % sidx(KFIX[r]), body, count=1)
        if n != 1: raise RuntimeError("K列自闭合单元格未找到 row=%d" % r)
        body = new
    # 追加 6 列
    if r == 1:
        cells = "".join(ccell(nc + "1", "5", title) for nc, title in HEADERS)
    else:
        d = by_row.get(r)
        if d is None: raise RuntimeError("row %d 无素材" % r)
        cells = "".join(ccell(nc + str(r), "9", d[nc]) for nc, oc, title in COLS)
        refcount[0] += sum(1 for nc, oc, title in COLS if d[nc])
    body += cells
    open_tag = re.sub(r'spans="\d+:\d+"', 'spans="1:18"', open_tag)
    return open_tag + body + close_tag

by_row = {d["row"]: d for d in ROWS}
sx2, nrows = re.subn(r'(<row r="(\d+)"[^>]*>)([\s\S]*?)(</row>)', fix_row, sx)
if nrows != 258: raise RuntimeError("行数异常: %d (应258)" % nrows)

# 结构标签
sx2 = sx2.replace('<dimension ref="L258"/>', '<dimension ref="A1:R258"/>', 1)
sx2 = re.sub(r'<autoFilter ref="A1:L258"\s*/>', '<autoFilter ref="A1:R258"/>', sx2, count=1)
widths = [18, 36, 20, 30, 32, 40]
newcols = "".join('<col min="%d" max="%d" width="%d" customWidth="1"/>' % (13 + i, 13 + i, w)
                 for i, w in enumerate(widths))
sx2 = sx2.replace('</cols>', newcols + '</cols>', 1)
if 'ref="A1:R258"' not in sx2 or 'spans="1:18"' not in sx2: raise RuntimeError("结构替换失败")
parts["xl/worksheets/sheet1.xml"] = sx2.encode("utf-8")

# ---------- sharedStrings 写回 ----------
sis = "".join('<si><t>%s</t></si>' % escape(t).replace("\n", "&#10;") for t in new_items)
ss2 = ss.replace('</sst>', sis + '</sst>', 1)
old_count = int(re.search(r'count="(\d+)"', re.search(r'<sst[^>]*>', ss2).group()).group(1))
old_uniq = int(re.search(r'uniqueCount="(\d+)"', re.search(r'<sst[^>]*>', ss2).group()).group(1))
new_refs = 6 + refcount[0] + len(KFIX)
ss2 = re.sub(r'(<sst[^>]*?)count="\d+"', lambda mm: mm.group(1) + 'count="%d"' % (old_count + new_refs), ss2, count=1)
ss2 = re.sub(r'(<sst[^>]*?)uniqueCount="\d+"', lambda mm: mm.group(1) + 'uniqueCount="%d"' % (old_uniq + len(new_items)), ss2, count=1)
parts["xl/sharedStrings.xml"] = ss2.encode("utf-8")

# ---------- 新建 '使用说明' sheet (inlineStr, 不依赖styles索引) ----------
US = OLD["使用说明"]
rows_xml = []
for n in range(1, 22):
    d = US.get(str(n), {})
    cells = ""
    for col in ("A", "B"):
        v = (d.get(col) or "").strip()
        if v:
            cells += '<c r="%s%d" t="inlineStr"><is><t>%s</t></is></c>' % (col, n, escape(v))
    rows_xml.append('<row r="%d" spans="1:2">%s</row>' % (n, cells) if cells else '<row r="%d"></row>' % n)
sheet2 = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
          '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
          '<dimension ref="A1:B21"/><sheetViews><sheetView workbookViewId="0"/></sheetViews>'
          '<sheetFormatPr defaultRowHeight="15"/><cols>'
          '<col min="1" max="1" width="24" customWidth="1"/>'
          '<col min="2" max="2" width="100" customWidth="1"/></cols>'
          '<sheetData>' + "".join(rows_xml) + '</sheetData></worksheet>')
parts["xl/worksheets/sheet2.xml"] = sheet2.encode("utf-8")

# ---------- 包级引用更新 ----------
wb = parts["xl/workbook.xml"].decode("utf-8")
wb = wb.replace('</sheets>', '<sheet name="使用说明" sheetId="2" r:id="rId5"/></sheets>', 1)
parts["xl/workbook.xml"] = wb.encode("utf-8")

rels = parts["xl/_rels/workbook.xml.rels"].decode("utf-8")
rels = rels.replace('</Relationships>',
    '<Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml" /></Relationships>', 1)
parts["xl/_rels/workbook.xml.rels"] = rels.encode("utf-8")

ct = parts["[Content_Types].xml"].decode("utf-8")
ct = ct.replace('</Types>',
    '<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>', 1)
parts["[Content_Types].xml"] = ct.encode("utf-8")

# ---------- 写出 ----------
zout = zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED)
for info in infos:
    zout.writestr(info, parts[info.filename])
zout.writestr("xl/worksheets/sheet2.xml", parts["xl/worksheets/sheet2.xml"], zipfile.ZIP_DEFLATED)
zout.close()

# 基本自检
z = zipfile.ZipFile(TMP)
bad = z.testzip()
print("zip自检:", bad or "OK")
print("改写行数:", nrows, "| K列补:", len(KFIX), "| 新增共享字符串:", len(new_items),
      "| 新增引用:", new_refs)
print("新列非空引用:", refcount[0], "/", 257 * 6)
print("使用说明行:", len(rows_xml))
print("TMP:", TMP, os.path.getsize(TMP), "bytes")
z.close()

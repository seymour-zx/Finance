import pdfplumber, re, json

SRC = "2025 GY Journal.pdf"
date_re = re.compile(r'^\d{2}/\d{2}/\d{2}$')
jv_re = re.compile(r'^[A-Z]{2}\d{6,11}$')        # JV680101001 etc.
acct_re = re.compile(r'^\d{4}-\d{2}$')
num_re = re.compile(r'^-?[\d,]+\.\d{2}$')
thai_re = re.compile(r'[\u0E00-\u0E7F]')
DEBIT_X = 510  # x0 below this => debit column
AMOUNT_X_MIN = 450  # only numbers at/after this x0 are real column amounts
                    # (description may embed numbers like "14,585.76 USD*34.28")

def be_to_ce(yy):
    # yy is last 2 digits of Buddhist year (2568 -> 68)
    ce = 2500 + yy - 543
    return ce

rows = []
cur_date = ""
cur_jv = ""
cur_jvtype = ""
parse_errors = []

with pdfplumber.open(SRC) as pdf:
    for pno, page in enumerate(pdf.pages, 1):
        words = page.extract_words()
        # group by visual line (top coordinate)
        lines = {}
        for w in words:
            key = round(w['top'])
            lines.setdefault(key, []).append(w)
        for top in sorted(lines):
            toks = lines[top]
            txts = [w['text'] for w in toks]
            line = " ".join(txts).strip()
            if not line:
                continue
            # skip page header / separator / total / tax notes
            if line.startswith("GY SOLAR") or "Journal Listing by Date" in line \
               or line.startswith("Account No.") or line.startswith("Date From") \
               or set(line) <= set("- "):
                continue
            if txts[0] == "Total":
                continue
            if txts[0] == "Withholding" or txts[0] == "Paid" or line.startswith("Withholding Tax#"):
                continue
            # report footer (only at very end of PDF)
            if ("End of Report" in line or line.startswith("Report Total")
                    or line.startswith("Remark:") or line.startswith(">>>>")):
                continue
            # JOURNAL HEADER: date + journal no
            if date_re.match(txts[0]) and len(txts) > 1 and jv_re.match(txts[1]):
                cur_date = txts[0]
                cur_jv = txts[1]
                cur_jvtype = re.match(r'^[A-Z]{2}', cur_jv).group()
                continue
            # LINE ITEM: starts with account no
            if acct_re.match(txts[0]):
                acct = txts[0]
                # account name = all english tokens between account-no and first thai desc
                rest = toks[1:]
                dept = ""
                # split english account name vs thai description vs numbers
                acct_name_parts = []
                desc_parts = []
                nums = []  # (x0, value)
                for w in rest:
                    t = w['text']
                    if num_re.match(t) and w['x0'] >= AMOUNT_X_MIN:
                        nums.append((w['x0'], t))
                    elif thai_re.search(t):
                        desc_parts.append(t)
                    else:
                        acct_name_parts.append(t)
                acct_name = " ".join(acct_name_parts).strip()
                desc = " ".join(desc_parts).strip()
                debit = 0.0
                credit = 0.0
                if len(nums) == 0:
                    pass
                elif len(nums) == 1:
                    x0, v = nums[0]
                    val = float(v.replace(",", ""))
                    if x0 < DEBIT_X:
                        debit = val
                    else:
                        credit = val
                elif len(nums) == 2:
                    # already ordered by x0 asc
                    debit = float(nums[0][1].replace(",", ""))
                    credit = float(nums[1][1].replace(",", ""))
                else:
                    # more than 2 numbers: assume last two are debit/credit
                    debit = float(nums[-2][1].replace(",", ""))
                    credit = float(nums[-1][1].replace(",", ""))
                # parse date
                d, m, y = cur_date.split("/")
                ce = be_to_ce(int(y))
                iso = f"{ce:04d}-{int(m):02d}-{int(d):02d}"
                rows.append({
                    "date": iso,
                    "jv": cur_jv,
                    "jvtype": cur_jvtype,
                    "dept": dept,
                    "acct": acct,
                    "acct_name": acct_name,
                    "desc": desc,
                    "debit": debit,
                    "credit": credit,
                    "page": pno,
                })
            else:
                # possible continuation line of previous description (only genuine Thai wraps)
                if rows and thai_re.search(txts[0]) and not date_re.match(txts[0]):
                    rows[-1]["desc"] = (rows[-1]["desc"] + " " + line).strip()

print("TOTAL ROWS:", len(rows))
tot_d = sum(r["debit"] for r in rows)
tot_c = sum(r["credit"] for r in rows)
print("SUM DEBIT :", f"{tot_d:,.2f}")
print("SUM CREDIT:", f"{tot_c:,.2f}")
# distinct journal count
jvs = set(r["jv"] for r in rows)
print("DISTINCT JV:", len(jvs))
# date range
dates = sorted(r["date"] for r in rows)
print("DATE RANGE:", dates[0], "->", dates[-1])
# sample
for r in rows[:5]:
    print(r)
# save
with open("parsed_journal.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
print("saved parsed_journal.json")

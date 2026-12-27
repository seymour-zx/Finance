import io, json, os
from common import OUT, run

with open(OUT, encoding="utf-8") as f:
    state = json.load(f)
bt = state["base_token"]
FLOW = state["tables"]["资金流水台账"]
PAY = state["tables"]["收付款计划"]
did = state["dashboard_id"]

# ---------- 1. delete unwanted tables ----------
for tname in ["银行授信与融资", "远期结售汇台账"]:
    tid = state["tables"].get(tname)
    if not tid:
        continue
    res = run(["base", "+table-delete", "--base-token", bt, "--table-id", tid, "--yes", "--as", "user"], check=False)
    print("DELETE TABLE", tname, "ok" if res is not None else "fail")
    state["tables"].pop(tname, None)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(state, f, ensure_ascii=False, indent=2)

# ---------- 2. new fields on 资金流水台账 ----------
def num2():
    return {"type": "number", "style": {"type": "plain", "precision": 2, "thousands_separator": True}}

new_fields = [
    {"name": "收入金额", "type": "number", "style": {"type": "plain", "precision": 2, "thousands_separator": True}},
    {"name": "支出金额", "type": "number", "style": {"type": "plain", "precision": 2, "thousands_separator": True}},
    {"name": "余额", "type": "number", "style": {"type": "plain", "precision": 2, "thousands_separator": True}},
    {"name": "对方账户", "type": "text"},
    {"name": "凭证号", "type": "text"},
    {"name": "凭证类型", "type": "select", "options": [{"name": x} for x in
        ["银行收款", "银行付款", "转账", "手续费", "利息", "税费缴纳"]]},
    {"name": "来源", "type": "select", "options": [{"name": x} for x in ["银行流水导入", "手工登记"]]},
    {"name": "核对状态", "type": "select", "options": [{"name": x} for x in ["待核对", "已核对", "差异待查"]]},
    {"name": "入账", "type": "checkbox"},
    {"name": "自动编号", "type": "auto_number", "style": {"rules": [{"length": 4, "type": "incremental_number"}]}},
]

if not state.get("flow_fields_added"):
    for fld in new_fields:
        res = run(["base", "+field-create", "--base-token", bt, "--table-id", FLOW,
                   "--json", json.dumps([fld], ensure_ascii=False), "--as", "user"], check=False)
        print("FIELD", fld["name"], "ok" if res is not None else "fail")
    state["flow_fields_added"] = True
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

# ---------- 3. backfill statement-style values ----------
res = run(["base", "+record-list", "--base-token", bt, "--table-id", FLOW, "--page-size", "50", "--as", "user"])
rec_file = res.get("record_file") or res.get("data", {}).get("record_file")
rows = []
with io.open(rec_file, encoding="utf-8") as fh:
    for line in fh:
        rows.append(json.loads(line))

backfill = {
    "客户 A 出口货款回款|2026-10-08": {"余额": 462900, "凭证号": "记-2610-021", "凭证类型": ["银行收款"],
        "对方账户": "020-8-11432-7", "来源": ["银行流水导入"], "核对状态": ["已核对"], "入账": True},
    "供应商 T 原料采购付款|2026-10-26": {"余额": 4020000, "凭证号": "记-2610-048", "凭证类型": ["银行付款"],
        "对方账户": "045-1-90211-4", "来源": ["银行流水导入"], "核对状态": ["已核对"], "入账": True},
    "客户 B 内销货款回款|2026-11-05": {"余额": 9150000, "凭证号": "记-2611-007", "凭证类型": ["银行收款"],
        "对方账户": "101-2-77120-9", "来源": ["银行流水导入"], "核对状态": ["已核对"], "入账": True},
    "母公司往来款借入|2026-11-10": {"余额": 1075600, "凭证号": "记-2611-012", "凭证类型": ["银行收款"],
        "对方账户": "100-6-31200-1", "来源": ["银行流水导入"], "核对状态": ["已核对"], "入账": True},
    "供应商 P 辅料采购付款|2026-11-27": {"余额": 8241400, "凭证号": "记-2611-039", "凭证类型": ["银行付款"],
        "对方账户": "045-1-61553-8", "来源": ["银行流水导入"], "核对状态": ["已核对"], "入账": True},
    "客户 A 出口货款回款|2026-12-03": {"余额": 549320, "凭证号": "记-2612-005", "凭证类型": ["银行收款"],
        "对方账户": "020-8-11432-7", "来源": ["银行流水导入"], "核对状态": ["已核对"], "入账": True},
    "供应商 T 原料采购付款|2026-12-05": {"余额": 2533700, "凭证号": "记-2612-009", "凭证类型": ["银行付款"],
        "对方账户": "045-1-90211-4", "来源": ["银行流水导入"], "核对状态": ["已核对"], "入账": True},
    "二期产线设备尾款|2026-12-12": {"余额": 504320, "凭证号": "记-2612-016", "凭证类型": ["银行付款"],
        "对方账户": "402-9-88410-5", "来源": ["银行流水导入"], "核对状态": ["已核对"], "入账": True},
    "11 月增值税及附加缴纳|2026-12-15": {"余额": 8763550, "凭证号": "记-2612-019", "凭证类型": ["税费缴纳"],
        "对方账户": "税务局 PND30 专户", "来源": ["银行流水导入"], "核对状态": ["已核对"], "入账": True},
    "12 月工资及社保代扣代缴|2026-12-23": {"余额": 1286400, "凭证号": "记-2612-025", "凭证类型": ["转账"],
        "对方账户": "批量代发 186 笔", "来源": ["银行流水导入"], "核对状态": ["待核对"], "入账": False},
}

updates = {}
for r in rows:
    key = "%s|%s" % (r.get("摘要"), (r.get("交易日期") or "")[:10])
    bf = backfill.get(key)
    if not bf:
        print("no backfill for", key)
        continue
    payload = dict(bf)
    income = r.get("原币金额") if r.get("收支方向") == ["收入"] else 0
    expense = r.get("原币金额") if r.get("收支方向") == ["支出"] else 0
    payload["收入金额"] = income
    payload["支出金额"] = expense
    updates[r["record_id"]] = payload

res = run(["base", "+record-batch-update", "--base-token", bt, "--table-id", FLOW,
           "--json", json.dumps({"update_records": updates}, ensure_ascii=False), "--as", "user"])
print("BACKFILL", len(updates), json.dumps(res.get("data", {}), ensure_ascii=False)[:300])

# ---------- 4. rewrite 折泰铢 to statement model ----------
res = run(["base", "+field-list", "--base-token", bt, "--table-id", FLOW, "--as", "user"])
flds = res.get("data", {}).get("fields", [])
by_name = {f["name"]: f for f in flds}
target = by_name["折泰铢"]
if "收入金额" in target.get("expression", ""):
    print("formula already updated")
else:
    run(["base", "+field-update", "--base-token", bt, "--table-id", FLOW, "--field-id", target["id"], "--yes",
         "--i-have-read-guide", "--as", "user",
         "--json", json.dumps({"name": "折泰铢", "type": "formula",
                               "expression": "([收入金额]-[支出金额])*[汇率]"}, ensure_ascii=False)])
    print("formula updated")

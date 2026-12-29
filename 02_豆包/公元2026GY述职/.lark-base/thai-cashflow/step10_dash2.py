import json
from common import OUT, run

with open(OUT, encoding="utf-8") as f:
    state = json.load(f)
bt = state["base_token"]
FLOW = state["tables"]["资金流水台账"]
PAY = state["tables"]["收付款计划"]
did = state["dashboard_id"]
B = state["blocks"]

# ---------- 1. 收/支折泰铢公式字段 ----------
if not state.get("cashfx_fields"):
    for fld in [{"name": "收入折泰铢", "type": "formula", "expression": "[收入金额]*[汇率]"},
                {"name": "支出折泰铢", "type": "formula", "expression": "[支出金额]*[汇率]"}]:
        res = run(["base", "+field-create", "--base-token", bt, "--table-id", FLOW,
                   "--i-have-read-guide", "--json", json.dumps([fld], ensure_ascii=False), "--as", "user"],
                  check=False)
        print("FIELD", fld["name"], "ok" if res is not None else "fail")
    state["cashfx_fields"] = True
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

# ---------- 2. 仪表盘改造 ----------
updates = [
    (B["本月收入（折泰铢）"], "本月收入（折泰铢）",
     {"table_name": "资金流水台账", "series": [{"field_name": "收入折泰铢", "rollup": "SUM"}],
      "filter": {"conjunction": "and", "conditions": [
          {"field_name": "交易日期", "operator": "is", "value": ["CurrentMonth"]}]},
      "number_format": {"formatName": "digital", "precision": 0}}),
    (B["本月支出（折泰铢）"], "本月支出（折泰铢）",
     {"table_name": "资金流水台账", "series": [{"field_name": "支出折泰铢", "rollup": "SUM"}],
      "filter": {"conjunction": "and", "conditions": [
          {"field_name": "交易日期", "operator": "is", "value": ["CurrentMonth"]}]},
      "number_format": {"formatName": "digital", "precision": 0}}),
    (B["可用授信额度"], "逾期未收款",
     {"table_name": "收付款计划", "series": [{"field_name": "计划金额", "rollup": "SUM"}],
      "filter": {"conjunction": "and", "conditions": [
          {"field_name": "到期状态", "operator": "is", "value": "已逾期"},
          {"field_name": "计划类型", "operator": "is", "value": "收款"}]},
      "number_format": {"formatName": "digital", "precision": 0}}),
    (B["本月支出结构"], "本月支出结构",
     {"table_name": "资金流水台账", "series": [{"field_name": "支出折泰铢", "rollup": "SUM"}],
      "group_by": [{"field_name": "资金类别", "mode": "integrated",
                    "sort": {"type": "value", "order": "desc"}}],
      "filter": {"conjunction": "and", "conditions": [
          {"field_name": "支出金额", "operator": "isGreater", "value": 0},
          {"field_name": "交易日期", "operator": "is", "value": ["CurrentMonth"]}]}}),
    (B["近三月资金收支（折泰铢）"], "近三月资金净额（折泰铢）",
     {"table_name": "资金流水台账", "series": [{"field_name": "折泰铢", "rollup": "SUM"}],
      "group_by": [{"field_name": "所属月份", "mode": "integrated",
                    "sort": {"type": "group", "order": "asc"}}]}),
]

for bid, name, cfg in updates:
    res = run(["base", "+dashboard-block-update", "--base-token", bt, "--dashboard-id", did, "--block-id", bid,
               "--name", name, "--data-config", json.dumps(cfg, ensure_ascii=False), "--as", "user"], check=False)
    print("UPDATE", name, "ok" if res is not None else "fail")

# ---------- 3. 删除旧字段 ----------
if not state.get("old_fields_deleted"):
    res = run(["base", "+field-list", "--base-token", bt, "--table-id", FLOW, "--as", "user"])
    by_name = {f["name"]: f for f in res.get("data", {}).get("fields", [])}
    for old in ["原币金额", "收支方向"]:
        if old in by_name:
            r = run(["base", "+field-delete", "--base-token", bt, "--table-id", FLOW,
                     "--field-id", by_name[old]["id"], "--yes", "--as", "user"], check=False)
            print("DELETE FIELD", old, "ok" if r is not None else "fail")
    state["old_fields_deleted"] = True
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

# ---------- 4. 重新提交整盘布局 ----------
pos = {
    "本月收入（折泰铢）": (0, 0, 8, 6), "本月支出（折泰铢）": (8, 0, 8, 6),
    "待执行付款": (0, 6, 8, 6), "逾期未收款": (8, 6, 8, 6),
    "本月支出结构": (0, 12, 16, 12), "近三月资金净额（折泰铢）": (16, 0, 32, 24),
    "收付款计划明细": (0, 24, 48, 16),
}
layout = [{"block_id": bid, "x": pos[n][0], "y": pos[n][1], "w": pos[n][2], "h": pos[n][3]}
          for n, bid in B.items() if n in pos]
res = run(["base", "+dashboard-layout", "--base-token", bt, "--dashboard-id", did,
           "--layout", json.dumps(layout, ensure_ascii=False), "--as", "user"], check=False)
if res:
    print("LAYOUT", json.dumps(res.get("data", {}).get("layout"), ensure_ascii=False))

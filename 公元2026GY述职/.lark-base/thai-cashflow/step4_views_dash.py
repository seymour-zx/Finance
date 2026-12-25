import json
from common import OUT, run

with open(OUT, encoding="utf-8") as f:
    state = json.load(f)
bt = state["base_token"]
T = state["tables"]

# ---------- views on 收付款计划 ----------
if state.get("views"):
    print("views exist", state["views"])
    kanban_id = state["views"]["kanban"]
    cal_id = state["views"]["calendar"]
    views = []
else:
  res = run(["base", "+view-create", "--base-token", bt, "--table-id", T["收付款计划"],
           "--json", json.dumps([{"name": "处理状态看板", "type": "kanban"},
                                 {"name": "到期日历", "type": "calendar"}], ensure_ascii=False),
           "--as", "user"])
views = res.get("data", {}).get("views", [])
print("VIEWS", json.dumps(views, ensure_ascii=False)[:400])
by_name = {v.get("name"): v.get("id") or v.get("view_id") for v in views}
kanban_id = by_name.get("处理状态看板")
cal_id = by_name.get("到期日历")
state["views"] = {"kanban": kanban_id, "calendar": cal_id}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(state, f, ensure_ascii=False, indent=2)

run(["base", "+view-set-group", "--base-token", bt, "--table-id", T["收付款计划"], "--view-id", kanban_id,
     "--json", json.dumps({"group_config": [{"field": "处理状态", "desc": False}]}, ensure_ascii=False),
     "--as", "user"])
run(["base", "+view-set-timebar", "--base-token", bt, "--table-id", T["收付款计划"], "--view-id", cal_id,
     "--json", json.dumps({"start_time": "到期日", "end_time": "到期日", "title": "事项"}, ensure_ascii=False),
     "--as", "user"])
print("kanban/calendar configured")

# ---------- dashboard ----------
if not state.get("dashboard_id"):
    res = run(["base", "+dashboard-create", "--base-token", bt, "--name", "资金总览",
               "--theme-style", "SimpleBlue", "--as", "user"])
    did = res.get("data", {}).get("dashboard", {}).get("id") or res.get("data", {}).get("dashboard_id")
    state["dashboard_id"] = did
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
did = state["dashboard_id"]
print("DASHBOARD", did)

FLOW = "资金流水台账"
PAY = "收付款计划"
CRED = "银行授信与融资"

blocks = [
    ("本月收入（折泰铢）", "statistics",
     {"table_name": FLOW, "series": [{"field_name": "折泰铢", "rollup": "SUM"}],
      "filter": {"conjunction": "and", "conditions": [
          {"field_name": "收支方向", "operator": "is", "value": "收入"},
          {"field_name": "交易日期", "operator": "is", "value": ["CurrentMonth"]}]},
      "number_format": {"formatName": "digital", "precision": 0}}, (0, 0, 8, 6)),
    ("本月支出（折泰铢）", "statistics",
     {"table_name": FLOW, "series": [{"field_name": "折泰铢", "rollup": "SUM"}],
      "filter": {"conjunction": "and", "conditions": [
          {"field_name": "收支方向", "operator": "is", "value": "支出"},
          {"field_name": "交易日期", "operator": "is", "value": ["CurrentMonth"]}]},
      "number_format": {"formatName": "digital", "precision": 0}}, (8, 0, 8, 6)),
    ("待执行付款", "statistics",
     {"table_name": PAY, "series": [{"field_name": "计划金额", "rollup": "SUM"}],
      "filter": {"conjunction": "and", "conditions": [
          {"field_name": "计划类型", "operator": "is", "value": "付款"},
          {"field_name": "处理状态", "operator": "isNot", "value": "已完成"}]},
      "number_format": {"formatName": "digital", "precision": 0}}, (0, 6, 8, 6)),
    ("可用授信额度", "statistics",
     {"table_name": CRED, "series": [{"field_name": "可用额度", "rollup": "SUM"}],
      "number_format": {"formatName": "digital", "precision": 0}}, (8, 6, 8, 6)),
    ("本月支出结构", "pie",
     {"table_name": FLOW, "series": [{"field_name": "折泰铢", "rollup": "SUM"}],
      "group_by": [{"field_name": "资金类别", "mode": "integrated",
                    "sort": {"type": "value", "order": "desc"}}],
      "filter": {"conjunction": "and", "conditions": [
          {"field_name": "收支方向", "operator": "is", "value": "支出"},
          {"field_name": "交易日期", "operator": "is", "value": ["CurrentMonth"]}]}}, (0, 12, 16, 12)),
    ("近三月资金收支（折泰铢）", "column",
     {"table_name": FLOW, "series": [{"field_name": "折泰铢", "rollup": "SUM"}],
      "group_by": [{"field_name": "所属月份", "mode": "integrated", "sort": {"type": "group", "order": "asc"}}]},
     (16, 0, 32, 24)),
    ("收付款计划明细", "view",
     {"table_name": PAY, "view_type": "grid",
      "sort_by": [{"field_name": "到期日", "order": "asc"}],
      "visible_fields": ["事项", "计划类型", "币别", "计划金额", "到期日", "处理状态", "到期状态", "责任人"]},
     (0, 24, 48, 16)),
]

ids = state.get("blocks", {})
for name, btype, cfg, (x, y, w, h) in blocks:
    if name in ids:
        print("skip block", name)
        continue
    res = run(["base", "+dashboard-block-create", "--base-token", bt, "--dashboard-id", did,
               "--name", name, "--type", btype,
               "--data-config", json.dumps(cfg, ensure_ascii=False),
               "--position", json.dumps({"x": x, "y": y, "w": w, "h": h}),
               "--as", "user"])
    bid = res.get("data", {}).get("block", {}).get("block_id")
    ids[name] = bid
    state["blocks"] = ids
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    print("BLOCK", name, bid)

layout = []
for name, btype, cfg, (x, y, w, h) in blocks:
    layout.append({"block_id": ids[name], "x": x, "y": y, "w": w, "h": h})
res = run(["base", "+dashboard-layout", "--base-token", bt, "--dashboard-id", did,
           "--layout", json.dumps(layout, ensure_ascii=False), "--as", "user"])
print("LAYOUT", json.dumps(res.get("data", {}).get("layout"), ensure_ascii=False))
print("TIDIED", res.get("data", {}).get("tidied_block_ids"))

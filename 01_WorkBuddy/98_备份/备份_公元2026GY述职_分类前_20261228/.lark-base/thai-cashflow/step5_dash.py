import json
from common import OUT, run

with open(OUT, encoding="utf-8") as f:
    state = json.load(f)
bt = state["base_token"]
did = state["dashboard_id"]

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
    if ids.get(name):
        print("skip block", name, ids[name])
        continue
    res = run(["base", "+dashboard-block-create", "--base-token", bt, "--dashboard-id", did,
               "--name", name, "--type", btype,
               "--data-config", json.dumps(cfg, ensure_ascii=False),
               "--position", json.dumps({"x": x, "y": y, "w": w, "h": h}),
               "--as", "user"])
    d = res.get("data", {})
    bid = d.get("block", {}).get("block_id") or d.get("block_id")
    if not bid:
        print("NO ID", name, json.dumps(d, ensure_ascii=False)[:500])
        continue
    ids[name] = bid
    state["blocks"] = ids
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    print("BLOCK", name, bid)

layout = [{"block_id": ids[name], "x": x, "y": y, "w": w, "h": h}
          for name, btype, cfg, (x, y, w, h) in blocks if ids.get(name)]
if len(layout) == len(blocks):
    res = run(["base", "+dashboard-layout", "--base-token", bt, "--dashboard-id", did,
               "--layout", json.dumps(layout, ensure_ascii=False), "--as", "user"])
    print("LAYOUT", json.dumps(res.get("data", {}).get("layout"), ensure_ascii=False))
    print("TIDIED", res.get("data", {}).get("tidied_block_ids"))
else:
    print("incomplete blocks, skip layout")

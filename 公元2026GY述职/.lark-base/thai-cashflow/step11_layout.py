import json
from common import OUT, run

with open(OUT, encoding="utf-8") as f:
    state = json.load(f)
bt = state["base_token"]
did = state["dashboard_id"]
B = state["blocks"]
if "可用授信额度" in B:
    B["逾期未收款"] = B.pop("可用授信额度")
    state["blocks"] = B
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

pos = {
    "本月收入（折泰铢）": (0, 0, 8, 6), "本月支出（折泰铢）": (8, 0, 8, 6),
    "待执行付款": (0, 6, 8, 6), "逾期未收款": (8, 6, 8, 6),
    "本月支出结构": (0, 12, 16, 12), "近三月资金净额（折泰铢）": (16, 0, 32, 24),
    "收付款计划明细": (0, 24, 48, 16),
}
layout = [{"block_id": bid, "x": pos[n][0], "y": pos[n][1], "w": pos[n][2], "h": pos[n][3]}
          for n, bid in B.items() if n in pos]
print("layout blocks", len(layout), "of", len(B))
res = run(["base", "+dashboard-layout", "--base-token", bt, "--dashboard-id", did,
           "--layout", json.dumps(layout, ensure_ascii=False), "--as", "user"], check=False)
if res:
    print("LAYOUT", json.dumps(res.get("data", {}).get("layout"), ensure_ascii=False))
    print("TIDIED", res.get("data", {}).get("tidied_block_ids"))

for name, bid in B.items():
    res = run(["base", "+dashboard-block-get-data", "--base-token", bt, "--block-id", bid, "--as", "user"], check=False)
    if not res:
        print("---", name, "no data")
        continue
    print("---", name, json.dumps(res.get("data", {}), ensure_ascii=False)[:400])

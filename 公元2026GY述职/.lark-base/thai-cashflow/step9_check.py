import io, json
from common import OUT, run

with open(OUT, encoding="utf-8") as f:
    state = json.load(f)
bt = state["base_token"]
FLOW = state["tables"]["资金流水台账"]
PAY = state["tables"]["收付款计划"]

res = run(["base", "+record-list", "--base-token", bt, "--table-id", FLOW, "--page-size", "50", "--as", "user"])
rec_file = res.get("record_file") or res.get("data", {}).get("record_file")
with io.open(rec_file, encoding="utf-8") as fh:
    for line in fh:
        r = json.loads(line)
        print({k: r.get(k) for k in ["自动编号", "交易日期", "收入金额", "支出金额", "余额", "折泰铢", "凭证号", "凭证类型", "核对状态", "入账"]})

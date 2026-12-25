import json, io
from common import OUT, run

with open(OUT, encoding="utf-8") as f:
    state = json.load(f)
bt = state["base_token"]

for table, keys in [("收付款计划", ["事项", "到期日", "处理状态", "实际完成日", "到期状态"]),
                    ("月度资金计划与执行", ["计划项", "预算金额", "实际金额", "差异", "执行率"]),
                    ("银行授信与融资", ["授信项目", "授信额度", "已用额度", "可用额度", "额度使用率"]),
                    ("远期结售汇台账", ["合约编号", "签约金额", "已交割金额", "剩余未交割", "折泰铢锁定金额"])]:
    res = run(["base", "+record-list", "--base-token", bt, "--table-id", state["tables"][table],
               "--page-size", "20", "--as", "user"])
    d = res.get("data", {}) or res
    path = d.get("record_file")
    print("===", table, d.get("records_count"))
    if not path:
        print("no file", json.dumps(d, ensure_ascii=False)[:300])
        continue
    with io.open(path, encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            print("  ", {k: r.get(k) for k in keys})


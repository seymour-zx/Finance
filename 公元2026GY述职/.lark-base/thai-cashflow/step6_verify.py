import json
from common import OUT, run

with open(OUT, encoding="utf-8") as f:
    state = json.load(f)
bt = state["base_token"]

for name, bid in state["blocks"].items():
    try:
        res = run(["base", "+dashboard-block-get-data", "--base-token", bt, "--block-id", bid, "--as", "user"],
                  check=False)
    except SystemExit:
        print(name, "ERROR")
        continue
    if not res:
        print(name, "NOJSON")
        continue
    d = res.get("data", {})
    print("---", name, json.dumps(d, ensure_ascii=False)[:700])

import json
from common import OUT, TABLES, FORMULAS, run

with open(OUT, encoding="utf-8") as f:
    state = json.load(f)
bt = state["base_token"]

for name, fields in TABLES:
    if name in state["tables"]:
        continue
    res = run(["base", "+table-create", "--base-token", bt, "--name", name,
               "--fields", json.dumps(fields, ensure_ascii=False), "--as", "user"])
    tid = res.get("data", {}).get("table", {}).get("id")
    state["tables"][name] = tid
    print("TABLE", name, tid)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

for tname, fields in FORMULAS.items():
    tid = state["tables"][tname]
    for fld in fields:
        res = run(["base", "+field-create", "--base-token", bt, "--table-id", tid,
                   "--i-have-read-guide", "--json", json.dumps([fld], ensure_ascii=False),
                   "--as", "user"])
        ok = res.get("data", {}).get("field", {}).get("id") or res.get("data", {}).get("fields")
        print("FORMULA", tname, fld["name"], "->", ok)

import json, os, shutil, subprocess, sys

BASE_NAME = "泰国资金流量监测表"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")

def cli_path():
    p = shutil.which("lark-cli")
    if not p:
        sys.exit("lark-cli not found")
    return p

EXE = cli_path()

def run(args, check=True):
    if EXE.lower().endswith((".cmd", ".bat")):
        full = ["cmd", "/c", EXE] + args
    else:
        full = [EXE] + args
    p = subprocess.run(full, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (p.stdout or "").strip()
    err = (p.stderr or "").strip()
    if check and p.returncode != 0:
        print("FAIL:", " ".join(args[:3]))
        print("STDOUT:", out[:2000])
        print("STDERR:", err[:2000])
        sys.exit(1)
    try:
        data = json.loads(out) if out else {}
    except Exception:
        print("BADJSON:", out[:1500], err[:800])
        if check:
            sys.exit(1)
        return None
    return data

def num(precision=2, thousands=None):
    if thousands is None:
        thousands = precision <= 2
    return {"type": "number", "style": {"type": "plain", "precision": precision, "thousands_separator": thousands}}

def dt(fmt="yyyy-MM-dd"):
    return {"type": "datetime", "style": {"format": fmt}}

BANKS = ["盘谷银行", "开泰银行", "汇商银行", "大华银行(UOB)", "中国银行(泰国)"]
CURRENCIES = ["THB", "USD", "CNY"]
CATEGORIES = ["销售收款", "采购付款", "工资社保", "税费及附加", "银行费用", "借款与还款", "内部资金划转", "其他"]

acct_fields = [
    {"name": "账户名称", "type": "text"},
    {"name": "开户银行", "type": "select", "options": [{"name": b} for b in BANKS]},
    {"name": "币别", "type": "select", "options": [{"name": c} for c in CURRENCIES]},
    {"name": "账号", "type": "text"},
    {"name": "账户性质", "type": "select", "options": [{"name": x} for x in ["基本户", "一般户", "外币结算户", "专用账户"]]},
    {"name": "主要用途", "type": "text"},
    {"name": "最新余额", **num()},
    {"name": "余额日期", **dt()},
    {"name": "纳入监控", "type": "checkbox"},
    {"name": "负责人", "type": "user", "multiple": False},
    {"name": "备注", "type": "text"},
]

flow_fields = [
    {"name": "摘要", "type": "text"},
    {"name": "交易日期", **dt()},
    {"name": "关联账户", "type": "link", "link_table": "银行账户", "bidirectional": True,
     "bidirectional_link_field_name": "关联流水"},
    {"name": "收支方向", "type": "select", "options": [{"name": x} for x in ["收入", "支出", "内部划转"]]},
    {"name": "币别", "type": "select", "options": [{"name": c} for c in CURRENCIES]},
    {"name": "原币金额", **num()},
    {"name": "汇率", **num(4)},
    {"name": "资金类别", "type": "select", "options": [{"name": c} for c in CATEGORIES]},
    {"name": "交易对手", "type": "text"},
    {"name": "关联单据", "type": "text"},
    {"name": "经办人", "type": "user", "multiple": False},
    {"name": "备注", "type": "text"},
]

plan_fields = [
    {"name": "计划项", "type": "text"},
    {"name": "月份", **dt("yyyy/MM/dd")},
    {"name": "资金类别", "type": "select", "options": [{"name": c} for c in CATEGORIES]},
    {"name": "预算金额", **num()},
    {"name": "实际金额", **num()},
    {"name": "编制人", "type": "user", "multiple": False},
    {"name": "备注", "type": "text"},
]

pay_fields = [
    {"name": "事项", "type": "text"},
    {"name": "计划类型", "type": "select", "options": [{"name": x} for x in ["收款", "付款"]]},
    {"name": "关联账户", "type": "link", "link_table": "银行账户", "bidirectional": True,
     "bidirectional_link_field_name": "关联收付款计划"},
    {"name": "交易对手", "type": "text"},
    {"name": "币别", "type": "select", "options": [{"name": c} for c in CURRENCIES]},
    {"name": "计划金额", **num()},
    {"name": "到期日", **dt()},
    {"name": "处理状态", "type": "select", "options": [{"name": x} for x in ["待确认", "已确认", "已完成"]]},
    {"name": "实际完成日", **dt()},
    {"name": "责任人", "type": "user", "multiple": False},
    {"name": "备注", "type": "text"},
]

credit_fields = [
    {"name": "授信项目", "type": "text"},
    {"name": "银行", "type": "select", "options": [{"name": b} for b in BANKS]},
    {"name": "授信品种", "type": "select", "options": [{"name": x} for x in ["流动资金贷款", "贸易融资", "保函", "透支额度"]]},
    {"name": "授信额度", **num()},
    {"name": "已用额度", **num()},
    {"name": "年利率", **num(4, False)},
    {"name": "起始日", **dt()},
    {"name": "到期日", **dt()},
    {"name": "担保方式", "type": "select", "options": [{"name": x} for x in ["信用", "母公司担保", "保证金", "抵押"]]},
    {"name": "备注", "type": "text"},
]

fx_fields = [
    {"name": "合约编号", "type": "text"},
    {"name": "银行", "type": "select", "options": [{"name": b} for b in BANKS]},
    {"name": "币别", "type": "select", "options": [{"name": c} for c in CURRENCIES]},
    {"name": "锁定汇率", **num(4)},
    {"name": "签约金额", **num()},
    {"name": "已交割金额", **num()},
    {"name": "办理日", **dt()},
    {"name": "到期日", **dt()},
    {"name": "交割状态", "type": "select", "options": [{"name": x} for x in ["未交割", "部分交割", "已交割"]]},
    {"name": "关联客户", "type": "text"},
    {"name": "备注", "type": "text"},
]

TABLES = [
    ("资金流水台账", flow_fields),
    ("月度资金计划与执行", plan_fields),
    ("收付款计划", pay_fields),
    ("银行授信与融资", credit_fields),
    ("远期结售汇台账", fx_fields),
]

FORMULAS = {
    "资金流水台账": [
        {"name": "折泰铢", "type": "formula", "expression": "[原币金额]*[汇率]"},
        {"name": "所属月份", "type": "formula", "expression": 'TEXT([交易日期],"YYYY-MM")'},
    ],
    "月度资金计划与执行": [
        {"name": "差异", "type": "formula", "expression": "[实际金额]-[预算金额]"},
        {"name": "执行率", "type": "formula", "expression": 'IF([预算金额]=0,"",[实际金额]/[预算金额])'},
    ],
    "收付款计划": [
        {"name": "到期状态", "type": "formula",
         "expression": 'IF(NOT(ISBLANK([实际完成日])),"已完成",IF([到期日]<TODAY(),"已逾期","未到期"))'},
    ],
    "银行授信与融资": [
        {"name": "可用额度", "type": "formula", "expression": "[授信额度]-[已用额度]"},
        {"name": "额度使用率", "type": "formula", "expression": 'IF([授信额度]=0,"",[已用额度]/[授信额度])'},
    ],
    "远期结售汇台账": [
        {"name": "剩余未交割", "type": "formula", "expression": "[签约金额]-[已交割金额]"},
        {"name": "折泰铢锁定金额", "type": "formula", "expression": "[剩余未交割]*[锁定汇率]"},
    ],
}

if __name__ == "__main__":
    res = run(["base", "+base-create", "--name", BASE_NAME, "--table-name", "银行账户",
               "--fields", json.dumps(acct_fields, ensure_ascii=False),
               "--time-zone", "Asia/Bangkok", "--as", "user"])
    d = res.get("data", {})
    base_token = d.get("base", {}).get("base_token")
    base_url = d.get("base", {}).get("url")
    tables = {"银行账户": d.get("table", {}).get("id")}
    print("BASE:", base_token, base_url)
    state = {"base_token": base_token, "base_url": base_url, "tables": tables}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


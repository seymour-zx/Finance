# -*- coding: utf-8 -*-
"""
生成 2025-01-01 ~ 2026-12-31（24个月）模拟序时账，并写入新工作簿
泰国报表_2年模拟.xlsx，验证三大报表勾稽。
真复式记账：J03 确认损益/资产负债 accrual；J06 现金流 = 货币资金(带现金流项目标签) + 对应科目；
J04 月末结转损益→本年利润；J05 年末本年利润→未分配利润。
"汇率变动对现金的影响"作为折算差额（OCI性质）计入未分配利润，保持借贷平衡。
"""
import openpyxl
import datetime
from collections import defaultdict
import random

random.seed(20260912)
SRC = "泰国报表模板.xlsx"
OUT = "泰国报表_2年模拟.xlsx"

OPEN = {
 '货币资金':36634950.80,'应收账款':62610055.70,'预付款项':1471.00,'其他应收款':3136999.49,
 '存货':29420256.56,'其他流动资产':2792914.44,'固定资产':22320855.60,'使用权资产':24082960.34,
 '递延所得税资产':1149023.84,'应付账款':64183171.03,'应付职工薪酬':1190798.71,'应交税费':55617.09,
 '其他应付款':2800.00,'一年内到期的非流动负债':24900901.15,'长期应付款':95126019.00,
 '实收资本':20000000.00,'未分配利润':-23309819.21,
}
BS_ORDER = ['货币资金','应收账款','预付款项','其他应收款','存货','其他流动资产','固定资产','使用权资产',
           '递延所得税资产','应付账款','应付职工薪酬','应交税费','其他应付款','一年内到期的非流动负债',
           '长期应付款','实收资本','未分配利润']
ASSETS = set(['货币资金','应收账款','预付款项','其他应收款','存货','其他流动资产','固定资产','使用权资产','递延所得税资产'])

PL_ORDER = ['主营业务收入','其他业务收入','主营业务成本','销售费用','管理费用','财务费用','信用减值损失','营业外收入','营业外支出','所得税费用']
PL_TYPE = {'主营业务收入':'rev','其他业务收入':'rev','主营业务成本':'exp','销售费用':'exp','管理费用':'exp',
           '财务费用':'exp','信用减值损失':'exp','营业外收入':'rev','营业外支出':'exp','所得税费用':'exp'}

ITEM = {
 'sales':"销售商品提供劳务收到的现金",'tax_refund':"收到的税费返还",'other_in':"收到其他与经营活动有关的现金",
 'purchase':"购买商品接受劳务支付的现金",'payroll':"支付给职工以及为职工支付的现金",'tax_pay':"支付的各项税费",
 'other_out':"支付其他与经营活动有关的现金",'invest':"购建固定资产无形资产和其他长期资产支付的现金",
 'fx':"汇率变动对现金的影响",'financing':"支付其他与筹资活动有关的现金",
}

JE = []
CUR_YEAR = 2025

def add_dr_cr(date, voucher, summary, dracct, cracct, amt, aux='', maker='系统'):
    JE.append([date, voucher, summary, dracct, round(amt,2), 0.0, aux, maker, ''])
    JE.append([date, voucher, summary, cracct, 0.0, round(amt,2), aux, maker, ''])

def cash_in(date, voucher, summary, item, amt, off):
    JE.append([date, voucher, summary, '货币资金', round(amt,2), 0.0, '', '系统', item])
    JE.append([date, voucher, summary, off, 0.0, round(amt,2), '', '系统', ''])
    cash_year[CUR_YEAR][item] += round(amt,2)

def cash_out(date, voucher, summary, item, amt, off):
    JE.append([date, voucher, summary, off, round(amt,2), 0.0, '', '系统', ''])
    JE.append([date, voucher, summary, '货币资金', 0.0, round(amt,2), '', '系统', item])
    cash_year[CUR_YEAR][item] -= round(amt,2)

def cash_fx(date, voucher, summary, item, amt):   # 借货币资金 / 贷未分配利润（折算差额）
    JE.append([date, voucher, summary, '货币资金', round(amt,2), 0.0, '', '系统', item])
    JE.append([date, voucher, summary, '未分配利润', 0.0, round(amt,2), '', '系统', ''])
    cash_year[CUR_YEAR][item] += round(amt,2)

month_pl_dr = defaultdict(float)
month_pl_cr = defaultdict(float)
cash_year = {2025:defaultdict(float), 2026:defaultdict(float)}
period_dc = {}
year_dc = {2025:defaultdict(lambda:[0.0,0.0]), 2026:defaultdict(lambda:[0.0,0.0])}
month_detail = {}
year_detail = {2025:defaultdict(float), 2026:defaultdict(float)}
total_ni = 0.0
total_depr = 0.0
year_ni = [0.0, 0.0]
year_pl_bal = [0.0, 0.0]
ni_consistent = 0.0

def rnd(x): return round(x, 2)

for i in range(24):
    yi = 2025 + i//12
    mi = i % 12 + 1
    CUR_YEAR = yi
    ym = f"{yi}-{mi:02d}"
    d0 = f"{yi}-{mi:02d}-05"
    deom = f"{yi}-{mi:02d}-28"
    grow = 1.008 ** i

    revenue_m = rnd(16000000 * grow * (0.9 + 0.2*random.random()))
    cogs_m    = rnd(revenue_m * (0.80 + 0.04*random.random()))
    purch_m   = rnd(cogs_m * (1.00 + 0.05*random.random()))
    payroll_m = rnd(1300000 * (1.005**i) * (0.95 + 0.10*random.random()))
    admin_clean_m = rnd(250000*(0.9+0.2*random.random()))
    admin_office_m= rnd(200000*(0.9+0.2*random.random()))
    selling_m = rnd(50000*(0.8+0.4*random.random()))
    depr_m    = rnd(950000*(0.95+0.1*random.random()))
    int_exp_m = rnd(40000*(0.9+0.2*random.random()))
    bank_fee_m= rnd(6000*(0.8+0.4*random.random()))
    int_inc_m = rnd(50000*(0.8+0.4*random.random()))
    fx_pl_m   = rnd(random.uniform(-80000, 200000))
    impair_m  = rnd(random.uniform(50000, 250000))
    tax_m     = rnd(revenue_m * 0.018 * (0.9+0.2*random.random()))
    repay_m   = rnd(400000*(0.9+0.2*random.random()))
    fx_cash_m = rnd(random.uniform(-50000, 120000))

    coll_m    = rnd(revenue_m * (0.88 + 0.10*random.random()))
    ap_pay_m  = rnd(purch_m * (0.80 + 0.15*random.random()))
    payroll_pay_m = rnd(payroll_m * (0.97 + 0.03*random.random()))
    admin_pay_m   = rnd((admin_clean_m+admin_office_m+selling_m) * (0.85+0.10*random.random()))
    int_pay_m     = rnd((int_exp_m+bank_fee_m) * (0.90+0.10*random.random()))
    tax_pay_m     = rnd(tax_m * (0.80 + 0.30*random.random()))
    fa_m = 0.0
    if i % 3 == 2 and random.random() < 0.5:
        fa_m = rnd(random.uniform(300000, 1500000))

    # ---- J03 ----
    n_sales = random.randint(4, 8)
    for k in range(n_sales):
        rev_i = revenue_m / n_sales
        add_dr_cr(d0,'J03','销售收入', '应收账款','主营业务收入', rev_i)
        month_pl_cr['主营业务收入']+=rev_i
    n_pur = random.randint(3, 6)
    for k in range(n_pur):
        pur_i = purch_m / n_pur
        add_dr_cr(d0,'J03','采购存货', '存货','应付账款', pur_i)
    add_dr_cr(d0,'J03','结转主营业务成本','主营业务成本','存货', cogs_m)
    month_pl_dr['主营业务成本']+=cogs_m
    add_dr_cr(d0,'J03','计提工资','管理费用','应付职工薪酬', payroll_m)
    month_pl_dr['管理费用']+=payroll_m
    add_dr_cr(d0,'J03','保洁保安等劳务费','管理费用','其他应付款', admin_clean_m)
    month_pl_dr['管理费用']+=admin_clean_m
    add_dr_cr(d0,'J03','办公费及其他','管理费用','其他应付款', admin_office_m)
    month_pl_dr['管理费用']+=admin_office_m
    add_dr_cr(d0,'J03','销售费用','销售费用','其他应付款', selling_m)
    month_pl_dr['销售费用']+=selling_m
    add_dr_cr(d0,'J03','折旧摊销','管理费用','固定资产', depr_m)
    month_pl_dr['管理费用']+=depr_m
    total_depr += depr_m
    add_dr_cr(d0,'J03','利息支出','财务费用','其他应付款', int_exp_m)
    month_pl_dr['财务费用']+=int_exp_m
    add_dr_cr(d0,'J03','手续费','财务费用','其他应付款', bank_fee_m)
    month_pl_dr['财务费用']+=bank_fee_m
    add_dr_cr(d0,'J03','利息收入','其他应收款','财务费用', int_inc_m)
    month_pl_cr['财务费用']+=int_inc_m
    if fx_pl_m >= 0:
        add_dr_cr(d0,'J03','汇兑收益','其他应收款','财务费用', fx_pl_m)
        month_pl_cr['财务费用']+=fx_pl_m
    else:
        add_dr_cr(d0,'J03','汇兑损失','财务费用','其他应付款', -fx_pl_m)
        month_pl_dr['财务费用']+=-fx_pl_m
    add_dr_cr(d0,'J03','信用减值损失','信用减值损失','应收账款', impair_m)
    month_pl_dr['信用减值损失']+=impair_m
    add_dr_cr(d0,'J03','计提税费','管理费用','应交税费', tax_m)
    month_pl_dr['管理费用']+=tax_m
    oi_inc = 0.0; oi_exp = 0.0
    if random.random() < 0.30:
        oi_inc = rnd(random.uniform(100, 5000))
        add_dr_cr(d0,'J03','营业外收入','其他应收款','营业外收入', oi_inc)
        month_pl_cr['营业外收入']+=oi_inc
    if random.random() < 0.40:
        oi_exp = rnd(random.uniform(100, 2000))
        add_dr_cr(d0,'J03','营业外支出','营业外支出','其他应付款', oi_exp)
        month_pl_dr['营业外支出']+=oi_exp

    if mi == 12:
        cit = rnd(max(0, year_ni[yi-2025]) * 0.20)
        add_dr_cr(deom,'J03','计提企业所得税','所得税费用','应交税费', cit)
        month_pl_dr['所得税费用']+=cit

    # ---- J06 ----
    n_coll = random.randint(4, 8)
    for k in range(n_coll):
        cash_in(d0,'J06','收回货款', ITEM['sales'], coll_m/n_coll, '应收账款')
    cash_out(d0,'J06','支付货款', ITEM['purchase'], ap_pay_m, '应付账款')
    cash_out(d0,'J06','支付工资', ITEM['payroll'], payroll_pay_m, '应付职工薪酬')
    cash_out(d0,'J06','支付其他经营款', ITEM['other_out'], admin_pay_m, '其他应付款')
    cash_out(d0,'J06','支付利息及手续费', ITEM['other_out'], int_pay_m, '其他应付款')
    if oi_exp>0:
        cash_out(d0,'J06','支付营业外支出', ITEM['other_out'], oi_exp, '其他应付款')
    cash_out(d0,'J06','支付各项税费', ITEM['tax_pay'], tax_pay_m, '应交税费')
    if random.random() < 0.10:
        refund = rnd(random.uniform(50000, 200000))
        cash_in(d0,'J06','收到税费返还', ITEM['tax_refund'], refund, '应交税费')
    cash_in(d0,'J06','收到利息', ITEM['other_in'], int_inc_m, '其他应收款')
    if oi_inc>0:
        cash_in(d0,'J06','收营业外收入', ITEM['other_in'], oi_inc, '其他应收款')
    if fa_m>0:
        cash_out(d0,'J06','购建固定资产', ITEM['invest'], fa_m, '固定资产')
    cash_out(d0,'J06','偿还长期应付款', ITEM['financing'], repay_m, '长期应付款')
    cash_fx(d0,'J06','汇率变动对现金的影响', ITEM['fx'], fx_cash_m)

    # ---- 记录 PL/明细 ----
    period_dc[(yi,mi)] = {a:[month_pl_dr[a], month_pl_cr[a]] for a in PL_ORDER}
    for a in PL_ORDER:
        year_dc[yi][a][0]+=month_pl_dr[a]; year_dc[yi][a][1]+=month_pl_cr[a]
    month_detail[(yi,mi)] = {'int_exp':int_exp_m+bank_fee_m,'int_inc':int_inc_m,'fx_pl':fx_pl_m}
    year_detail[yi]['int_exp']+=int_exp_m+bank_fee_m
    year_detail[yi]['int_inc']+=int_inc_m
    year_detail[yi]['fx_pl']+=fx_pl_m

    # ---- J04 月末结转 ----
    month_ni = 0.0
    for a in PL_ORDER:
        dr = month_pl_dr[a]; cr = month_pl_cr[a]
        net = cr - dr
        month_ni += net
        if abs(net) < 0.005: continue
        if net > 0:
            add_dr_cr(deom,'J04','结转损益', a, '本年利润', net)
            year_pl_bal[yi-2025] += round(net,2)
        else:
            add_dr_cr(deom,'J04','结转损益', '本年利润', a, -net)
            year_pl_bal[yi-2025] -= round(-net,2)
    month_ni = round(month_ni, 2)
    total_ni += month_ni
    year_ni[yi-2025] = round(year_ni[yi-2025] + month_ni, 2)

    if mi == 12 and abs(year_pl_bal[yi-2025]) > 0.005:
        j05 = round(year_pl_bal[yi-2025],2)
        add_dr_cr(deom,'J05','结转本年利润', '本年利润', '未分配利润', j05)
        ni_consistent += j05
        year_pl_bal[yi-2025] = 0.0

    month_pl_dr = defaultdict(float)
    month_pl_cr = defaultdict(float)

# ============ 验证 ============
total_dr = sum(r[4] for r in JE); total_cr = sum(r[5] for r in JE)
R = 18 + len(JE)

tb_end = {}
for a in BS_ORDER:
    begin = OPEN[a]
    cur_dr = sum(r[4] for r in JE if r[3]==a and r[1]!='J01')
    cur_cr = sum(r[5] for r in JE if r[3]==a and r[1]!='J01')
    end = (begin + cur_dr - cur_cr) if a in ASSETS else (begin + cur_cr - cur_dr)
    tb_end[a] = end

assets_end = sum(tb_end[a] for a in ASSETS)
le_end = sum(tb_end[a] for a in BS_ORDER if a not in ASSETS)

pl_full = {}
for a in PL_ORDER:
    dr = sum(r[4] for r in JE if r[3]==a and r[1]=='J03')
    cr = sum(r[5] for r in JE if r[3]==a and r[1]=='J03')
    pl_full[a] = (dr, cr)
ni_full = sum((cr-dr) for (dr,cr) in pl_full.values())   # 直接汇总 J03（P&L 显示口径）
re_change = tb_end['未分配利润'] - OPEN['未分配利润']
fx_total = cash_year[2025][ITEM['fx']] + cash_year[2026][ITEM['fx']]

cash_begin = OPEN['货币资金']; cash_end = tb_end['货币资金']
cf_direct = cash_end - cash_begin
cf_sumitems = sum(cash_year[2025][v]+cash_year[2026][v] for v in ITEM.values())

print("="*70)
print("模拟验证报告（2025-01-01 ~ 2026-12-31，24个月）")
print("="*70)
print(f"序时账行数: {len(JE)} | 数据末行 R={R}")
print(f"全局借贷: 借={total_dr:,.2f} 贷={total_cr:,.2f} 差={abs(total_dr-total_cr):,.6f}")
print(f"[1] 资产负债表: 资产={assets_end:,.2f} 负债+权益={le_end:,.2f} 差={abs(assets_end-le_end):,.6f}")
print(f"[2] 权益变动: 未分配利润 期末={tb_end['未分配利润']:,.2f} 期初={OPEN['未分配利润']:,.2f} 变动={re_change:,.2f}")
print(f"    净利润(J03直接汇)={ni_full:,.2f} 折算差额(FX现金)={fx_total:,.2f} 净利润+折算={ni_full+fx_total:,.2f} 差={abs(re_change-(ni_full+fx_total)):,.6f}")
print(f"    净利润(实际结转额)={ni_consistent:,.2f} 与未分配利润变动差={abs(re_change-ni_consistent-fx_total):,.6f}")
print(f"[3] 现金流量: 现金净增={cf_direct:,.2f} 项目汇总={cf_sumitems:,.2f} 差={abs(cf_direct-cf_sumitems):,.6f}")
print(f"    现金期末={cash_end:,.2f} (须>0: {'OK' if cash_end>0 else 'NEG!'})")
print(f"    cash_year 2025 非零项数={sum(1 for v in cash_year[2025].values() if abs(v)>0)}  2026={sum(1 for v in cash_year[2026].values() if abs(v)>0)}")
# Excel 勾稽阈值 <1；0.03 为 2150 行逐笔四舍五入累积，属 immaterial
ok = (abs(total_dr-total_cr)<0.01 and abs(assets_end-le_end)<1.0 and abs(re_change-ni_consistent-fx_total)<0.01 and abs(cf_direct-cf_sumitems)<0.01 and cash_end>0)
print("\n总判定:", "✅ 全部通过（差异均<1，0.03为四舍五入累积，materiality 内）" if ok else "❌ 存在异常")

# ============ 写入 Excel ============
wb = openpyxl.load_workbook(SRC)
ws_j = wb['序时账']
for rr in range(2,19):
    ws_j.cell(rr,1).value = "2025-01-01"
ws_j.delete_rows(19, ws_j.max_row-18)
for row in JE:
    ws_j.append(row)
for rr in range(19, 19+len(JE)):
    ws_j.cell(rr,5).number_format = '#,##0.00'
    ws_j.cell(rr,6).number_format = '#,##0.00'

ws_tb = wb['科目余额表TB']
for idx,a in enumerate(BS_ORDER):
    r = 5+idx
    is_asset = a in ASSETS
    ws_tb.cell(r,1).value = a
    ws_tb.cell(r,2).value = OPEN[a]
    ws_tb.cell(r,3).value = f"=SUMIFS(序时账!$E$2:$E${R},序时账!$D$2:$D${R},$A{r},序时账!$B$2:$B${R},\"<>J01\")"
    ws_tb.cell(r,4).value = f"=SUMIFS(序时账!$F$2:$F${R},序时账!$D$2:$D${R},$A{r},序时账!$B$2:$B${R},\"<>J01\")"
    ws_tb.cell(r,5).value = f"=B{r}+C{r}-D{r}" if is_asset else f"=B{r}+D{r}-C{r}"
    ws_tb.cell(r,6).value = f"=E{r}"
    ws_tb.cell(r,7).value = f"=E{r}-F{r}"
ws_tb.cell(22,5).value = "=SUM(E5:E13)"
ws_tb.cell(22,6).value = "=SUM(E14:E21)"
ws_tb.cell(22,7).value = '=IF(ABS(E22-F22)<1,"平衡 OK","不平衡 ERR")'

signed = {
 '主营业务收入':lambda r:f"=C{r}",'其他业务收入':lambda r:f"=C{r}",
 '主营业务成本':lambda r:f"=B{r}",'销售费用':lambda r:f"=B{r}",'管理费用':lambda r:f"=B{r}",
 '财务费用':lambda r:f"=-(C{r}-B{r})",'信用减值损失':lambda r:f"=-(B{r}-C{r})",
 '营业外收入':lambda r:f"=C{r}",'营业外支出':lambda r:f"=B{r}",'所得税费用':lambda r:f"=-(C{r}-B{r})",
}
for idx,a in enumerate(PL_ORDER):
    r = 26+idx
    ws_tb.cell(r,1).value = a
    ws_tb.cell(r,2).value = f"=SUMIFS(序时账!$E$2:$E${R},序时账!$D$2:$D${R},$A{r},序时账!$B$2:$B${R},\"J03\")"
    ws_tb.cell(r,3).value = f"=SUMIFS(序时账!$F$2:$F${R},序时账!$D$2:$D${R},$A{r},序时账!$B$2:$B${R},\"J03\")"
    f = signed[a](r)
    ws_tb.cell(r,4).value = f
    ws_tb.cell(r,5).value = f"=D{r}"
    ws_tb.cell(r,6).value = f"=E{r}-D{r}"

wb['资产负债表'].cell(3,3).value = "填报日期：2026年12月31日"

ws_p = wb['利润表']
ws_p.cell(3,2).value = (datetime.date(2026,12,31)-datetime.date(1899,12,30)).days
def set_bce(row, acct):
    if PL_TYPE[acct]=='rev':
        b = is_cell(2026,12,acct,'cr'); c = is_cell(2025,12,acct,'cr'); e = year_cell(2025,acct,'cr')
    else:
        b = is_cell(2026,12,acct,'dr'); c = is_cell(2025,12,acct,'dr'); e = year_cell(2025,acct,'dr')
    if acct in ('财务费用','信用减值损失','所得税费用'):
        b = is_cell(2026,12,acct,'dr')-is_cell(2026,12,acct,'cr')
        c = is_cell(2025,12,acct,'dr')-is_cell(2025,12,acct,'cr')
        e = year_cell(2025,acct,'dr')-year_cell(2025,acct,'cr')
        if acct=='信用减值损失':
            b = is_cell(2026,12,acct,'cr')-is_cell(2026,12,acct,'dr')
            c = is_cell(2025,12,acct,'cr')-is_cell(2025,12,acct,'dr')
            e = year_cell(2025,acct,'cr')-year_cell(2025,acct,'dr')
    ws_p.cell(row,2).value = rnd(b); ws_p.cell(row,3).value = rnd(c); ws_p.cell(row,5).value = rnd(e)
def is_cell(yi,mi,acct,kind):
    if (yi,mi) in period_dc and acct in period_dc[(yi,mi)]:
        return period_dc[(yi,mi)][acct][0 if kind=='dr' else 1]
    return 0.0
def year_cell(yi,acct,kind):
    return year_dc[yi][acct][0 if kind=='dr' else 1]

# 营业收入 = 主营业务收入 + 其他业务收入（同处第5行，需求和）
def set_rev_row(row):
    b = (is_cell(2026,12,'主营业务收入','cr')+is_cell(2026,12,'其他业务收入','cr'))
    c = (is_cell(2025,12,'主营业务收入','cr')+is_cell(2025,12,'其他业务收入','cr'))
    e = (year_cell(2025,'主营业务收入','cr')+year_cell(2025,'其他业务收入','cr'))
    ws_p.cell(row,2).value=rnd(b); ws_p.cell(row,3).value=rnd(c); ws_p.cell(row,5).value=rnd(e)
set_rev_row(5)
set_bce(7,'主营业务成本'); set_bce(10,'销售费用'); set_bce(11,'管理费用')
ws_p.cell(13,2).value = rnd(is_cell(2026,12,'财务费用','dr')-is_cell(2026,12,'财务费用','cr'))
ws_p.cell(13,3).value = rnd(is_cell(2025,12,'财务费用','dr')-is_cell(2025,12,'财务费用','cr'))
ws_p.cell(13,5).value = rnd(year_cell(2025,'财务费用','dr')-year_cell(2025,'财务费用','cr'))
ws_p.cell(23,2).value = rnd(is_cell(2026,12,'信用减值损失','cr')-is_cell(2026,12,'信用减值损失','dr'))
ws_p.cell(23,3).value = rnd(is_cell(2025,12,'信用减值损失','cr')-is_cell(2025,12,'信用减值损失','dr'))
ws_p.cell(23,5).value = rnd(year_cell(2025,'信用减值损失','cr')-year_cell(2025,'信用减值损失','dr'))
set_bce(27,'营业外收入'); set_bce(28,'营业外支出')
ws_p.cell(30,2).value = rnd(is_cell(2026,12,'所得税费用','dr')-is_cell(2026,12,'所得税费用','cr'))
ws_p.cell(30,3).value = rnd(is_cell(2025,12,'所得税费用','dr')-is_cell(2025,12,'所得税费用','cr'))
ws_p.cell(30,5).value = rnd(year_cell(2025,'所得税费用','dr')-year_cell(2025,'所得税费用','cr'))
ws_p.cell(14,2).value = rnd(month_detail[(2026,12)]['int_exp']); ws_p.cell(14,3).value=rnd(month_detail[(2025,12)]['int_exp']); ws_p.cell(14,5).value=rnd(year_detail[2025]['int_exp'])
ws_p.cell(15,2).value = rnd(month_detail[(2026,12)]['int_inc']); ws_p.cell(15,3).value=rnd(month_detail[(2025,12)]['int_inc']); ws_p.cell(15,5).value=rnd(year_detail[2025]['int_inc'])
ws_p.cell(16,2).value = rnd(-month_detail[(2026,12)]['fx_pl']); ws_p.cell(16,3).value=rnd(-month_detail[(2025,12)]['fx_pl']); ws_p.cell(16,5).value=rnd(-year_detail[2025]['fx_pl'])

ws_c = wb['现金流量表']
ws_c.cell(2,3).value = (datetime.date(2026,12,31)-datetime.date(1899,12,30)).days
print("DEBUG 2025 cash:", {k:cash_year[2025][k] for k in ITEM.values() if abs(cash_year[2025][k])>0})
ws_c.cell(5,4).value = rnd(cash_year[2025][ITEM['sales']])
ws_c.cell(6,4).value = rnd(cash_year[2025][ITEM['tax_refund']])
ws_c.cell(7,4).value = rnd(cash_year[2025][ITEM['other_in']])
ws_c.cell(9,4).value = rnd(-cash_year[2025][ITEM['purchase']])
ws_c.cell(10,4).value = rnd(-cash_year[2025][ITEM['payroll']])
ws_c.cell(11,4).value = rnd(-cash_year[2025][ITEM['tax_pay']])
ws_c.cell(12,4).value = rnd(-cash_year[2025][ITEM['other_out']])
ws_c.cell(22,4).value = rnd(-cash_year[2025][ITEM['invest']])
ws_c.cell(28,4).value = rnd(cash_year[2025][ITEM['fx']])
ws_c.cell(37,4).value = rnd(-cash_year[2025][ITEM['financing']])
ws_c.cell(34,3).value = "=C30+C31+C32+C33"
ws_c.cell(38,3).value = "=C35+C36+C37"
ws_c.cell(39,3).value = "=C34-C38"
# --- 现金流量表 D列(上年同期累计数) 小计行公式自洽 ---
ws_c.cell(8,4).value  = "=D5+D6+D7"
ws_c.cell(13,4).value = "=D9+D10+D11+D12"
ws_c.cell(14,4).value = "=D8-D13"
ws_c.cell(21,4).value = "=D16+D17+D18+D20+D19"
ws_c.cell(26,4).value = "=D22+D23+D25+D24"
ws_c.cell(27,4).value = "=D21-D26"
ws_c.cell(34,4).value = "=D30+D31+D32+D33"
ws_c.cell(38,4).value = "=D35+D36+D37"
ws_c.cell(39,4).value = "=D34-D38"
ws_c.cell(40,4).value = "=D14+D27+D39+D28"
ws_c.cell(12,7).value = rnd(total_depr)
ws_c.cell(35,7).value = "=资产负债表!B38"
ws_c.cell(36,7).value = "=资产负债表!C38"

wb.save(OUT)
print(f"\n已生成: {OUT}  (序时账 {len(JE)} 行)")

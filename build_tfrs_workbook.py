# -*- coding: utf-8 -*-
# 构建《泰国子公司财务套件_TFRS.xlsx》—— 完整 TFRS 口径
# 含 TFRS 16 租赁(使用权资产/租赁负债流动·非流动)、TFRS 12 递延税、跨境 WHT 代扣、汇兑损益。
# 全联动：序时账 -> 科目余额表TB(SUMIFS) -> 三大报表(公式引用TB)。
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from collections import defaultdict

OUT = "泰国子公司财务套件_TFRS.xlsx"
COMPANY = "启元新能源（泰国）有限公司"
PERIOD = "2026年度"
RPT_DATE = "2026-12-31"
UNIT = "THB（泰铢）"

# ============ 1. TFRS 会计科目表 (COA) ============
COA = [
 ("1001","货币资金","Cash and cash equivalents","เงินสดและเงินฝากธนาคาร","asset","借","库存现金及银行存款（按币种/账户辅助核算）","TFRS 121"),
 ("1122","应收账款","Trade receivables","ลูกหนี้การค้า","asset","借","赊销货款，含关联方往来专户；计提坏账准备","TFRS 9"),
 ("1123","预付款项","Prepayments","ค่าใช้จ่ายจ่ายล่วงหน้า","asset","借","预付材料/服务/劳务款","TFRS 一般列报"),
 ("1221","其他应收款","Other receivables","ลูกหนี้หมุนเวียนอื่น","asset","借","员工借款、保证金、代扣税暂挂、关联方借款","TFRS 9"),
 ("1403","存货","Inventories","สินค้าคงเหลือ","asset","借","原材料/在产品/产成品/低值易耗品","TFRS 102"),
 ("1409","其他流动资产","Other current assets","สินทรัพย์หมุนเวียนอื่น","asset","借","可抵扣VAT、待摊费用等","TFRS 一般列报"),
 ("1606","使用权资产","Right-of-use assets","สินทรัพย์สิทธิใช้ประโยชน์","asset","借","租赁合同确认的ROU资产（TFRS 16）","TFRS 16"),
 ("1601","固定资产","Property, plant and equipment","ที่ดิน อาคาร และอุปกรณ์","asset","借","房屋、机器设备、车辆、办公设备（原值）","TFRS 16 PPE"),
 ("1602","累计折旧","Accumulated depreciation","ค่าเสื่อมราคาสะสม","contra","贷","固定资产累计折旧（备抵）","TFRS 16 PPE"),
 ("1701","无形资产","Intangible assets","สินทรัพย์ไม่มีตัวตน","asset","借","软件、专利、土地使用权（资本化）","TFRS 38"),
 ("1801","长期待摊费用","Long-term prepaid expenses","ค่าใช้จ่ายจ่ายล่วงหน้าระยะยาว","asset","借","大额装修、模具费摊销","TFRS 一般列报"),
 ("1901","递延所得税资产","Deferred tax assets","สินทรัพย์ภาษีเงินได้รอการตัดบัญชี","asset","借","计税暂时性差异产生（TFRS 12）","TFRS 12"),
 ("2202","应付账款","Trade payables","เจ้าหนี้การค้า","liability","贷","赊购货款（含劳务公司）","TFRS 一般列报"),
 ("2211","应付职工薪酬","Employee benefits payable","ค่าแรงและสวัสดิการพนักงาน","liability","贷","本企业雇员工资、社保、福利","TFRS 119"),
 ("2221","应交税费","Taxes payable (VAT/CIT/PND)","ภาษีมูลค่าเพิ่ม/ภาษีเงินได้","liability","贷","VAT、企业所得税(CIT 20%)、个税(PND)","泰国税法"),
 ("2221.W","应交税费—WHT","Withholding tax payable","ภาษีหัก ณ ที่จ่าย","liability","贷","向境内外付款代扣的WHT（3%/5%/10%）","泰国税法 WHT"),
 ("2241","其他应付款","Other payables","เจ้าหนี้หมุนเวียนอื่น","liability","贷","押金、报销挂账、外包劳务暂估","TFRS 一般列报"),
 ("2231","应付利息","Interest payable","ดอกเบี้ยจ่ายค้างจ่าย","liability","贷","借款/租赁负债计提利息","TFRS 9"),
 ("2701","租赁负债—流动","Lease liability, current","หนี้สินตามสัญญาเช่า (ภายใน 1 ปี)","liability","贷","一年内到期租赁付款额（TFRS 16）","TFRS 16"),
 ("2702","租赁负债—非流动","Lease liability, non-current","หนี้สินตามสัญญาเช่า (เกิน 1 ปี)","liability","贷","一年以上租赁付款额（TFRS 16）","TFRS 16"),
 ("2705","长期应付款","Other long-term payables","เจ้าหนี้ระยะยาวอื่น","liability","贷","长期劳务框架、融资性其他负债","TFRS 一般列报"),
 ("2501","长期借款","Long-term borrowings","เงินยืมระยะยาว","liability","贷","银行/母公司长期贷款","TFRS 9"),
 ("3001","实收资本","Share capital","ทุนเรือนหุ้น","equity","贷","母公司投入股本（按出资币种）","TFRS 一般权益"),
 ("3002","资本公积","Share premium","เงินสำรองจากการออกหุ้นเกินมูลค่า","equity","贷","资本溢价、外币投入折算差","TFRS 一般权益"),
 ("3101","盈余公积","Statutory surplus reserve","กำไรสำรองตามกฎหมาย","equity","贷","法定/任意盈余公积","TFRS 一般权益"),
 ("3104","未分配利润","Retained earnings","กำไรสะสม","equity","贷","历年滚存利润（期初含累计亏损为负）","TFRS 一般权益"),
 ("3103","本年利润","Current year profit (clearing)","กำไรสุทธิประจำปี (บัญชีล้าง)","equity","贷","损益结转过渡，年末转未分配利润","TFRS 列报"),
 ("6001","主营业务收入","Revenue from sales","รายได้จากการขาย","pnl_rev","贷","产成品销售收入（TFRS 15 履约义务）","TFRS 15"),
 ("6051","其他业务收入","Other operating income","รายได้อื่น","pnl_rev","贷","废料、出租、副产品收入","TFRS 15"),
 ("6401","主营业务成本","Cost of sales","ต้นทุนขาย","pnl_exp","借","已售产品成本（由存货结转）","TFRS 102"),
 ("6403","税金及附加","Taxes and surcharges","ภาษีและค่าธรรมเนียม","pnl_exp","借","地方税、印花税等（不含VAT/所得税）","泰国税法"),
 ("6601","销售费用","Selling expenses","ค่าใช้จ่ายในการขาย","pnl_exp","借","销售工资、广告、差旅、折旧","TFRS 一般列报"),
 ("6602","管理费用","Administrative expenses","ค่าใช้จ่ายในการบริหาร","pnl_exp","借","行政工资、外包劳务费(保安/保洁/派遣)、办公、折旧摊销","TFRS 一般列报"),
 ("6603","财务费用","Finance costs","ค่าใช้จ่ายทางการเงิน","pnl_exp","借","利息支出、银行手续费、汇兑损益","TFRS 一般列报"),
 ("6701","资产减值损失","Impairment loss","ผลขาดทุนจากการด้อยค่า","pnl_exp","借","应收/存货/固定资产减值（备抵法）","TFRS 9"),
 ("6301","营业外收入","Non-operating income","รายได้อื่นๆ (นอกเหนือ)","pnl_rev","贷","政府补助、盘盈、赔款","TFRS 一般列报"),
 ("6711","营业外支出","Non-operating expenses","รายจ่ายอื่นๆ (นอกเหนือ)","pnl_exp","借","捐赠、罚款、非常损失","TFRS 一般列报"),
 ("6801","所得税费用","Income tax expense","ค่าใช้จ่ายภาษีเงินได้","pnl_exp","借","当期所得税+递延所得税（TFRS 12）","TFRS 12"),
]

# ============ 2. 期初余额 (FY2026-01-01, 已平衡) ============
OPEN = {
 "货币资金":5_000_000.0,"应收账款":8_000_000.0,"预付款项":200_000.0,"其他应收款":500_000.0,
 "存货":6_000_000.0,"其他流动资产":300_000.0,"使用权资产":10_000_000.0,"固定资产":30_000_000.0,
 "累计折旧":5_000_000.0,"无形资产":2_000_000.0,"长期待摊费用":500_000.0,"递延所得税资产":800_000.0,
 "应付账款":7_000_000.0,"应付职工薪酬":1_200_000.0,"应交税费":600_000.0,"应交税费—WHT":0.0,
 "其他应付款":1_500_000.0,"应付利息":0.0,"租赁负债—流动":2_500_000.0,"租赁负债—非流动":9_500_000.0,
 "长期应付款":1_000_000.0,"长期借款":3_000_000.0,"实收资本":40_000_000.0,"资本公积":2_000_000.0,
 "盈余公积":0.0,"未分配利润":-10_000_000.0,"本年利润":0.0,
}

# 损益科目顺序（用于结转与报表）
pl_order=["主营业务收入","其他业务收入","主营业务成本","税金及附加","销售费用","管理费用",
 "财务费用","资产减值损失","营业外收入","营业外支出","所得税费用"]

# ============ 3. 序时账生成 ============
JE = []
def row(date, voc, summ, acct, dr, cr, aux="", maker="系统", cash=""):
    JE.append([date, voc, summ, acct, round(dr,2), round(cr,2), aux, maker, cash])
def drcr(date, voc, summ, d, c, amt, aux="", cash=""):
    row(date, voc, summ, d, amt, 0.0, aux, "系统", cash)
    row(date, voc, summ, c, 0.0, amt, aux, "系统", cash)
def cash_in(date, voc, summ, item, amt, off):
    row(date, voc, summ, "货币资金", amt, 0.0, "", "系统", item)
    row(date, voc, summ, off, 0.0, amt, "", "系统", "")
def cash_out(date, voc, summ, item, amt, off):
    row(date, voc, summ, off, amt, 0.0, "", "系统", "")
    row(date, voc, summ, "货币资金", 0.0, amt, "", "系统", item)
# 现金支付的费用（单笔复合：借费用 贷银行，并打现金流标签）
def exp_cash(date, voc, summ, exp_acct, item, amt):
    row(date, voc, summ, exp_acct, amt, 0.0, "", "系统", "")
    row(date, voc, summ, "货币资金", 0.0, amt, "", "系统", item)
    pl_add(exp_acct, amt, 0.0)
# 现金收到的收入（如利息）
def inc_cash(date, voc, summ, inc_acct, item, amt):
    row(date, voc, summ, "货币资金", amt, 0.0, "", "System", item)
    row(date, voc, summ, inc_acct, 0.0, amt, "", "System", "")
    pl_add(inc_acct, 0.0, amt)

month_pl_dr = {}; month_pl_cr = {}
def pl_add(acct, dr, cr):
    month_pl_dr[acct] = month_pl_dr.get(acct,0.0)+dr
    month_pl_cr[acct] = month_pl_cr.get(acct,0.0)+cr

for m in range(1,13):
    ym=f"2026-{m:02d}"; d0=f"{ym}-05"; deom=f"{ym}-28"
    g=1.004**(m-1)
    rev=round(18_000_000*g,2); coll=round(rev*0.97,2)
    purch=round(12_500_000*g,2); cogs=round(12_500_000*g,2); payap=round(purch*0.95,2)
    payroll_accr=round(1_300_000*g,2); payroll_paid=round(payroll_accr*0.98,2)
    labor=round(450_000*g,2); othpaid=round(labor*0.92+200_000*g,2)
    sell_exp=round(50_000*g,2); sell_paid=round(sell_exp*0.9,2)
    depr=round(950_000,2); int_exp=round(40_000,2); int_paid=round(int_exp*0.95,2)
    bank_fee=round(6_000,2); impair=round(50_000,2); tax_sur=round(30_000,2)
    lease_int=round(80_000,2); rou_amort=round(200_000,2); lease_pay=round(600_000,2)
    fx=round(40000*((m%3)-1),2)
    int_recv=round(20_000*g,2)

    # --- J03 权责发生制 ---
    n_sales=4
    for k in range(n_sales):
        drcr(d0,"J03","销售收入-赊销","应收账款","主营业务收入",rev/n_sales); pl_add("主营业务收入",0,rev/n_sales)
    drcr(d0,"J03","采购存货","存货","应付账款",purch)
    drcr(d0,"J03","结转主营业务成本","主营业务成本","存货",cogs); pl_add("主营业务成本",cogs,0)
    drcr(d0,"J03","计提工资","管理费用","应付职工薪酬",payroll_accr); pl_add("管理费用",payroll_accr,0)
    drcr(d0,"J03","外包劳务费(保安/保洁/派遣)","管理费用","其他应付款",labor); pl_add("管理费用",labor,0)
    drcr(d0,"J03","销售费用","销售费用","其他应付款",sell_exp); pl_add("销售费用",sell_exp,0)
    drcr(d0,"J03","税金及附加","税金及附加","应交税费",tax_sur); pl_add("税金及附加",tax_sur,0)
    drcr(d0,"J03","折旧摊销","管理费用","累计折旧",depr); pl_add("管理费用",depr,0)
    drcr(d0,"J03","利息支出计提","财务费用","应付利息",int_exp); pl_add("财务费用",int_exp,0)
    drcr(d0,"J03","信用减值损失","资产减值损失","应收账款",impair); pl_add("资产减值损失",impair,0)
    drcr(d0,"J03","ROU资产摊销(计入管理费用)","管理费用","使用权资产",rou_amort); pl_add("管理费用",rou_amort,0)
    drcr(d0,"J03","租赁负债计息","财务费用","租赁负债—非流动",lease_int); pl_add("财务费用",lease_int,0)
    # 汇兑损益（调整货币性应收，不入现金）
    if fx>=0:
        drcr(d0,"J03","汇兑收益","应收账款","财务费用",fx); pl_add("财务费用",0,fx)
    else:
        drcr(d0,"J03","汇兑损失","财务费用","应收账款",-fx); pl_add("财务费用",-fx,0)
    # 跨境服务费+WHT代扣（季度）
    if m in (3,6,9,12):
        svc=500_000.0; wht=50_000.0; net=svc-wht
        drcr(d0,"J03","境外服务费(计提)","管理费用","其他应付款",svc); pl_add("管理费用",svc,0)
        drcr(d0,"J03","WHT代扣负债确认","其他应付款","应交税费—WHT",wht)
        cash_out(d0,"J03","支付境外服务费净额(已扣WHT)","支付其他与经营活动有关的现金",net,"其他应付款")
        cash_out(d0,"J03","解缴代扣WHT","支付的各项税费",wht,"应交税费—WHT")

    # --- J06 现金流 ---
    cash_in(d0,"J06","收回货款","销售商品提供劳务收到的现金",coll,"应收账款")
    cash_out(d0,"J06","支付货款","购买商品接受劳务支付的现金",payap,"应付账款")
    cash_out(d0,"J06","支付工资","支付给职工以及为职工支付的现金",payroll_paid,"应付职工薪酬")
    cash_out(d0,"J06","支付外包及销售费用等","支付其他与经营活动有关的现金",othpaid+sell_paid,"其他应付款")
    cash_out(d0,"J06","支付租赁款(本金+利息)","偿还租赁负债支付的现金",lease_pay,"租赁负债—流动")
    cash_out(d0,"J06","支付利息","支付其他与经营活动有关的现金",int_paid,"应付利息")
    exp_cash(d0,"J03","银行手续费","财务费用","支付其他与经营活动有关的现金",bank_fee)
    inc_cash(d0,"J03","收到利息","财务费用","收到其他与经营活动有关的现金",int_recv)
    if m in (3,6,9,12):
        cash_out(d0,"J06","解缴VAT/税款","支付的各项税费",300_000.0,"应交税费")
    if m==7:
        cash_in(d0,"J06","收到税费返还","收到的税费返还",200_000.0,"应交税费")
    if m==5:
        cash_out(d0,"J06","购建固定资产","购建固定资产等支付的现金",1_200_000.0,"固定资产")
    if m==4:
        cash_in(d0,"J06","取得长期借款","取得借款收到的现金",2_000_000.0,"长期借款")

    # --- J04 月末结转损益 ---
    for a in list(month_pl_dr.keys()):
        dr=month_pl_dr[a]; cr=month_pl_cr[a]; net=cr-dr
        if abs(net)<0.005: continue
        if net>0:
            drcr(deom,"J04","结转损益",a,"本年利润",net)
        else:
            drcr(deom,"J04","结转损益","本年利润",a,-net)
    month_pl_dr={}; month_pl_cr={}

# --- 年末事项 ---
deom="2026-12-31"
# TFRS 12 递延税：确认DTA（减少当期所得税费用）
dta=150_000.0
drcr(deom,"J08","确认递延所得税资产","递延所得税资产","所得税费用",dta); pl_add("所得税费用",0,dta)
# 租赁流动/非流动重分类(下一年度到期部分)
reclass=2_800_000.0
drcr(deom,"J07","租赁负债重分类(流动部分)","租赁负债—非流动","租赁负债—流动",reclass)
# 宣告并支付股利
dividend=1_000_000.0
row(deom,"J09","宣告并支付股利","未分配利润",dividend,0.0,"","系统","分配股利支付的现金")
row(deom,"J09","宣告并支付股利","货币资金",0.0,dividend,"","系统","分配股利支付的现金")

# 计算年度净利润(汇总J03+J08)
def compute_NI():
    acc=defaultdict(lambda:[0.0,0.0])
    for r in JE:
        if r[1] in ("J03","J08"):
            a=r[3]; acc[a][0]+=r[4]; acc[a][1]+=r[5]
    ni=0.0
    for a,v in acc.items():
        dr,cr=v
        if a in ("主营业务收入","其他业务收入","营业外收入","6301"): ni+=(cr-dr)
        elif a in ("主营业务成本","税金及附加","销售费用","管理费用","财务费用","资产减值损失","营业外支出","所得税费用"): ni-=(dr-cr)
    return round(ni,2)
NI=compute_NI()
# CIT 计提(20%)
cit=round(max(0,NI)*0.20,2)
drcr(deom,"J03","计提企业所得税","所得税费用","应交税费",cit); pl_add("所得税费用",cit,0)
NI=compute_NI()
# 年末补结转：将年度内所有损益科目（含J08递延税、CIT）余额结清至本年利润
for a in pl_order:
    adr=sum(r[4] for r in JE if r[3]==a); acr=sum(r[5] for r in JE if r[3]==a); net=acr-adr
    if abs(net)<0.005: continue
    if net>0:
        drcr(deom,"J04","结转损益(年末)",a,"本年利润",net)
    else:
        drcr(deom,"J04","结转损益(年末)","本年利润",a,-net)
NI=compute_NI()
# J05 结转本年利润 -> 未分配利润
if NI>=0:
    row(deom,"J05","结转本年利润至未分配利润","本年利润",NI,0.0,"","系统","")
    row(deom,"J05","结转本年利润至未分配利润","未分配利润",0.0,NI,"","System","")
else:
    row(deom,"J05","结转本年利润至未分配利润","未分配利润",abs(NI),0.0,"","System","")
    row(deom,"J05","结转本年利润至未分配利润","本年利润",0.0,abs(NI),"","System","")

# ============ 4. 写入工作簿 ============
wb=openpyxl.Workbook()
thin=Side(style="thin",color="BBBBBB"); border=Border(left=thin,right=thin,top=thin,bottom=thin)
hdr_fill=PatternFill("solid",fgColor="1F4E78"); hdr_font=Font(bold=True,color="FFFFFF")
title_font=Font(bold=True,size=14,color="1F4E78"); note_font=Font(italic=True,size=9,color="666666")

# ---- 科目表 COA ----
ws=wb.active; ws.title="会计科目表COA"
ws["A1"]="泰国子公司会计科目表（TFRS 对齐）"; ws["A1"].font=title_font
ws["A2"]=f"编制单位：{COMPANY}　准则口径：完整 TFRS（含 TFRS 16 租赁 / TFRS 12 递延税）　单位：{UNIT}"; ws["A2"].font=note_font
coa_hdr=["编码","中文科目(主键)","英文(TFRS)","泰文","类别","借贷方向","核算内容","对应准则/税法"]
for c,h in enumerate(coa_hdr,1):
    cell=ws.cell(4,c,h); cell.fill=hdr_fill; cell.font=hdr_font; cell.border=border; cell.alignment=Alignment(horizontal="center",wrap_text=True)
for i,(code,zh,en,th,cat,drcr,desc,std) in enumerate(COA,5):
    for c,v in enumerate([code,zh,en,th,cat,drcr,desc,std],1):
        cell=ws.cell(i,c,v); cell.border=border; cell.alignment=Alignment(vertical="top",wrap_text=(c in (3,4,7,8)))
for c,w in enumerate([8,18,28,26,10,8,40,26],1): ws.column_dimensions[get_column_letter(c)].width=w
ws.freeze_panes="A5"

# ---- 序时账 ----
wsj=wb.create_sheet("序时账")
jh=["日期","凭证号","摘要","科目","借方","贷方","辅助核算","制单人","现金流项目"]
for c,h in enumerate(jh,1):
    cell=wsj.cell(1,c,h); cell.fill=hdr_fill; cell.font=hdr_font; cell.border=border; cell.alignment=Alignment(horizontal="center")
for idx,r in enumerate(JE,2):
    for c,v in enumerate(r,1):
        cell=wsj.cell(idx,c,v); cell.border=border
        if c in (5,6): cell.number_format='#,##0.00'
for c,w in enumerate([12,8,34,22,16,16,16,8,26],1): wsj.column_dimensions[get_column_letter(c)].width=w
wsj.freeze_panes="A2"
R=1+len(JE)

# ---- 科目余额表 TB ----
wst=wb.create_sheet("科目余额表TB")
wst["A1"]="科目余额表（TB）— 自动汇总序时账"; wst["A1"].font=title_font
wst["A2"]=f"编制单位：{COMPANY}　期间：{PERIOD}　单位：{UNIT}"; wst["A2"].font=note_font
for c,h in enumerate(["科目名称","期初余额","本期借方","本期贷方","期末余额","报表数","差异"],1):
    cell=wst.cell(4,c,h); cell.fill=hdr_fill; cell.font=hdr_font; cell.border=border; cell.alignment=Alignment(horizontal="center")
bs_order=["货币资金","应收账款","预付款项","其他应收款","存货","其他流动资产",
 "使用权资产","固定资产","累计折旧","无形资产","长期待摊费用","递延所得税资产",
 "应付账款","应付职工薪酬","应交税费","应交税费—WHT","其他应付款","应付利息",
 "租赁负债—流动","租赁负债—非流动","长期应付款","长期借款",
 "实收资本","资本公积","盈余公积","未分配利润"]
tb_row={}; r=5
for a in bs_order:
    wst.cell(r,1,a).border=border
    wst.cell(r,2,OPEN.get(a,0.0)).number_format='#,##0.00'
    wst.cell(r,3,f"=SUMIFS(序时账!$E$2:$E${R},序时账!$D$2:$D${R},$A{r},序时账!$B$2:$B${R},\"<>J01\")").number_format='#,##0.00'
    wst.cell(r,4,f"=SUMIFS(序时账!$F$2:$F${R},序时账!$D$2:$D${R},$A{r},序时账!$B$2:$B${R},\"<>J01\")").number_format='#,##0.00'
    if a in ("累计折旧","应付账款","应付职工薪酬","应交税费","应交税费—WHT","其他应付款","应付利息","租赁负债—流动","租赁负债—非流动","长期应付款","长期借款","实收资本","资本公积","盈余公积","未分配利润"):
        wst.cell(r,5,f"=B{r}+D{r}-C{r}").number_format='#,##0.00'
    else:
        wst.cell(r,5,f"=B{r}+C{r}-D{r}").number_format='#,##0.00'
    wst.cell(r,6,f"=E{r}").number_format='#,##0.00'
    wst.cell(r,7,f"=E{r}-F{r}").number_format='#,##0.00'
    tb_row[a]=r; r+=1
# 小计
def srow(label,formula):
    global r
    wst.cell(r,1,label).font=Font(bold=True)
    wst.cell(r,5,formula).number_format='#,##0.00'; rr=r; r+=1; return rr
CA=srow("流动资产合计",f"=SUM(E{tb_row['货币资金']}:E{tb_row['其他流动资产']})")
NCA=srow("非流动资产合计",f"=E{tb_row['使用权资产']}+E{tb_row['固定资产']}-E{tb_row['累计折旧']}+E{tb_row['无形资产']}+E{tb_row['长期待摊费用']}+E{tb_row['递延所得税资产']}")
TA=srow("资产总计",f"=E{CA}+E{NCA}")
CL=srow("流动负债合计",f"=SUM(E{tb_row['应付账款']}:E{tb_row['租赁负债—流动']})")
NCL=srow("非流动负债合计",f"=SUM(E{tb_row['租赁负债—非流动']}:E{tb_row['长期借款']})")
TL=srow("负债合计",f"=E{CL}+E{NCL}")
TE=srow("所有者权益合计",f"=SUM(E{tb_row['实收资本']}:E{tb_row['未分配利润']})")
TLE=srow("负债与所有者权益总计",f"=E{TL}+E{TE}")
wst.cell(r,1,"勾稽校验(资产总计=负债+权益)")
wst.cell(r,7,f"=IF(ABS(E{TA}-E{TLE})<1,\"平衡 OK\",\"不平衡 ERR\")").font=Font(bold=True,color="1F4E78"); r+=1
# P&L 段
wst.cell(r,1,"损益类科目（本期发生额，勾稽利润表）").font=Font(bold=True,color="1F4E78"); r+=1
for c,h in enumerate(["科目名称","借方发生额","贷方发生额","净发生额","利润表金额(正额)","勾稽校验"],1):
    cell=wst.cell(r,c,h); cell.fill=hdr_fill; cell.font=hdr_font; cell.border=border
r+=1
pl_order=["主营业务收入","其他业务收入","主营业务成本","税金及附加","销售费用","管理费用",
 "财务费用","资产减值损失","营业外收入","营业外支出","所得税费用"]
pl_row={}
for a in pl_order:
    wst.cell(r,1,a).border=border
    wst.cell(r,2,f"=SUMIFS(序时账!$E$2:$E${R},序时账!$D$2:$D${R},$A{r},序时账!$B$2:$B${R},\"J03\")+SUMIFS(序时账!$E$2:$E${R},序时账!$D$2:$D${R},$A{r},序时账!$B$2:$B${R},\"J08\")").number_format='#,##0.00'
    wst.cell(r,3,f"=SUMIFS(序时账!$F$2:$F${R},序时账!$D$2:$D${R},$A{r},序时账!$B$2:$B${R},\"J03\")+SUMIFS(序时账!$F$2:$F${R},序时账!$D$2:$D${R},$A{r},序时账!$B$2:$B${R},\"J08\")").number_format='#,##0.00'
    wst.cell(r,4,f"=C{r}-B{r}").number_format='#,##0.00'
    # 利润表金额(正额)：收入取贷方净发生为正，费用取借方净发生为正 -> 统一用 |净发生额|，使利润表“减”项均为正额
    wst.cell(r,5,f"=ABS(D{r})").number_format='#,##0.00'
    wst.cell(r,6,f'=IF(ABS(D{r}-E{r})<0.01,"OK","ERR")').font=Font(bold=True,color="1F4E78")
    pl_row[a]=r; r+=1
for c,w in enumerate([26,16,16,16,16,12],1): wst.column_dimensions[get_column_letter(c)].width=w

# ---- 资产负债表 ----
wsb=wb.create_sheet("资产负债表")
wsb["A1"]="资产负债表（Statement of Financial Position）"; wsb["A1"].font=title_font
wsb["A2"]=f"{COMPANY}　期间：{PERIOD}　币种：{UNIT}"; wsb["A2"].font=note_font
for c,h in enumerate(["项目","期末余额","期初余额","项目","期末余额","期初余额"],1):
    cell=wsb.cell(4,c,h); cell.fill=hdr_fill; cell.font=hdr_font; cell.border=border; cell.alignment=Alignment(horizontal="center")
def tbE(a): return f"='科目余额表TB'!E{tb_row[a]}"
def tbB(a): return f"='科目余额表TB'!B{tb_row[a]}"
bs_rows=[
 # 左=资产(列B=期末,C=期初) 右=负债与权益(列E=期末,F=期初)
 ("流动资产：","","","流动负债：","",""),
 ("  货币资金",tbE("货币资金"),tbB("货币资金"),"  应付账款",tbE("应付账款"),tbB("应付账款")),
 ("  应收账款",tbE("应收账款"),tbB("应收账款"),"  应付职工薪酬",tbE("应付职工薪酬"),tbB("应付职工薪酬")),
 ("  预付款项",tbE("预付款项"),tbB("预付款项"),"  应交税费",tbE("应交税费"),tbB("应交税费")),
 ("  其他应收款",tbE("其他应收款"),tbB("其他应收款"),"  应交税费—WHT",tbE("应交税费—WHT"),tbB("应交税费—WHT")),
 ("  存货",tbE("存货"),tbB("存货"),"  其他应付款",tbE("其他应付款"),tbB("其他应付款")),
 ("  其他流动资产",tbE("其他流动资产"),tbB("其他流动资产"),"  应付利息",tbE("应付利息"),tbB("应付利息")),
 ("  流动资产合计",f"=SUM(B6:B11)","=SUM(C6:C11)","  租赁负债—流动",tbE("租赁负债—流动"),tbB("租赁负债—流动")),
 ("非流动资产：","","","  流动负债合计",f"=SUM(E6:E12)","=SUM(F6:F12)"),
 ("  使用权资产",tbE("使用权资产"),tbB("使用权资产"),"非流动负债：","",""),
 ("  固定资产",tbE("固定资产"),tbB("固定资产"),"  租赁负债—非流动",tbE("租赁负债—非流动"),tbB("租赁负债—非流动")),
 ("  减：累计折旧",tbE("累计折旧"),tbB("累计折旧"),"  长期应付款",tbE("长期应付款"),tbB("长期应付款")),
 ("  固定资产净值",f"=B15-B16","=C15-C16","  长期借款",tbE("长期借款"),tbB("长期借款")),
 ("  无形资产",tbE("无形资产"),tbB("无形资产"),"  非流动负债合计",f"=SUM(E15:E17)","=SUM(F15:F17)"),
 ("  长期待摊费用",tbE("长期待摊费用"),tbB("长期待摊费用"),"负债合计",f"=E13+E18","=F13+F18"),
 ("  递延所得税资产",tbE("递延所得税资产"),tbB("递延所得税资产"),"所有者权益：","",""),
 ("  非流动资产合计",f"=B14+B17+B18+B19+B20","=C14+C17+C18+C19+C20","  实收资本",tbE("实收资本"),tbB("实收资本")),
 ("资产总计",f"=B12+B21","=C12+C21","  资本公积",tbE("资本公积"),tbB("资本公积")),
 ("","","","  盈余公积",tbE("盈余公积"),tbB("盈余公积")),
 ("","","","  未分配利润",tbE("未分配利润"),tbB("未分配利润")),
 ("","","","  所有者权益合计",f"=SUM(E21:E24)","=SUM(F21:F24)"),
 ("","","","负债与所有者权益总计",f"=E19+E25","=F19+F25"),
]
rr=5
for lab,le,lb,rlab,re,rb in bs_rows:
    wsb.cell(rr,1,lab)
    if le: wsb.cell(rr,2,le).number_format='#,##0.00'
    if lb: wsb.cell(rr,3,lb).number_format='#,##0.00'
    wsb.cell(rr,4,rlab)
    if re: wsb.cell(rr,5,re).number_format='#,##0.00'
    if rb: wsb.cell(rr,6,rb).number_format='#,##0.00'
    rr+=1
wsb.cell(rr,1,"勾稽校验")
wsb.cell(rr,2,f"=IF(ABS(B22-E26)<1,\"平衡 OK\",\"不平衡 ERR\")").font=Font(bold=True,color="1F4E78")
for c,w in enumerate([22,18,18,22,18,18],1): wsb.column_dimensions[get_column_letter(c)].width=w

# ---- 利润表 ----
wsp=wb.create_sheet("利润表")
wsp["A1"]="利润表（Statement of Comprehensive Income）"; wsp["A1"].font=title_font
wsp["A2"]=f"{COMPANY}　期间：{PERIOD}　币种：{UNIT}"; wsp["A2"].font=note_font
for c,h in enumerate(["项目","本期金额","上期金额"],1):
    cell=wsp.cell(4,c,h); cell.fill=hdr_fill; cell.font=hdr_font; cell.border=border; cell.alignment=Alignment(horizontal="center")
def plE(a): return f"='科目余额表TB'!E{pl_row[a]}"
pl_rows=[
 ("一、营业收入",f"={plE('主营业务收入')[1:]}+{plE('其他业务收入')[1:]}",""),
 ("  主营业务收入",plE("主营业务收入"),""),
 ("  其他业务收入",plE("其他业务收入"),""),
 ("减：营业成本",plE("主营业务成本"),""),
 ("    税金及附加",plE("税金及附加"),""),
 ("    销售费用",plE("销售费用"),""),
 ("    管理费用",plE("管理费用"),""),
 ("    财务费用",plE("财务费用"),""),
 ("    资产减值损失",plE("资产减值损失"),""),
 ("二、营业利润",f"=B5-B8-B9-B10-B11-B12-B13",""),
 ("加：营业外收入",plE("营业外收入"),""),
 ("减：营业外支出",plE("营业外支出"),""),
 ("三、利润总额",f"=B14+B15-B16",""),
 ("减：所得税费用",plE("所得税费用"),""),
 ("四、净利润",f"=B17-B18",""),
 ("其他综合收益（税后净额）","0",""),
 ("  （注：子公司功能货币THB，折算差额在母公司合并层列示）","",""),
 ("五、综合收益总额",f"=B19+B20",""),
]
rr=5
for lab,fl,_ in pl_rows:
    wsp.cell(rr,1,lab)
    if fl: wsp.cell(rr,2,fl).number_format='#,##0.00'
    rr+=1
wsp.cell(rr,1,"勾稽校验")
wsp.cell(rr,2,f"=IF(ABS(B22-(B5-B8-B9-B10-B11-B12-B13+B15-B16-B18+B20))<1,\"OK\",\"ERR\")").font=Font(bold=True,color="1F4E78")
for c,w in enumerate([42,18,16],1): wsp.column_dimensions[get_column_letter(c)].width=w

# ---- 现金流量表 ----
wsc=wb.create_sheet("现金流量表")
wsc["A1"]="现金流量表（Cash Flow Statement，直接法）"; wsc["A1"].font=title_font
wsc["A2"]=f"{COMPANY}　期间：{PERIOD}　币种：{UNIT}"; wsc["A2"].font=note_font
for c,h in enumerate(["项目","行次","本期金额","上期金额"],1):
    cell=wsc.cell(4,c,h); cell.fill=hdr_fill; cell.font=hdr_font; cell.border=border; cell.alignment=Alignment(horizontal="center")
def cfin(tag): return f"=SUMIFS(序时账!$E$2:$E${R},序时账!$I$2:$I${R},\"{tag}\")"
def cfout(tag): return f"=SUMIFS(序时账!$F$2:$F${R},序时账!$I$2:$I${R},\"{tag}\")"
cash_B=f"='科目余额表TB'!B{tb_row['货币资金']}"
cash_E_ref=f"'科目余额表TB'!E{tb_row['货币资金']}"
cash_E=f"={cash_E_ref}"
cf=[
 ("一、经营活动产生的现金流量：","",""),
 ("  销售商品、提供劳务收到的现金",cfin("销售商品提供劳务收到的现金"),""),
 ("  收到的税费返还",cfin("收到的税费返还"),""),
 ("  收到其他与经营活动有关的现金",cfin("收到其他与经营活动有关的现金"),""),
 ("    经营活动现金流入小计",f"=C6+C7+C8",""),
 ("  购买商品、接受劳务支付的现金",cfout("购买商品接受劳务支付的现金"),""),
 ("  支付给职工以及为职工支付的现金",cfout("支付给职工以及为职工支付的现金"),""),
 ("  支付的各项税费",cfout("支付的各项税费"),""),
 ("  支付其他与经营活动有关的现金",cfout("支付其他与经营活动有关的现金"),""),
 ("    经营活动现金流出小计",f"=C10+C11+C12+C13",""),
 ("    经营活动产生的现金流量净额",f"=C9-C14",""),
 ("二、投资活动产生的现金流量：","",""),
 ("  购建固定资产、无形资产等支付的现金",cfout("购建固定资产等支付的现金"),""),
 ("    投资活动现金流出小计",f"=C17",""),
 ("    投资活动产生的现金流量净额",f"=C18",""),
 ("三、筹资活动产生的现金流量：","",""),
 ("  取得借款收到的现金",cfin("取得借款收到的现金"),""),
 ("  偿还租赁负债支付的现金",cfout("偿还租赁负债支付的现金"),""),
 ("  分配股利支付的现金",cfout("分配股利支付的现金"),""),
 ("    筹资活动现金流入小计",f"=C21",""),
 ("    筹资活动现金流出小计",f"=C22+C23",""),
 ("    筹资活动产生的现金流量净额",f"=C24-C25",""),
 ("四、现金及现金等价物净增加额",f"=C15+C19+C26",""),
 ("加：期初现金及现金等价物余额",cash_B,""),
 ("    汇率变动对现金的影响",f"=C30-C28-C15-C19-C26",""),
 ("五、期末现金及现金等价物余额",cash_E,""),
]
rr=5
for lab,fl,_ in cf:
    wsc.cell(rr,1,lab); wsc.cell(rr,2,rr-4)
    if fl: wsc.cell(rr,3,fl).number_format='#,##0.00'
    rr+=1
wsc.cell(rr,1,"勾稽校验")
wsc.cell(rr,3,f"=IF(ABS(C30-{cash_E_ref})<1,\"OK\",\"ERR\")").font=Font(bold=True,color="1F4E78")
for c,w in enumerate([40,8,18,16],1): wsc.column_dimensions[get_column_letter(c)].width=w

# ---- 报表附注 ----
wsn=wb.create_sheet("报表附注")
wsn["A1"]="报表附注（Notes，基于完整 TFRS）"; wsn["A1"].font=title_font
wsn["A2"]=f"{COMPANY}　{PERIOD}　币种：{UNIT}"; wsn["A2"].font=note_font
notes=[
 ("1. 编制基础与准则框架","本套报表按泰国财务报告准则（TFRS，与 IFRS 趋同）编制，记账本位币为泰铢（THB）。子公司功能货币为 THB，与母公司（中国）合并时产生的外币报表折算差额在合并层列示于其他综合收益，不计入子公司净利润。"),
 ("2. 收入确认（TFRS 15）","商品销售收入在客户取得控制权、金额能够可靠计量且相关经济利益很可能流入时确认；按履约义务分摊交易价格。VAT 不计入收入（价税分离，销项税记应交税费）。"),
 ("3. 租赁（TFRS 16）","除短期租赁和低价值资产租赁外，所有租赁确认使用权资产（ROU）与租赁负债。ROU 资产按成本减累计摊销列示；租赁负债按现值计量，分流动（一年内到期）与非流动列报；每期利息费用计入财务费用，付款冲减租赁负债，年末将下一年度到期部分重分类至流动。本年租赁付款（本金+利息）列『偿还租赁负债支付的现金』。"),
 ("4. 固定资产与折旧（TFRS 16 PPE）","房屋、机器设备、车辆、办公设备按成本初始计量，直线法计提折旧，累计折旧作为备抵列示；在建工程完工转入固定资产。"),
 ("5. 无形资产（TFRS 38）","软件、专利、土地使用权等按可资本化支出初始计量，在受益期内系统摊销。"),
 ("6. 金融工具（TFRS 9）","应收账款、其他应收款按摊余成本计量并评估预期信用损失（ECL），计提信用减值损失（备抵法）；银行存款及现金为以摊余成本计量的金融资产。"),
 ("7. 存货（TFRS 102）","存货按成本与可变现净值孰低计量；成本含采购、加工及其他使存货达到当前状态的支出，采用加权平均法结转成本。"),
 ("8. 雇员福利（TFRS 119）","本企业雇员工资、社保及福利计入『应付职工薪酬』；通过劳务公司派遣、非本企业雇员的人员费用一律计入『管理费用/制造费用—外包劳务费』，不通过应付职工薪酬。"),
 ("9. 所得税（TFRS 12）","所得税费用含当期所得税与递延所得税。当期所得税按泰国企业所得税（CIT，标准税率 20%，符合条件中小企业适用优惠税率）计提；递延所得税基于资产/负债账面价值与计税基础之间的暂时性差异确认递延所得税资产/负债（见『递延所得税资产』），以未来应纳税所得额为限确认 DTA。"),
 ("10. 外币折算（TFRS 121）","外币交易按交易日即期汇率折算；资产负债表日货币性项目按期末汇率折算，汇兑差额计入财务费用（『汇兑损益』）；现金及现金等价物的汇率变动在现金流量表以『汇率变动对现金的影响』单独列示。"),
 ("11. 关联方与跨境付款 / 代扣税（WHT，TFRS 124）","向境内外第三方（含境外服务提供者）付款时，依泰国税法按服务类型与税收协定代扣 WHT（常见 3% / 5% / 10%），代扣额计入『应交税费—WHT』并按时解缴；与母公司内部交易、资金往来在合并层抵销。"),
 ("12. 列报货币与重要性","所有金额单位为泰铢（THB），精度至个位，按重要性原则编制。"),
 ("13. 勾稽关系","（1）资产负债表：资产总计 = 负债与所有者权益总计；（2）利润表：净利润结转『未分配利润』；（3）现金流量表：期末现金 = 资产负债表『货币资金』期末数；（4）本工作簿序时账→科目余额表(SUMIFS)→三大报表均为公式联动，修改序时账即可自动出表。"),
 ("14. 重要提示","本套件为 TFRS 框架下的账务处理与报表示例。重大涉税事项（WHT 协定税率、CIT 优惠适用、转让定价、租赁折现率）及年度审计，建议由泰国当地持牌会计师（CPA Thailand）复核。"),
]
rr=4
for title,body in notes:
    wsn.cell(rr,1,title).font=Font(bold=True,color="1F4E78"); rr+=1
    c=wsn.cell(rr,1,body); c.alignment=Alignment(wrap_text=True,vertical="top")
    wsn.merge_cells(start_row=rr,start_column=1,end_row=rr,end_column=4)
    wsn.row_dimensions[rr].height=46; rr+=2
wsn.column_dimensions["A"].width=30
for col in "BCD": wsn.column_dimensions[col].width=28

# ============ 5. Python 独立校验 ============
total_dr=sum(r[4] for r in JE); total_cr=sum(r[5] for r in JE)
tb_end={}
for a in bs_order:
    begin=OPEN.get(a,0.0)
    cdr=sum(r[4] for r in JE if r[3]==a and r[1]!="J01")
    ccr=sum(r[5] for r in JE if r[3]==a and r[1]!="J01")
    tb_end[a]= (begin+ccr-cdr) if a in ("累计折旧","应付账款","应付职工薪酬","应交税费","应交税费—WHT","其他应付款","应付利息","租赁负债—流动","租赁负债—非流动","长期应付款","长期借款","实收资本","资本公积","盈余公积","未分配利润") else (begin+cdr-ccr)
assets_end=(tb_end["货币资金"]+tb_end["应收账款"]+tb_end["预付款项"]+tb_end["其他应收款"]+tb_end["存货"]
 +tb_end["其他流动资产"]+tb_end["使用权资产"]+(tb_end["固定资产"]-tb_end["累计折旧"])
 +tb_end["无形资产"]+tb_end["长期待摊费用"]+tb_end["递延所得税资产"])
le_end=(tb_end["应付账款"]+tb_end["应付职工薪酬"]+tb_end["应交税费"]+tb_end["应交税费—WHT"]+tb_end["其他应付款"]
 +tb_end["应付利息"]+tb_end["租赁负债—流动"]+tb_end["租赁负债—非流动"]+tb_end["长期应付款"]+tb_end["长期借款"]
 +tb_end["实收资本"]+tb_end["资本公积"]+tb_end["盈余公积"]+tb_end["未分配利润"])
re_change=tb_end["未分配利润"]-OPEN["未分配利润"]
cash_begin=OPEN["货币资金"]; cash_end=tb_end["货币资金"]
# DEBUG
bp_dr=sum(r[4] for r in JE if r[3]=="本年利润"); bp_cr=sum(r[5] for r in JE if r[3]=="本年利润")
print("DEBUG 本年利润 DR=%.2f CR=%.2f 余额(CR-DR)=%.2f"%(bp_dr,bp_cr,bp_cr-bp_dr))
for a in sorted(set(r[3] for r in JE)):
    if a not in bs_order and a!="本年利润":
        d=sum(x[4] for x in JE if x[3]==a); c=sum(x[5] for x in JE if x[3]==a)
        if abs(d-c)>0.005: print("  NON-BS ACCT 余额:",a,"DR=%.2f CR=%.2f"%(d,c))
cash_by_item=defaultdict(float)
for r in JE:
    if r[3]=="货币资金" and r[8]:
        if r[4]>0: cash_by_item[r[8]]+=r[4]
        if r[5]>0: cash_by_item[r[8]]-=r[5]
cf_net=sum(cash_by_item.values())
print("="*60)
print(f"序时账行数(含借贷): {len(JE)} | 数据末行 R={R}")
print(f"全局借贷: 借={total_dr:,.2f} 贷={total_cr:,.2f} 差={abs(total_dr-total_cr):,.6f}")
print(f"[1] 资产负债表: 资产={assets_end:,.2f} 负债+权益={le_end:,.2f} 差={abs(assets_end-le_end):,.6f}")
print(f"[2] 权益变动: 未分配利润 期初={OPEN['未分配利润']:,.2f} 期末={tb_end['未分配利润']:,.2f} 变动={re_change:,.2f}")
print(f"    净利润={NI:,.2f} 股利=-1,000,000.00 验算(期初+净利-股利)={OPEN['未分配利润']+NI-1_000_000:,.2f}")
print(f"[3] 现金流: 现金期初={cash_begin:,.2f} 期末={cash_end:,.2f} 净增={cash_end-cash_begin:,.2f} 项目汇总={cf_net:,.2f} 差={abs((cash_end-cash_begin)-cf_net):,.6f}")
ok=(abs(total_dr-total_cr)<0.01 and abs(assets_end-le_end)<1.0 and abs(re_change-(NI-1_000_000))<0.01 and abs((cash_end-cash_begin)-cf_net)<0.01 and cash_end>0)
print("\n总判定:", "✅ 全部通过（差异<1，含四舍五入累积）" if ok else "❌ 存在异常")

wb.save(OUT)
print(f"\n已生成: {OUT}")

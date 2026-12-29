import io

p = 'fragments/page-04.xml'
s = io.open(p, encoding='utf-8').read()
pairs = [
    ('KR2</span>　5—6月完成审计补资料与问询回复，7月后收尾，30笔调整全部入账',
     'KR2</span>　5—6月完成审计补资料，7月后收尾'),
    ('KR1</span>　9月定稿258个会计科目与三表勾稽规则（14类取数公式）',
     'KR1</span>　10月定稿258个会计科目与三表勾稽规则（14类取数公式）'),
    ('KR2</span>　10月将218页Journal PDF转为3,798条分录，借贷各6.75亿泰铢平衡',
     'KR2</span>　11月将218页Journal PDF转为3,798条分录，借贷各6.75亿泰铢平衡'),
]
for a, b in pairs:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
io.open(p, 'w', encoding='utf-8').write(s)

p = 'fragments/page-05.xml'
s = io.open(p, encoding='utf-8').read()
old = '''<shape type="rect" topLeftX="56" topLeftY="464" width="848" height="30">
  <fill><fillColor color="rgba(232,240,255,1)"/></fill>
</shape>
<shape type="text" topLeftX="68" topLeftY="468" width="828" height="22">
  <content textType="body" fontSize="10.5" color="rgba(10,26,74,1)" fontFamily="Microsoft YaHei" textAlign="left" verticalAlign="middle">
    <p><span bold="true" color="rgba(3,52,170,1)">日常台账与报表：</span>泰国GY应付账款台账（出纳登记供应部票据、财务复核）｜月度产值表（每月出具，供蔡总查看当月生产产值）。</p>
  </content>
</shape>'''
new = '''<shape type="rect" topLeftX="56" topLeftY="460" width="848" height="40">
  <fill><fillColor color="rgba(232,240,255,1)"/></fill>
</shape>
<shape type="text" topLeftX="68" topLeftY="463" width="828" height="36">
  <content textType="body" fontSize="9.5" color="rgba(10,26,74,1)" fontFamily="Microsoft YaHei" textAlign="left" verticalAlign="middle" lineSpacing="multiple:1.3">
    <p><span bold="true" color="rgba(3,52,170,1)">对母公司月度管理报表：</span>泰国启元毛利表（6—11月连续6期）｜坏账计提表｜月度资金费用预算（期初现金、采购、工资社保，折人民币）。</p>
    <p><span bold="true" color="rgba(3,52,170,1)">日常台账与报表：</span>泰国GY应付账款台账（出纳登记供应部票据、财务复核）｜月度产值表（每月出具，供蔡总查看当月生产产值）。</p>
  </content>
</shape>'''
assert s.count(old) == 1
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')
import io

def rep(p, pairs):
    s = io.open(p, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (p, a, s.count(a))
        s = s.replace(a, b)
    io.open(p, 'w', encoding='utf-8').write(s)

rep('authoring/slide-01.xml', [('单位/部门：公元股份 财务部', '单位/部门：浙江公元新能源 - 财务部')])
rep('authoring/slide-13.xml', [
    ('岗位配置、双岗互校与出纳带教', '出纳带教'),
    ('承担除出纳外全盘账务，资金、对账、结账双人核对；带教出纳合规逻辑',
     '承担除出纳外全盘账务，资金、对账、结账；带教出纳合规逻辑'),
])
old = '<p><span bold="true" color="rgba(3,52,170,1)">报表纪律：</span>每期三表勾稽相符、附注随表出具；报表口径与审计口径衔接，每个数字可追溯到凭证号。</p>'
new = '<p><span bold="true" color="rgba(3,52,170,1)">日常台账与报表：</span>泰国GY应付账款台账（出纳登记供应部票据、财务复核）｜月度产值表（每月出具，供蔡总查看当月生产产值）。</p>'
rep('fragments/page-05.xml', [(old, new)])
print('patched')
import io
p = 'fragments/page-05.xml'
s = io.open(p, encoding='utf-8').read()
old_tr = '''  <tr height="32">
    <td><fill><fillColor color="rgba(255,255,255,1)"/></fill><content textType="body" fontSize="10.5" color="rgba(31,41,64,1)" textAlign="left"><p>年度报表支撑（账套＋审计调整）</p></content></td>
    <td><fill><fillColor color="rgba(255,255,255,1)"/></fill><content textType="body" fontSize="10.5" color="rgba(31,41,64,1)" textAlign="center"><p>一次性</p></content></td>
    <td><fill><fillColor color="rgba(255,255,255,1)"/></fill><content textType="body" fontSize="10.5" bold="true" color="rgba(3,52,170,1)" textAlign="center"><p>3套／30笔</p></content></td>
    <td><fill><fillColor color="rgba(255,255,255,1)"/></fill><content textType="body" fontSize="10.5" color="rgba(31,41,64,1)" textAlign="left"><p>2024—2026三年度账套；审计调整入账</p></content></td>
  </tr>'''
new_tr = '''  <tr height="32">
    <td><fill><fillColor color="rgba(255,255,255,1)"/></fill><content textType="body" fontSize="10.5" color="rgba(31,41,64,1)" textAlign="left"><p>对母公司月度管理报表（4类）</p></content></td>
    <td><fill><fillColor color="rgba(255,255,255,1)"/></fill><content textType="body" fontSize="10.5" color="rgba(31,41,64,1)" textAlign="center"><p>每月</p></content></td>
    <td><fill><fillColor color="rgba(255,255,255,1)"/></fill><content textType="body" fontSize="10.5" bold="true" color="rgba(3,52,170,1)" textAlign="center"><p>4类</p></content></td>
    <td><fill><fillColor color="rgba(255,255,255,1)"/></fill><content textType="body" fontSize="10.5" color="rgba(31,41,64,1)" textAlign="left"><p>潘晨怡／王娅／胡赛赛</p></content></td>
  </tr>'''
assert s.count(old_tr) == 1
s = s.replace(old_tr, new_tr)
old_line = '<p><span bold="true" color="rgba(3,52,170,1)">对母公司月度管理报表：</span>泰国启元毛利表（6—11月连续6期）｜坏账计提表｜月度资金费用预算（期初现金、采购、工资社保，折人民币）。</p>'
new_line = '<p><span bold="true" color="rgba(3,52,170,1)">对母公司月度报表：</span>毛利表（6—11月6期）、坏账计提表→潘晨怡｜资金费用预算→王娅｜银行存款盘点表（每月6号前）→胡赛赛。</p>'
assert s.count(old_line) == 1
s = s.replace(old_line, new_line)
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')
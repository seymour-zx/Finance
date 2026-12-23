import io

def rep(p, pairs):
    s = io.open(p, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (p, a, s.count(a))
        s = s.replace(a, b)
    io.open(p, 'w', encoding='utf-8').write(s)

# page 4: merge user edits + CAS matching
rep('fragments/page-04.xml', [
    ('KR1</span>　5—11月连续7期按期出具三表及附注，按期率7/7',
     'KR1</span>　5—11月连续7期按期出具三表，完成率7/7'),
    ('KR2</span>　11月将218页Journal PDF转为3,798条分录，借贷各6.75亿泰铢平衡',
     'KR2</span>　11月将事务所提供的218页Journal转为3,798条分录，并与集团CAS报表逐项匹配'),
])

# page 5: 28份 -> 21份, 附注 row -> 三表勾稽校验, 按期率 -> 完成率
rep('fragments/page-05.xml', [
    ('<p>报表交付：7期28份报表及附注，按期率100%</p>',
     '<p>报表交付：7期21份三表，完成率100%</p>'),
    ('<p>报表及附注</p>', '<p>三张主表</p>'),
    ('<p>7期 × 4类，当期出具</p>', '<p>7期 × 3类，当期出具</p>'),
    ('<p>4<span fontSize="15" fontFamily="Microsoft YaHei"> 类</span></p>',
     '<p>3<span fontSize="15" fontFamily="Microsoft YaHei"> 类</span></p>'),
    ('<p>资产负债表·利润表·现金流量表·附注</p>', '<p>资产负债表·利润表·现金流量表</p>'),
    ('<p>按期交付率</p>', '<p>完成率</p>'),
    ('''    <td><fill><fillColor color="rgba(244,247,252,1)"/></fill><content textType="body" fontSize="10.5" color="rgba(31,41,64,1)" textAlign="left"><p>财务报表附注</p></content></td>
    <td><fill><fillColor color="rgba(244,247,252,1)"/></fill><content textType="body" fontSize="10.5" color="rgba(31,41,64,1)" textAlign="center"><p>随月报</p></content></td>
    <td><fill><fillColor color="rgba(244,247,252,1)"/></fill><content textType="body" fontSize="10.5" bold="true" color="rgba(3,52,170,1)" textAlign="center"><p>7期</p></content></td>
    <td><fill><fillColor color="rgba(244,247,252,1)"/></fill><content textType="body" fontSize="10.5" color="rgba(31,41,64,1)" textAlign="left"><p>随表出具，报送方主管、母公司财务</p></content></td>''',
     '''    <td><fill><fillColor color="rgba(244,247,252,1)"/></fill><content textType="body" fontSize="10.5" color="rgba(31,41,64,1)" textAlign="left"><p>三表勾稽校验</p></content></td>
    <td><fill><fillColor color="rgba(244,247,252,1)"/></fill><content textType="body" fontSize="10.5" color="rgba(31,41,64,1)" textAlign="center"><p>每期</p></content></td>
    <td><fill><fillColor color="rgba(244,247,252,1)"/></fill><content textType="body" fontSize="10.5" bold="true" color="rgba(3,52,170,1)" textAlign="center"><p>7期</p></content></td>
    <td><fill><fillColor color="rgba(244,247,252,1)"/></fill><content textType="body" fontSize="10.5" color="rgba(31,41,64,1)" textAlign="left"><p>试算平衡，三表勾稽相符</p></content></td>'''),
])

# page 7: remove 附注 and 30笔; 02 big number -> 0 逾期
rep('fragments/page-07.xml', [
    ('5—11月完成7期三表及附注，11月末', '5—11月完成7期三表，11月末'),
    ('5—6月补资料、回复问询，7月后收尾，30笔调整入账；税费清缴',
     '5—6月补资料、回复问询，7月后收尾；税费清缴'),
    ('<p>30<span fontSize="14" fontFamily="Microsoft YaHei"> 笔</span></p>',
     '<p>0<span fontSize="14" fontFamily="Microsoft YaHei"> 逾期</span></p>'),
    ('<p>审计调整入账（5—7月）</p>', '<p>各税种按期申报</p>'),
    ('258个科目、877张凭证、3,798条分录，2025年与源TB零差异。',
     '258个科目、877张凭证、3,798条分录，与集团CAS报表匹配、2025年与源TB零差异。'),
])

# page 8: 11月 node wording
rep('fragments/page-08.xml', [
    ('<p>218页2025 Journal PDF解析为序时账：875张凭证、3,798条分录，借贷各6.75亿泰铢。</p>',
     '<p>事务所提供218页2025 Journal，转875张凭证、3,798条分录，与集团CAS报表匹配。</p>'),
])

# page 10: reframe innovation 02 around CAS matching
rep('fragments/page-10.xml', [
    ('<p>将218页2025 Journal PDF解析为可检索的Excel序时账：3,798条分录全部平衡，借贷各675,193,743.11泰铢；附注1—10与审计底稿28项明细零差异。另将5个账户银行流水PDF补录并合并为全账户一张表，9月证监局检查按期交付。</p>',
     '<p>以事务所提供的218页2025 Journal为起点，转3,798条分录并与集团CAS报表逐项匹配，差异可追溯；附注1—10与审计底稿28项明细零差异。另补录5个账户银行流水PDF、合并为全账户一张表，9月证监局检查按期交付。</p>'),
    ('<p>218页 → 3,798条</p>', '<p>3,798条 ↔ CAS报表</p>'),
    ('<p>PDF序时账与银行流水结构化</p>', '<p>序时账与集团CAS报表逐项匹配</p>'),
])
print('ok')
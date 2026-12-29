import io
p = 'fragments/page-05.xml'
s = io.open(p, encoding='utf-8').read()
old = '同比为2025年1—11月同口径；未经审计。'
new = '同比为2025年1—11月同口径；未经审计。经营结果为公司整体口径，本人2026年5月入职，岗位职责为核算、报表与合规支撑，不将其列为本年度个人OKR。'
assert s.count(old) == 1
io.open(p, 'w', encoding='utf-8').write(s.replace(old, new))
print('ok')
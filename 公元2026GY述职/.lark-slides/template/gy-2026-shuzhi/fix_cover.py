import io
p = 'authoring/slide-01.xml'
s = io.open(p, encoding='utf-8').read()
old = '>述职人：郑 協</span>'
new = '>述职人：郑 協        入职时间：2026年5月</span>'
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')
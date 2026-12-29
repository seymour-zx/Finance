import io
p = 'fragments/page-08.xml'
s = io.open(p, encoding='utf-8').read()
a = '审计后续7月后收尾，30笔调整入账。'
b = '审计后续7月后收尾。'
assert s.count(a) == 1
io.open(p, 'w', encoding='utf-8').write(s.replace(a, b))
print('ok')
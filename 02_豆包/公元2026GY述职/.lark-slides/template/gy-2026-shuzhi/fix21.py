import io
p = 'fragments/page-05.xml'
s = io.open(p, encoding='utf-8').read()
a = '<p>28<span fontSize="15" fontFamily="Microsoft YaHei"> 份</span></p>'
b = '<p>21<span fontSize="15" fontFamily="Microsoft YaHei"> 份</span></p>'
assert s.count(a) == 1
io.open(p, 'w', encoding='utf-8').write(s.replace(a, b))
print('ok')
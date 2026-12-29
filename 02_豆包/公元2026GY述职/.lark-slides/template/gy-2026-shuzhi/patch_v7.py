import io

def rep(p, pairs):
    s = io.open(p, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (p, a, s.count(a))
        s = s.replace(a, b)
    io.open(p, 'w', encoding='utf-8').write(s)

rep('fragments/page-07.xml', [('<p>9月完成会计科目与三表勾稽设计；', '<p>10月完成会计科目与三表勾稽设计；')])
rep('fragments/page-08.xml', [
    ('<p>09月</p>', '<p>__TMP__</p>'),
    ('<p>10月</p>', '<p>11月</p>'),
    ('<p>__TMP__</p>', '<p>10月</p>'),
])
print('ok')
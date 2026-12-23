# -*- coding: utf-8 -*-
import io
base = 'fragments/'
edits = {
 'page-05.xml': [
   ('<p>对母公司月度管理报表（4类）</p>', '<p>对母公司月度管理报表（3类）</p>'),
   ('textAlign="center"><p>4类</p>', 'textAlign="center"><p>3类</p>'),
   ('毛利表（6—11月6期）、坏账计提表→潘晨怡', '毛利表（6—11月6期）→潘晨怡'),
 ],
 'page-10.xml': [
   ('9月证监局检查按期交付。', '9月向集团公司按期提供证监局所需资料。'),
 ],
 'page-15.xml': [
   ('报表时效未达标。', '报表出具效率有优化空间。'),
 ],
 'page-08.xml': [
   ('转875张凭证、3,798条分录', '转877张凭证、3,798条分录'),
 ],
}
for fn, reps in edits.items():
    s = io.open(base + fn, encoding='utf-8').read()
    for a, b in reps:
        assert s.count(a) == 1, (fn, a)
        s = s.replace(a, b)
    io.open(base + fn, 'w', encoding='utf-8').write(s)
    print('ok', fn)
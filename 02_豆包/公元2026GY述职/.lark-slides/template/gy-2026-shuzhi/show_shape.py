# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
path = sys.argv[1]
s = open(path, encoding='utf-8').read()
for sid in sys.argv[2:]:
    marker = 'id="%s"' % sid
    i = s.find(marker)
    if i < 0:
        print("NOT FOUND", sid)
        continue
    j = s.rfind('<', 0, i)
    k = s.find('</shape>', i)
    print("=== ", sid, " ===")
    print(s[j:k + 8])
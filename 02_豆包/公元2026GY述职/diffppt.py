# -*- coding: utf-8 -*-
import zipfile, re, sys, io, difflib
from xml.etree import ElementTree as ET
NS = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
def dump(path):
    z = zipfile.ZipFile(path)
    names = sorted([n for n in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml$', n)], key=lambda n: int(re.findall(r'\d+', n)[0]))
    out = {}
    for n in names:
        root = ET.fromstring(z.read(n))
        paras = []
        for p in root.iter(NS + 'p'):
            t = ''.join(x.text or '' for x in p.iter(NS + 't'))
            if t.strip():
                paras.append(t.strip())
        out[int(re.findall(r'\d+', n)[0])] = paras
    return out
a = dump(sys.argv[1]); b = dump(sys.argv[2])
for k in sorted(set(a) | set(b)):
    if a.get(k) != b.get(k):
        print('=== slide', k)
        for line in difflib.unified_diff(a.get(k, []), b.get(k, []), lineterm='', n=0):
            print(line)
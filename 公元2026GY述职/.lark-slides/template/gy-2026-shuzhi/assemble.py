# -*- coding: utf-8 -*-
"""Assemble one content page: skeleton + hand-authored fragment -> authoring/slide-NN.xml
Usage: python assemble.py <final_page_no>
"""
import sys, re, os

BASE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(BASE, 'manifest', 'content-skeletons')
FR = os.path.join(BASE, 'fragments')
OUT = os.path.join(BASE, 'authoring')

page = sys.argv[1]
skel = open(os.path.join(SK, 'slide-04.content-skeleton.xml'), encoding='utf-8').read()
frag = open(os.path.join(FR, 'page-%s.xml' % page), encoding='utf-8').read()

# strip comments and group wrappers (local lint does not know <group>)
skel = re.sub(r'<!--.*?-->', '', skel, flags=re.S)
skel = re.sub(r'<group[^>]*>', '', skel)
skel = skel.replace('</group>', '').replace('width="1.25"', 'width="1"')
# remove root id so +add-slide never collides
skel = re.sub(r'<slide xmlns="https://www.larkoffice.com/sml/2.0" id="[^"]*">',
              '<slide xmlns="https://www.larkoffice.com/sml/2.0">', skel, count=1)

# give every authored top-level element a fresh id (avoids id collision and template-copy heuristics)
counter = [0]
def add_id(m):
    counter[0] += 1
    return '<%s id="c%s_%02d"%s' % (m.group(1), page, counter[0], m.group(2))
frag = re.sub(r'(?m)^<(shape|line|table|img|icon|chart|embed)(\s|>)', add_id, frag)
print('fragment elements:', counter[0])

# insert fragment before </data>
idx = skel.rfind('</data>')
assert idx > 0
s = skel[:idx] + '\n' + frag + '\n' + skel[idx:]
out = os.path.join(OUT, 'slide-%s.xml' % page)
open(out, 'w', encoding='utf-8', newline='\n').write(s)
print('written', out, len(s))
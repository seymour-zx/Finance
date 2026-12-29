# -*- coding: utf-8 -*-
"""Render one fixed_template page (cover / toc / chapter) into authoring/.
Usage: python render_fixed.py <page_no>
"""
import sys, re, io, os

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, 'source-slides')
OUT = os.path.join(BASE, 'authoring')
os.makedirs(OUT, exist_ok=True)

CHAPTER_SUB = {
    3: '对照年度目标，盘点岗位指标与核算主体经营结果',
    5: '全盘核算、审计合规与账套体系建设',
    7: '从手工台账到数字化账套，再到准则衔接',
    9: '单岗协同、知识沉淀与岗位备份',
    11: '正视差距，明确2027年准则切换路线',
}


def drop_shape(s, sid):
    marker = 'id="%s"' % sid
    i = s.find(marker)
    assert i > 0, sid
    j = s.rfind('<', 0, i)
    # include preceding whitespace/newline
    while j > 0 and s[j - 1] in ' \t':
        j -= 1
    k = s.find('</shape>', i) + len('</shape>')
    # if self-closing? all these are paired with content
    return s[:j] + s[k:]


def set_y(s, sid, y):
    marker = 'id="%s"' % sid
    i = s.find(marker)
    assert i > 0, sid
    j = s.rfind('<shape', 0, i)
    k = s.find('>', i)
    seg = s[j:k]
    seg2 = re.sub(r'topLeftY="[^"]*"', 'topLeftY="%s"' % y, seg, count=1)
    return s[:j] + seg2 + s[k:]


def cover(s):
    s = s.replace('width="910" height="65.4" topLeftX="59.049999999999955"',
                  'width="880" height="65.4" topLeftX="59.049999999999955"')
    s = s.replace('2026 年度管理干部述职报告（模板）', '2026 年度管理干部述职报告')
    s = s.replace('单位/部门：＿＿＿＿＿＿        岗位：＿＿＿＿＿＿',
                  '单位/部门：公元股份 财务部        岗位：泰国子公司财务')
    s = s.replace('述职人：＿＿＿＿＿＿　　　', '述职人：郑 協')
    # remove root id so update is clean
    s = s.replace('<slide xmlns="https://www.larkoffice.com/sml/2.0" id="pMM">',
                  '<slide xmlns="https://www.larkoffice.com/sml/2.0">')
    note = ('<note><content textType="body"><p>各位领导，我是财务部郑協，负责泰国子公司除出纳外的全盘账务。'
            '下面我从年度指标达成、重点履职、创新突破、团队协同和次年规划五个方面，汇报2026年度的工作。</p></content></note>')
    s = s.replace('</slide>', note + '</slide>')
    return s


def toc(s):
    # normalize the decorative left panel to stay inside the canvas
    s = s.replace('topLeftX="-6.621417322834645"', 'topLeftX="0"')
    s = s.replace('width="385.08574803149605"', 'width="378.46"')
    s = drop_shape(s, 'bnc')
    s = s.replace('width="302.4" height="18.72"', 'width="302.4" height="32"')
    s = s.replace('width="255.6" height="29.05"', 'width="246" height="29.05"')
    # remove chapter 06 row (num, title, bottom line) and the line above it
    for sid in ['bnD', 'bnU', 'bnl']:
        s = drop_shape(s, sid)
    # 5 rows evenly spaced: title y = 185.76 + 60*i ; num = +1.44 ; line = +37.44
    rows = [
        ('bnY', 'bnG', 'bnw', 0),
        ('bnz', 'bnb', 'bnP', 1),
        ('bns', 'bnS', 'bnT', 2),
        ('bnX', 'bnu', 'bnj', 3),
        ('bna', 'bne', 'bnW', 4),
    ]
    for num, title, line, idx in rows:
        ty = 185.76 + 60 * idx
        s = set_y(s, title, ty)
        s = set_y(s, num, ty + 1.44)
        s = set_y(s, line, ty + 37.44)
    s = s.replace('<slide xmlns="https://www.larkoffice.com/sml/2.0" id="pMP">',
                  '<slide xmlns="https://www.larkoffice.com/sml/2.0">')
    note = ('<note><content textType="body"><p>本次述职共五个部分：一是年度指标达成情况，二是重点履职工作推进，'
            '三是创新突破成果展示，四是团队梯队建设管理，五是复盘反思与次年规划。</p></content></note>')
    s = s.replace('</slide>', note + '</slide>')
    return s


def chapter(s, page):
    # widen the title block so the longer subtitle stays on one line, and keep the big number inside the canvas
    s = s.replace('width="525.4214173228346" height="94.4"', 'width="760" height="150"')
    s = re.sub(r'height="248\.\d+"', 'height="228"', s)
    # replace subtitle line while keeping main title span
    m = re.search(r'</span><br/><span[^>]*>([^<]*)</span></p>', s)
    assert m, 'subtitle pattern'
    sub = CHAPTER_SUB[page]
    s = s[:m.start(1)] + sub + s[m.end(1):]
    # remove root id
    s = re.sub(r'<slide xmlns="https://www.larkoffice.com/sml/2.0" id="[^"]*">',
               '<slide xmlns="https://www.larkoffice.com/sml/2.0">', s, count=1)
    notes = {
        3: '第一部分，年度指标达成情况。我先汇报岗位年度指标的完成情况，再看核算主体的经营结果。',
        5: '第二部分，重点履职工作推进。围绕全盘核算、审计合规、账套体系三条主线展开。',
        7: '第三部分，创新突破成果展示。重点是用数字化账套和准则衔接设计，把基础工作做扎实。',
        9: '第四部分，团队梯队建设管理。我目前是单岗独立核算，这一部分汇报岗位协同和知识沉淀。',
        11: '第五部分，复盘反思与次年规划。重点说清楚差距在哪、2027年怎么补。',
    }
    note = '<note><content textType="body"><p>%s</p></content></note>' % notes[page]
    s = s.replace('</slide>', note + '</slide>')
    return s


def main():
    page = int(sys.argv[1])
    src = open(os.path.join(SRC, 'slide-%02d.xml' % page), encoding='utf-8').read()
    if page == 1:
        s = cover(src)
    elif page == 2:
        s = toc(src)
    else:
        s = chapter(src, page)
    s = re.sub(r'<group[^>]*>', '', s)
    s = s.replace('</group>', '')
    out = os.path.join(OUT, 'slide-%02d.xml' % page)
    open(out, 'w', encoding='utf-8', newline='\n').write(s)
    print('written', out, len(s))


if __name__ == '__main__':
    main()
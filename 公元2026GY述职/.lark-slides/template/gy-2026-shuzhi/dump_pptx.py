# -*- coding: utf-8 -*-
import sys, io
from pptx import Presentation
from pptx.util import Emu

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def dump(path, maxlen=2000):
    prs = Presentation(path)
    print("=" * 30)
    print("FILE:", path)
    print("slides:", len(prs.slides), "size:", prs.slide_width, prs.slide_height)
    for i, s in enumerate(prs.slides, 1):
        print("\n" + "-" * 20, "SLIDE", i, "layout:", s.slide_layout.name, "-" * 20)
        for sh in s.shapes:
            t = sh.shape_type
            name = sh.name
            txt = ""
            if sh.has_text_frame:
                txt = " | ".join(p.text for p in sh.text_frame.paragraphs if p.text.strip())
            print(f"  [{name}] type={t} pos=({Emu(sh.left).cm:.1f},{Emu(sh.top).cm:.1f}) size=({Emu(sh.width).cm:.1f}x{Emu(sh.height).cm:.1f}) txt={txt[:maxlen]}")
            if sh.has_table:
                tbl = sh.table
                print("    TABLE rows=%d cols=%d" % (len(tbl.rows), len(tbl.columns)))
                for r in tbl.rows:
                    print("     | " + " | ".join(c.text.replace("\n", " ") for c in r.cells))
        if s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip():
            print("  NOTES:", s.notes_slide.notes_text_frame.text.strip()[:1500])

for p in sys.argv[1:]:
    dump(p)
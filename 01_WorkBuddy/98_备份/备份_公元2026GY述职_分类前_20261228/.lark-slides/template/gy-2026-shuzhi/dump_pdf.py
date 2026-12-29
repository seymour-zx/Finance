# -*- coding: utf-8 -*-
import sys, io, fitz
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
path = sys.argv[1]
doc = fitz.open(path)
print("pages:", len(doc))
for i, page in enumerate(doc):
    print("\n===== PAGE", i + 1, "=====")
    print(page.get_text())
    tabs = page.find_tables()
    for t in tabs:
        print("--TABLE--")
        for row in t.extract():
            print(" | ".join((c or "").replace("\n", " ") for c in row))
    print("images:", len(page.get_images(full=True)))
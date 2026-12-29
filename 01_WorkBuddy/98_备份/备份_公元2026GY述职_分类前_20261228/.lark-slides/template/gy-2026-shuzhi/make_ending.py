import re, io
src = io.open('source-slides/slide-15.xml', encoding='utf-8').read()
s = re.sub(r'\s+id="[^"]*"', '', src)
s = re.sub(r'<group[^>]*>\s*', '', s)
s = s.replace('</group>', '')
io.open('authoring/slide-16.xml', 'w', encoding='utf-8').write(s)
print(len(s))
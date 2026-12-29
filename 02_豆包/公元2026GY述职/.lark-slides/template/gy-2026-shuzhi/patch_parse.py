# -*- coding: utf-8 -*-
src = r"C:\Users\seymo\AppData\Roaming\LarkShell\aha\users\7db3d93c28eebeb61c174c571c9839bd\doubao\.doubao\agent_mode\workspace\.skills\ppt\scripts\parse_template.py"
s = open(src, encoding="utf-8").read()
old = 'if name.startswith("ppt/media/"):'
new = 'if name.startswith("ppt/media/") and not name.endswith("/"):'
assert old in s
s = s.replace(old, new)
open("parse_template_local.py", "w", encoding="utf-8").write(s)
print("patched")
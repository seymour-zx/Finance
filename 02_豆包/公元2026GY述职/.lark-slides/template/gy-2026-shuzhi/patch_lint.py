# -*- coding: utf-8 -*-
src = r"C:\Users\seymo\AppData\Roaming\LarkShell\aha\users\7db3d93c28eebeb61c174c571c9839bd\doubao\.doubao\agent_mode\workspace\.skills\ppt\scripts\template_lint_all.py"
s = open(src, encoding="utf-8").read()
old = 'cmd = ["python3", str(script_path)] + args'
new = 'cmd = [sys.executable, str(script_path)] + args'
assert old in s
s = s.replace(old, new)
# make sibling imports resolve to skill scripts
if 'sys.path' in s and 'skill_root' in s:
    pass
open("template_lint_local.py", "w", encoding="utf-8").write(s)
print("ok")
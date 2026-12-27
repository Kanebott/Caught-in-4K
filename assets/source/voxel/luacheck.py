"""Rough syntax check of the Luau files I write: types stripped, then parsed by Lua 5.4."""
import re, sys
from lupa.lua54 import LuaRuntime
L = LuaRuntime(); bad = 0
for f in sys.argv[1:]:
    s = open(f, encoding='utf8').read(); s = re.sub(r'(\w+)\s*\+=', r'\1 = \1 +', s); s = re.sub(r'\bcontinue\b', 'goto cont', s); s = re.sub(r'= if (.+?) then', r'= F(\1) and', s)
    s = re.sub(r'(?<=[\w)\]])\s*:\s*(?:\{[^}=]*\}|[A-Z]\w+\??|number\??|string\??|boolean\??|any)(?=[\s,)=])', '', s)
    try: L.compile(s)
    except Exception as e: bad += 1; print(f, str(e)[:300])
print('checked', len(sys.argv) - 1, 'bad', bad)

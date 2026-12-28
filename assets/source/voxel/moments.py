"""Reads the moment configs of the code thread (Luau) with a small Lua runtime: every actor's path, phase times and spot."""
import os, re
from lupa.lua54 import LuaRuntime
CFG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'src', 'shared', 'Config')


def lua(name):
    s = open(os.path.join(CFG, name + '.luau'), encoding='utf8').read()
    s = re.sub(r'\(if ([^()]+?) then ([^()]+?) else ([^()]+?)\)', r'(\1 and \2 or \3)', s)
    s = re.sub(r'(\w+): (?:number|string|any)\??(?=[,)])', r'\1', s); s = re.sub(r'\)\s*:\s*number\n', ')\n', s)
    s = re.sub(r'for ([\w, ]+) in ((?:\{[^{}]*\})|\w+) do', r'for \1 in pairs(\2) do', s)
    s = re.sub(r'= if (.+?) then (.+?) else (.+)', r'= (\1) and (\2) or (\3)', s); s = re.sub(r'\+= ', '+= ', s)
    s = re.sub(r' in ([\w.]+ or \{\}) do', r' in pairs(\1) do', s)
    return s
def plain(t):
    if hasattr(t, 'items'):
        d = {k: plain(v) for k, v in t.items()}
        return [d[i] for i in range(1, len(d) + 1)] if d and set(d) == set(range(1, len(d) + 1)) else d
    return t
def load():
    L = LuaRuntime(unpack_returned_tuples=True)
    L.execute('math.atan2 = math.atan'); kit = L.execute(lua('MomentKit')); L.globals().Kit_ = kit; out = {}
    for f in ('MoreMoments', 'ExtraMoments', 'WildMoments'): out.update(plain(L.execute(re.sub(r'require\(script\.Parent\.MomentKit\)', 'Kit_', lua(f)))))
    import insane_plan; insane_plan.lua(); out.update(plain(L.execute(open(insane_plan.OUT, encoding='utf8').read())))
    m = lua('Moments'); out.update(plain(L.execute(m[:m.index('for _, source')] + '\nreturn Moments'))); return out


if __name__ == '__main__':
    M = load(); print(len(M), sum(len(m['actors']) for m in M.values())); print(M['LotteryWin']['actors']['Winner'][:6]); print(sorted({a for m in M.values() for a in m['actors']}))

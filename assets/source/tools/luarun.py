"""Runs a Luau module against a small fake Roblox (Lua 5.4 through lupa) to catch mistakes without Studio: python luarun.py show"""
import re, sys, os
from lupa.lua54 import LuaRuntime
TOK = re.compile(r'\s+|--\[\[.*?\]\]|--[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|\d[\w.]*|\w+|\.\.\.|\.\.=|\.\.|[-+*/%^]=|//|[=~<>]=|->|::|.', re.S)
def convert(s):
    s = re.sub(r'^--!\w+', '', s); t = [x for x in TOK.findall(s)]
    sp = lambda x: x.isspace() or x.startswith('--')
    out = []; n = len(t)
    def nxt(i):
        while i < n and sp(t[i]): i += 1
        return i
    def typ(i):                                                 # skip a type, return index after it
        i = nxt(i)
        while True:
            if t[i] in '({':
                d = 0
                while True:
                    d += t[i] in '({'; d -= t[i] in ')}'; i += 1
                    if d == 0: break
            else: i += 1
            while t[i] in ('.', '<'):
                if t[i] == '.': i += 2
                else:
                    while t[i] != '>': i += 1
                    i += 1
            if t[i] == '?': i += 1
            j = nxt(i)
            if t[j] in ('->', '|') : i = nxt(j + 1); continue
            return i
    OP = {'=', '(', ',', '{', '[', 'return', '..', '+', '-', '*', '/', 'and', 'or', 'not', '<', '>', '==', '~=', '<=', '>=', '//', '%', '^', '+=', '-=', '*='}
    def expr(i, stop):                                              # copy tokens until an unnested stop word
        o = []; d = 0; prev = '='
        while i < n:
            x = t[i]
            if sp(x):
                if d == 0 and 'NL' in stop and '\n' in x and prev not in OP and t[nxt(i)] not in OP - {'(', '{', 'return'}: return o, i
                o.append(x); i += 1; continue
            if d == 0 and (x in stop or x in ')}],;' and 'NL' in stop): return o, i
            if x == 'if' and prev in OP:
                q, i = iff(i); o += q; prev = ')'; continue
            if x in '({[': d += 1
            if x in ')}]': d -= 1
            o.append(x); prev = x; i += 1
        return o, i
    def iff(i):
        c, i = expr(i + 1, {'then'}); a, i = expr(i + 1, {'else', 'elseif'})
        if t[i] == 'elseif': b, i = iff(i)
        else: b, i = expr(i + 1, {'NL', 'then', 'else', 'elseif', 'do'})
        return ['(function() if ', *c, ' then return ', *a, ' else return ', *b, ' end end)()'], i
    i = 0; prev = ''; par = []; lhs = 0
    while i < n:
        x = t[i]
        if sp(x):
            out.append(x)
            if '\n' in x and not par: lhs = len(out)
            i += 1; continue
        if x == 'if' and prev in OP: q, i = iff(i); out += [convert(''.join(q)) if False else y for y in q]; prev = ')'; continue
        if x == '::': i = typ(i + 1); continue
        if x == ':' and (t[i + 1].isspace()):                         # annotation
            i = typ(i + 1); continue
        if x in ('+=', '-=', '*='):
            k = len(out)
            while k and '\n' not in out[k - 1]: k -= 1
            L = ''.join(out[k:]).strip(); out += ['= ', L, ' ', x[0], ' (']; q, i = expr(i + 1, {'NL', 'end'}); out += q + [')']; prev = ')'; continue
        if x == 'continue': x = 'goto cont'
        if x in '({[': par.append(x)
        if x in ')}]': par.pop()
        out.append(x); prev = x; i += 1
    s = ''.join(out)
    return re.sub(r'\bin ((?!pairs|ipairs|string|next)[^\n]+?) do\b', r'in iter(\1) do', s)
FAKE = r'''
clock = 0; os.clock = function() return clock end
function iter(x, ...) if type(x) == "function" then return x, ... end; return pairs(x) end
table.clone = function(t) local o = {} for k, v in pairs(t) do o[k] = v end return o end
table.find = function(t, x) for i, v in ipairs(t) do if v == x then return i end end end
math.clamp = function(x, a, b) assert(a <= b); return math.max(a, math.min(b, x)) end
math.noise = function(a, b) return math.sin((a or 0) * 1.7 + (b or 0)) * .6 end
local function num(...) for i = 1, select("#", ...) do local v = select(i, ...); assert(type(v) == "number" and v == v, "not a number: " .. tostring(v)) end end
local V = {}; V.__index = function(v, k) if k == "Magnitude" then return math.sqrt(v.X^2 + v.Y^2 + v.Z^2) end return V[k] end
Vector3 = { new = function(x, y, z) x, y, z = x or 0, y or 0, z or 0; num(x, y, z); return setmetatable({ X = x, Y = y, Z = z }, V) end }
V.__add = function(a, b) return Vector3.new(a.X + b.X, a.Y + b.Y, a.Z + b.Z) end; V.__sub = function(a, b) return Vector3.new(a.X - b.X, a.Y - b.Y, a.Z - b.Z) end
V.__mul = function(a, b) if type(a) == "number" then a, b = b, a end if type(b) == "number" then return Vector3.new(a.X * b, a.Y * b, a.Z * b) end return Vector3.new(a.X * b.X, a.Y * b.Y, a.Z * b.Z) end
V.__div = function(a, b) return Vector3.new(a.X / b, a.Y / b, a.Z / b) end; Vector3.zero = Vector3.new(); Vector3.one = Vector3.new(1, 1, 1)
Vector2 = { new = function(x, y) num(x, y); return { X = x, Y = y } end }
local C = {}; C.__index = function(c, k) if k == "Position" then return Vector3.new(c.p.X, c.p.Y, c.p.Z) elseif k == "Rotation" then return CFrame.new() elseif k == "X" or k == "Y" or k == "Z" then return c.p[k] end return C[k] end   -- rotation is ignored
CFrame = { new = function(x, y, z) if type(x) == "table" then assert(x.X, "CFrame.new wants a Vector3"); return setmetatable({ p = x }, C) end return setmetatable({ p = Vector3.new(x, y, z) }, C) end, Angles = function(x, y, z) num(x, y, z); return CFrame.new() end, lookAt = function(a, b) assert(a.X and b.X); return CFrame.new(a) end }
CFrame.identity = CFrame.new(); C.__mul = function(a, b) if getmetatable(b) == V then return a.p + b end return CFrame.new(a.p + b.p) end; C.__add = function(a, b) return CFrame.new(a.p + b) end
function C:ToObjectSpace(o) return CFrame.new(o.p - self.p) end; function C:Inverse() return CFrame.new(self.p * -1) end
local K = {}; K.__index = K; Color3 = { new = function(r, g, b) num(r or 0, g or 0, b or 0); return setmetatable({ R = r or 0, G = g or 0, B = b or 0 }, K) end }; Color3.fromRGB = function(r, g, b) return Color3.new(r / 255, g / 255, b / 255) end; Color3.fromHSV = function(h, s, v) num(h, s, v); assert(h >= 0 and h <= 1); return Color3.new(h, s, v) end
function K:Lerp(o, a) num(a); assert(getmetatable(o) == K); return Color3.new(self.R + (o.R - self.R) * a, self.G + (o.G - self.G) * a, self.B + (o.B - self.B) * a) end
ColorSequenceKeypoint = { new = function(t, c) num(t); assert(getmetatable(c) == K); return { t = t, c = c } end }; ColorSequence = { new = function(a, b) assert(a); if a[1] then assert(a[1].t == 0 and a[#a].t == 1, "bad ColorSequence") end return { a, b } end }
UDim = { new = function(a, b) num(a, b); return {} end }; UDim2 = { new = function(a, b, c, d) num(a, b, c, d); return {} end, fromScale = function(a, b) num(a, b); return {} end, fromOffset = function(a, b) num(a, b); return {} end }
TweenInfo = { new = function(t) num(t); return { t = t } end }; NumberRange = { new = function() return {} end }
Enum = setmetatable({}, { __index = function(e, k) local t = setmetatable({}, { __index = function(s, n) local v = setmetatable({}, { __tostring = function() return k .. "." .. n end }); rawset(s, n, v); return v end }); rawset(e, k, t); return t end })
Random = { new = function() return { NextNumber = function(_, a, b) return (a or 0) + ((b or 1) - (a or 0)) * .4 end, NextInteger = function(_, a, b) return a end } end }
-- threads on a made up clock
local queue = {}
local function spawnAt(t, co, ...) table.insert(queue, { t, co, table.pack(...) }) end
local function resume(co, ...) local ok, e = coroutine.resume(co, ...); if not ok then error(debug.traceback(co, tostring(e)), 0) end end
task = { wait = function(t) spawnAt(clock + math.max(t or 0, 1 / 60), (coroutine.running())); return coroutine.yield() end, spawn = function(f, ...) local co = coroutine.create(f); resume(co, ...); return co end, delay = function(t, f, ...) num(t); spawnAt(clock + t, coroutine.create(f), ...) end }
local function signal() local s = { list = {}, waiting = {} }; function s:Connect(f) local c = { Connected = true }; s.list[c] = f; function c:Disconnect() s.list[c] = nil end; return c end; function s:Wait() table.insert(s.waiting, (coroutine.running())); return coroutine.yield() end
  function s:Fire(...) local a = {}; for c, f in pairs(s.list) do a[#a + 1] = f end; for _, f in ipairs(a) do resume(coroutine.create(f), ...) end; local w = s.waiting; s.waiting = {}; for _, co in ipairs(w) do resume(co, ...) end end; return s end
-- instances: any property may be set, unknown ones may not be read
PROPS = { Part = "BasePart", MeshPart = "BasePart" }; local I = {}; alive = 0
local DEF = { Transparency = 0, Shape = "Block", Enabled = true, Rate = 1 }
local GUI = { Frame = 1, TextLabel = 1, ImageLabel = 1 }
Instance = { new = function(class) local d = { ClassName = class, kids = {}, attr = {}, Name = class, Size = Vector3.one, CFrame = CFrame.new(), Color = Color3.new(1, 1, 1), WorldPivot = CFrame.new() }; return setmetatable({ d = d }, I) end }
function I:__index(k) local d = rawget(self, "d"); if I[k] then return I[k] end if d[k] ~= nil then return d[k] end if k == "Parent" or k == "PrimaryPart" then return nil end if DEF[k] ~= nil then return DEF[k] end; for c in pairs(d.kids) do if c.d.Name == k then return c end end error(d.ClassName .. " has no " .. k, 2) end
function I:__newindex(k, v) local d = rawget(self, "d"); assert(v ~= nil or k == "Parent", "nil for " .. k); if k == "Parent" then if d.dead and v then error("parent of a destroyed " .. d.ClassName, 2) end if d.Parent then d.Parent.d.kids[self] = nil end; d.Parent = v; if v then v.d.kids[self] = true end; return end
  if k == "Size" and PROPS[d.ClassName] then assert(getmetatable(v) == V and v.X > 0 and v.Y > 0 and v.Z > 0, "bad Size") end; if k == "CFrame" then assert(getmetatable(v) == C, "bad CFrame") end; if k == "Color" and PROPS[d.ClassName] then assert(getmetatable(v) == K, "bad Color") end; if k:find("Transparency$") then num(v) end; d[k] = v end
function I:GetChildren() local o = {} for c in pairs(self.d.kids) do o[#o + 1] = c end return o end
function I:GetDescendants() local o = {}; local function go(x) for c in pairs(x.d.kids) do o[#o + 1] = c; go(c) end end; go(self); return o end
function I:IsA(c) return self.d.ClassName == c or PROPS[self.d.ClassName] == c end; function I:FindFirstChild(n, deep) for _, c in ipairs(deep and self:GetDescendants() or self:GetChildren()) do if c.d.Name == n then return c end end end
function I:FindFirstChildOfClass(n) for c in pairs(self.d.kids) do if c.d.ClassName == n then return c end end end; function I:WaitForChild(n) return assert(self:FindFirstChild(n), "no child " .. n) end
function I:Destroy() for _, c in ipairs(self:GetChildren()) do c:Destroy() end self.Parent = nil; self.d.dead = true end; function I:GetPivot() return self.d.WorldPivot end; function I:PivotTo(c) assert(getmetatable(c) == C); self.d.WorldPivot = c end; function I:ScaleTo(s) num(s); assert(s > 0) end
function I:Clone() local o = Instance.new(self.d.ClassName); for k, v in pairs(self.d) do if k ~= "kids" and k ~= "Parent" and k ~= "attr" then o.d[k] = v end end; for k, v in pairs(self.d.attr) do o.d.attr[k] = v end; for c in pairs(self.d.kids) do c:Clone().Parent = o end; return o end
function I:GetAttribute(k) return self.d.attr[k] end; function I:SetAttribute(k, v) self.d.attr[k] = v end; EMITTED = 0; function I:Emit(n) assert(self.d.ClassName == "ParticleEmitter"); num(n); EMITTED = EMITTED + n end; PLAYED = {}; function I:Play() assert(self.d.ClassName == "Sound"); PLAYED[#PLAYED + 1] = self.d.SoundId end
typeof = function(x) return getmetatable(x) == I and "Instance" or type(x) end
function mk(class, name, parent, props) local x = Instance.new(class); x.Name = name; for k, v in pairs(props or {}) do x[k] = v end; x.Parent = parent; return x end
workspace = mk("Workspace", "Workspace"); local cam = mk("Camera", "Camera", workspace, { CameraType = Enum.CameraType.Custom, FieldOfView = 70, CameraSubject = 1, ViewportSize = Vector2.new(390, 844) }); workspace.d.CurrentCamera = cam
RS = signal(); Input = signal(); local rep = mk("Folder", "ReplicatedStorage"); ASSETS = mk("Folder", "Assets", rep); for _, n in ipairs({ "Models", "VFX" }) do mk("Folder", n, ASSETS) end
local plr = mk("Player", "Kane"); GUIS = mk("PlayerGui", "PlayerGui", plr); mk("ScreenGui", "Hud", GUIS); mk("ScreenGui", "Closed", GUIS, { Enabled = false })
local DEB = {}; local SV = { RunService = { RenderStepped = RS }, UserInputService = { InputBegan = Input }, ReplicatedStorage = rep, Players = { LocalPlayer = plr }, SoundService = mk("SoundService", "SoundService"), Debris = { AddItem = function(_, x, t) task.delay(t, function() if not x.d.dead then x:Destroy() end end) end },
  TweenService = { Create = function(_, o, info, goal) assert(getmetatable(o) == I); local done = signal(); return { Completed = done, Play = function() for k in pairs(goal) do assert(o.d[k] ~= nil or DEF[k] ~= nil or k == "Position", "tween of unset " .. k) end; task.delay(info.t, function() for k, v in pairs(goal) do if not o.d.dead then o[k] = v end end; done:Fire() end) end } end } }
game = { GetService = function(_, n) return assert(SV[n], n) end }; MODS = {}; function require(x) return MODS[x.d.Name] end; warn = print
function run(limit) local stop = clock + limit; while clock < stop do clock = clock + 1 / 60; local due = {}; for i = #queue, 1, -1 do if queue[i][1] <= clock then table.insert(due, 1, table.remove(queue, i)) end end; for _, q in ipairs(due) do resume(q[2], table.unpack(q[3], 1, q[3].n)) end; RS:Fire(1 / 60) end end
'''
def show():
    A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); src = convert(open(os.path.join(A, 'HatchShow.luau'), encoding='utf8').read())
    L = LuaRuntime(); L.execute(FAKE); L.globals().SRC = src
    vfx = [f[:-6] for f in os.listdir(os.path.join(A, 'vfx')) if f.endswith('.rbxmx')]; L.globals().NAMES = L.table_from(vfx)
    print(L.execute(r'''
      local H = assert(load(SRC, "HatchShow"))(); local out = {}
      local function pets(...) local o = {} for i, r in ipairs({ ... }) do o[i] = { id = "Corgi", name = "Corgi", rarity = r, variant = ({ "Normal", "Golden", "Rainbow", "Shiny" })[i % 4 + 1], new = i % 2 == 1 } end return o end
      local function try(name, f, tap)
        local start, fin = clock, nil; task.spawn(function() f(); fin = clock end)
        if tap then run(tap); Input:Fire({ UserInputType = Enum.UserInputType.Touch, KeyCode = 0 }) end
        for i = 1, 400 do if fin then break end run(.1) end; assert(fin, name .. " never ended"); run(8)
        assert(workspace.CurrentCamera.CameraType == Enum.CameraType.Custom and workspace.CurrentCamera.FieldOfView == 70, "camera"); assert(GUIS:FindFirstChild("Hud").Enabled and not GUIS:FindFirstChild("Closed").Enabled, "guis"); assert(not workspace:FindFirstChild("HatchShow"), "left over")
        out[#out + 1] = string.format("%-34s %.1f s", name, fin - start) end
      for pass = 1, 2 do
        if pass == 2 then
          MODS.SoundIds = setmetatable({}, { __index = function() return 5 end }); MODS.PetSkins = { Golden = 1, Rainbow = "rbxassetid://2", Shiny = 0 }; MODS.UiIcons = { Pet_Corgi = 7 }
          for n in pairs(MODS) do mk("ModuleScript", n, ASSETS) end
          for _, n in ipairs({ "EggTop_Street", "EggBottom_Street", "Pet_Corgi" }) do local m = mk("Model", n, ASSETS.Models); mk("MeshPart", "Body", m, { Size = Vector3.new(2, 3, 2), CFrame = CFrame.new(0, 1.5, 0), TextureID = "" }) end
          for i = 1, #NAMES do local m = mk("Model", NAMES[i], ASSETS.VFX); local p = mk("Part", "Root", m); local e = mk("ParticleEmitter", "E", p); e:SetAttribute("EmitCount", 3); e:SetAttribute("EmitDelay", i % 2 * .2) end end
        local w = pass == 1 and "stand-ins " or "models "
        for _, r in ipairs({ "Common", "Rare", "Epic", "Legendary", "Secret" }) do try(w .. r, function() H.play({ egg = "Street", pets = pets(r) }) end) end
        try(w .. "3 pets", function() H.play({ egg = "Neon", pets = pets("Rare", "Legendary", "Common") }) end); try(w .. "8 pets", function() H.play({ egg = "Street", pets = pets("Rare", "Legendary", "Common", "Secret", "Epic", "Common", "Common", "Rare") }) end)
        try(w .. "tap early", function() H.play({ egg = "Street", pets = pets("Secret") }) end, .3); try(w .. "tap at the end", function() H.play({ egg = "Street", pets = pets("Common") }) end, 3.2)
        try(w .. "fuse", function() H.fuse({ from = pets("Epic", "Epic", "Epic"), to = pets("Epic", "Epic")[2] }) end); try(w .. "cards", function() H.play({ egg = "Street", pets = pets("Common", "Secret", "Epic"), fast = true }) end)
        try(w .. "two at once", function() local n = 0; for i = 1, 2 do task.spawn(function() H.play({ egg = "Street", pets = pets("Common") }); n = n + 1 end) end; while n < 2 do task.wait(.1) end end)
      end
      local p = {}; for _, id in ipairs(PLAYED) do p[id] = true end; out[#out + 1] = #PLAYED .. " sounds, " .. EMITTED .. " particles"; return table.concat(out, "\n")'''))
if __name__ == '__main__': show()

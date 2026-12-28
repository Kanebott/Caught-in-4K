--!nocheck
--[[
The egg hatching and pet fusion show. Client only.

	HatchShow.play({ egg = "Street", pets = { { id = "Corgi", name = "Corgi", rarity = "Epic", variant = "Normal", new = true } }, fast = false })
	HatchShow.fuse({ from = { pet, pet, pet }, to = pet })

Both yield until they are over. The show has its own little stage high above the city, so the light and the
background can climb from grey to the colour of the rarity while the egg shakes. A tap jumps ahead.
`fast` (auto hatch) leaves the camera alone and slides a card in at the side.
Works without uploads too: missing models, pictures and sounds have stand-ins.
]]
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local HatchShow = {}

local ORIGIN = Vector3.new(0, 6000, 0)
local FOV = 50
local RAYS = "rbxassetid://101267161684975"
local WHITE, BLACK = Color3.new(1, 1, 1), Color3.new(0, 0, 0)

local RANK = { Common = 1, Rare = 2, Epic = 3, Legendary = 4, Secret = 5 }
-- top and bottom of the background, and the colour of the light and the letters
local LOOK = {
	{ Color3.fromRGB(150, 226, 255), Color3.fromRGB(58, 120, 214), Color3.fromRGB(214, 255, 196) },
	{ Color3.fromRGB(96, 208, 255), Color3.fromRGB(16, 62, 206), Color3.fromRGB(96, 214, 255) },
	{ Color3.fromRGB(222, 130, 255), Color3.fromRGB(82, 20, 178), Color3.fromRGB(224, 140, 255) },
	{ Color3.fromRGB(255, 226, 92), Color3.fromRGB(236, 98, 10), Color3.fromRGB(255, 222, 70) },
	{ Color3.fromRGB(52, 14, 66), Color3.fromRGB(6, 2, 14), Color3.fromRGB(255, 70, 110) },
}
local EGG = {
	Street = Color3.fromRGB(255, 214, 120), Neon = Color3.fromRGB(70, 236, 255), Monster = Color3.fromRGB(150, 230, 90),
	Desert = Color3.fromRGB(255, 180, 90), Snow = Color3.fromRGB(205, 240, 255), Weekend = Color3.fromRGB(255, 110, 190),
}
local TINT = { Golden = Color3.fromRGB(255, 200, 30), Rainbow = Color3.fromRGB(255, 90, 200), Shiny = Color3.fromRGB(170, 255, 250) }
local STAND_IN_SOUND = {
	EggDrop = "Step", EggShake = "Step", EggCrack = "BrickBurst", EggHatch = "Confetti", RevealRare = "Sparkle", RevealEpic = "Sparkle",
	RevealLegendary = "Firework", RevealSecret = "Firework", Fuse = "Electric", PetPop = "Whoosh",
}

local random = Random.new()
local busy = false

------------------------------------------------------------------ assets

local function asset(folder: string, name: string): Instance?
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local place = assets and assets:FindFirstChild(folder)
	return place and place:FindFirstChild(name)
end

local function module(name: string): any
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local found = assets and assets:FindFirstChild(name)
	if found and found:IsA("ModuleScript") then
		local ok, result = pcall(require, found)
		return if ok then result else nil
	end
	return nil
end

local function picture(value: any): string?
	if type(value) == "number" and value ~= 0 then
		return "rbxassetid://" .. value
	elseif type(value) == "string" and value ~= "" then
		return value
	end
	return nil
end

local function sound(name: string, speed: number?, volume: number?)
	local ids = module("SoundIds") or {}
	local id = ids[name]
	if not id or id == 0 then
		id = ids[STAND_IN_SOUND[name] or ""]
	end
	if not id or id == 0 then
		return
	end
	local item = Instance.new("Sound")
	item.SoundId = "rbxassetid://" .. id
	item.PlaybackSpeed = speed or 1
	item.Volume = volume or 0.7
	item.Parent = SoundService
	item:Play()
	Debris:AddItem(item, 10)
end

local function new(class: string, props: { [string]: any }, parent: Instance?): any
	local item = Instance.new(class)
	for key, value in props do
		item[key] = value
	end
	item.Parent = parent
	return item
end

------------------------------------------------------------------ things that squash and stretch

local Puppet = {}
Puppet.__index = Puppet

-- parts are { part, offset } around a pivot at the bottom middle
local function puppet(model: Model)
	local pivot = model:GetPivot()
	local self = setmetatable({ model = model, parts = {}, height = 1, width = 1 }, Puppet)
	local top, side = 0.1, 0.1
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") then
			item.Anchored, item.CanCollide, item.CanQuery, item.CanTouch, item.CastShadow = true, false, false, false, false
			local offset = pivot:ToObjectSpace(item.CFrame)
			table.insert(self.parts, { part = item, offset = offset, size = item.Size, round = item:IsA("Part") and item.Shape == Enum.PartType.Ball })
			if item.Transparency < 1 then
				top = math.max(top, offset.Y + item.Size.Y / 2)
				side = math.max(side, math.abs(offset.X) + item.Size.X / 2)
			end
		end
	end
	self.height, self.width = top, side * 2
	return self
end

function Puppet:set(place: CFrame, wide: number, tall: number)
	for _, item in self.parts do
		local p = item.offset.Position
		local middle = (wide + tall) / 2
		item.part.Size = if item.round then item.size * math.max(middle, 0.02) else item.size * Vector3.new(math.max(wide, 0.02), math.max(tall, 0.02), math.max(wide, 0.02))
		item.part.CFrame = place * CFrame.new(p.X * wide, p.Y * tall, p.Z * wide) * item.offset.Rotation
	end
end

function Puppet:destroy()
	self.model:Destroy()
end

local function ball(model: Model, size: Vector3, color: Color3, at: Vector3, stretched: boolean?)
	local part = new("Part", { Size = size, Color = color, Material = Enum.Material.SmoothPlastic, CFrame = CFrame.new(at), TopSurface = Enum.SurfaceType.Smooth, BottomSurface = Enum.SurfaceType.Smooth }, model)
	if stretched then
		new("SpecialMesh", { MeshType = Enum.MeshType.Sphere }, part)
	else
		part.Shape = Enum.PartType.Ball
	end
	return part
end

local function eggHalves(id: string, parent: Instance)
	local top, bottom = asset("Models", "EggTop_" .. id), asset("Models", "EggBottom_" .. id)
	if top and bottom and top:IsA("Model") and bottom:IsA("Model") then
		local a, b = top:Clone(), bottom:Clone()
		a.Parent, b.Parent = parent, parent
		return puppet(a), puppet(b)
	end
	local color = EGG[id] or EGG.Street
	local model = Instance.new("Model")
	ball(model, Vector3.new(4.5, 6, 4.5), color, Vector3.new(0, 3, 0), true)
	for _, dot in { { 1.2, 4.2, -1.2, 1.1 }, { -1.3, 2.6, -1.35, 1.4 }, { 0.6, 1.5, -1.45, 0.9 }, { -0.8, 4.7, -1.05, 0.8 } } do
		ball(model, Vector3.one * dot[4], color:Lerp(WHITE, 0.65), Vector3.new(dot[1], dot[2], dot[3]))
	end
	model.WorldPivot = CFrame.identity
	model.Parent = parent
	return puppet(model), nil
end

local function moveEmitters(name: string, body: BasePart)
	local template = asset("VFX", name)
	if not template then
		return
	end
	for _, item in template:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item:Clone().Parent = body
		end
	end
end

local function petPuppet(pet: any, parent: Instance)
	local template = asset("Models", "Pet_" .. pet.id)
	local model
	if template and template:IsA("Model") then
		model = template:Clone()
	else
		local color = TINT[pet.variant] or LOOK[RANK[pet.rarity] or 1][3]
		model = Instance.new("Model")
		ball(model, Vector3.one * 2.2, color, Vector3.new(0, 1.1, 0)).Name = "Body"
		for _, side in { -1, 1 } do
			ball(model, Vector3.one * 0.55, WHITE, Vector3.new(side * 0.45, 1.45, -0.92))
			ball(model, Vector3.one * 0.3, BLACK, Vector3.new(side * 0.45, 1.45, -1.14))
			ball(model, Vector3.one * 0.75, color:Lerp(BLACK, 0.25), Vector3.new(side * 0.75, 2.05, 0))
		end
		model.WorldPivot = CFrame.identity
	end
	local body = model:FindFirstChild("Body", true)
	if body and body:IsA("BasePart") and pet.variant ~= "Normal" then
		local skins = module("PetSkins")
		local skin = skins and picture(skins[pet.variant])
		if body:IsA("MeshPart") and skin then
			body.TextureID = skin
		elseif TINT[pet.variant] then
			body.Color = TINT[pet.variant]
		end
		moveEmitters("Pet" .. pet.variant, body)
	end
	model.Parent = parent
	return puppet(model)
end

------------------------------------------------------------------ the stage

local Stage = {}
Stage.__index = Stage

local function openStage()
	local camera = workspace.CurrentCamera
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	local self = setmetatable({
		camera = camera, before = { camera.CameraType, camera.FieldOfView, camera.CFrame, camera.CameraSubject }, hidden = {}, connections = {},
		skip = false, taps = 0, trauma = 0, punch = 0, distance = 17, height = 3.1, glide = 0, color = LOOK[1], from = LOOK[1], blend = 1, rainbow = false, time = 0, spin = 14,
	}, Stage)

	local folder = new("Folder", { Name = "HatchShow" }, workspace)
	self.folder = folder
	local wall = new("Part", { Name = "Backdrop", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Size = Vector3.new(180, 90, 1), CFrame = CFrame.new(ORIGIN + Vector3.new(0, 3, 32)), Color = BLACK }, folder)
	local paper = new("SurfaceGui", { Face = Enum.NormalId.Front, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = 10, LightInfluence = 0, Adornee = wall }, wall)
	local back = new("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = WHITE, BorderSizePixel = 0 }, paper)
	self.gradient = new("UIGradient", { Rotation = 90, Color = ColorSequence.new(LOOK[1][1], LOOK[1][2]) }, back)
	self.rays = new("ImageLabel", { BackgroundTransparency = 1, Image = RAYS, ImageTransparency = 0.72, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(1500, 1500) }, paper)
	self.rays2 = new("ImageLabel", { BackgroundTransparency = 1, Image = RAYS, ImageTransparency = 0.86, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(1900, 1900) }, paper)
	-- one light from the front, one coloured one from behind
	local front = new("Part", { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = Vector3.one, CFrame = CFrame.new(ORIGIN + Vector3.new(5, 9, -13)) }, folder)
	self.light = new("PointLight", { Range = 46, Brightness = 1.6, Color = Color3.fromRGB(255, 246, 228), Shadows = false }, front)
	local behind = new("Part", { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = Vector3.one, CFrame = CFrame.new(ORIGIN + Vector3.new(0, 7, 9)) }, folder)
	self.rim = new("PointLight", { Range = 30, Brightness = 3, Color = LOOK[1][3], Shadows = false }, behind)

	for _, item in playerGui:GetChildren() do
		if item:IsA("ScreenGui") and item.Enabled then
			item.Enabled = false
			table.insert(self.hidden, item)
		end
	end
	self.gui = new("ScreenGui", { Name = "HatchShowScreen", IgnoreGuiInset = true, ResetOnSpawn = false, DisplayOrder = 90 }, playerGui)
	self.white = new("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = WHITE, BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 20 }, self.gui)
	self.hint = new("TextLabel", {
		BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -26), Size = UDim2.new(0.6, 0, 0, 26), Font = Enum.Font.FredokaOne, TextScaled = true,
		TextColor3 = WHITE, TextTransparency = 0.25, Text = "Tap to skip", ZIndex = 5,
	}, self.gui)
	new("UIStroke", { Thickness = 2.5, Color = BLACK, Transparency = 0.3 }, self.hint)

	table.insert(self.connections, UserInputService.InputBegan:Connect(function(input)
		local kind, key = input.UserInputType, input.KeyCode
		if kind == Enum.UserInputType.MouseButton1 or kind == Enum.UserInputType.Touch or key == Enum.KeyCode.Space or key == Enum.KeyCode.E or key == Enum.KeyCode.ButtonA then
			self.taps += 1
			self.skip = true
		end
	end))
	table.insert(self.connections, RunService.RenderStepped:Connect(function(dt)
		self:frame(dt)
	end))
	camera.CameraType = Enum.CameraType.Scriptable
	self:frame(0)
	return self
end

function Stage:frame(dt: number)
	self.time += dt
	self.trauma = math.max(self.trauma - dt * 1.5, 0)
	self.punch *= math.exp(-dt * 5)
	self.blend = math.min(self.blend + dt * 2.6, 1)
	local top, bottom, light = self.from[1]:Lerp(self.color[1], self.blend), self.from[2]:Lerp(self.color[2], self.blend), self.from[3]:Lerp(self.color[3], self.blend)
	if self.rainbow then
		light = Color3.fromHSV(self.time * 0.35 % 1, 0.7, 1)
	end
	self.now = { top, bottom, light }
	self.gradient.Color = ColorSequence.new(top, bottom)
	self.rays.ImageColor3 = if self.rainbow then light else WHITE
	self.rays2.ImageColor3 = light
	self.rays.Rotation = self.time * self.spin
	self.rays2.Rotation = -self.time * self.spin * 0.6
	self.rim.Color = light
	local camera = workspace.CurrentCamera
	-- narrow phones held upright: step back until everything is in the picture
	local view = camera.ViewportSize
	local aspect = if view.Y > 0 then view.X / view.Y else 1.6
	local away = math.max(self.distance, (self.need or 0) / 2 / (math.tan(math.rad(FOV / 2)) * aspect))
	local shake = self.trauma * self.trauma
	local t = self.time * 28
	local wobble = CFrame.Angles(math.noise(t, 1) * shake * 0.09, math.noise(t, 7) * shake * 0.09, math.noise(t, 13) * shake * 0.12)
	local eye = ORIGIN + Vector3.new(math.sin(self.time * 0.5) * 0.5, self.height + 0.7, -away)
	if camera.CameraType ~= Enum.CameraType.Scriptable then
		camera.CameraType = Enum.CameraType.Scriptable
	end
	camera.FieldOfView = FOV - self.punch
	camera.CFrame = CFrame.lookAt(eye, ORIGIN + Vector3.new(0, self.height, 0)) * wobble
end

function Stage:mood(rank: number)
	self.from, self.color, self.blend = self.now or self.color, LOOK[rank], 0
	self.rainbow = false
end

-- runs fn(0..1) every frame; a tap finishes it at once
function Stage:over(seconds: number, fn: ((number) -> ())?)
	local start = os.clock()
	while not self.skip do
		local alpha = (os.clock() - start) / seconds
		if alpha >= 1 then
			break
		end
		if fn then
			fn(alpha)
		end
		RunService.RenderStepped:Wait()
	end
	if fn then
		fn(1)
	end
end

-- the same, but a tap changes nothing: for the short moments nobody should miss
function Stage:must(seconds: number, fn: ((number) -> ())?)
	local start = os.clock()
	repeat
		local alpha = math.min((os.clock() - start) / seconds, 1)
		if fn then
			fn(alpha)
		end
		RunService.RenderStepped:Wait()
	until alpha >= 1
	if fn then
		fn(1)
	end
end

function Stage:flash(color: Color3, strength: number, seconds: number)
	self.white.BackgroundColor3 = color
	self.white.BackgroundTransparency = 1 - strength
	TweenService:Create(self.white, TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play()
end

function Stage:burst(name: string, at: Vector3, scale: number?)
	local template = asset("VFX", name)
	if not template then
		return
	end
	local effect = template:Clone()
	if effect:IsA("Model") then
		effect:PivotTo(CFrame.new(at))
	elseif effect:IsA("BasePart") then
		effect.CFrame = CFrame.new(at)
	end
	if scale and scale ~= 1 and effect:IsA("Model") then
		effect:ScaleTo(scale) -- emitters scale with their model
	end
	effect.Parent = self.folder
	for _, item in effect:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item.Enabled = false
			local wait, count = item:GetAttribute("EmitDelay") or 0, item:GetAttribute("EmitCount") or 12
			if wait > 0 then
				task.delay(wait, function()
					if item.Parent then
						item:Emit(count)
					end
				end)
			else
				item:Emit(count)
			end
		end
	end
	Debris:AddItem(effect, 6)
end

function Stage:close()
	for _, connection in self.connections do
		connection:Disconnect()
	end
	self.folder:Destroy()
	self.gui:Destroy()
	for _, item in self.hidden do
		if item.Parent then
			item.Enabled = true
		end
	end
	local camera = workspace.CurrentCamera
	camera.CameraType = if self.before[1] == Enum.CameraType.Scriptable then Enum.CameraType.Custom else self.before[1]
	camera.FieldOfView = self.before[2]
	camera.CFrame = self.before[3]
end

local function backOut(a: number): number
	local b = a - 1
	return 1 + 2.7 * b * b * b + 1.7 * b * b
end

------------------------------------------------------------------ name plates

local function letters(parent: Instance, text: string, y: number, h: number, color: Color3, stroke: number): TextLabel
	local label = new("TextLabel", {
		BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, y), Size = UDim2.fromScale(1, h), Font = Enum.Font.FredokaOne, TextScaled = true, TextColor3 = WHITE, Text = text,
	}, parent)
	new("UIStroke", { Thickness = stroke, Color = BLACK, LineJoinMode = Enum.LineJoinMode.Round }, label)
	-- metal: light on top, a dark line across the middle, light again
	new("UIGradient", {
		Rotation = 90,
		Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, WHITE), ColorSequenceKeypoint.new(0.46, color:Lerp(WHITE, 0.35)), ColorSequenceKeypoint.new(0.54, color:Lerp(BLACK, 0.12)), ColorSequenceKeypoint.new(1, color:Lerp(WHITE, 0.55)),
		}),
	}, label)
	return label
end

-- a sign in the world under the pet, so it is right for one pet and for eight
local function plate(stage, pet: any, at: Vector3, small: number)
	local holder = new("Part", { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = Vector3.one, CFrame = CFrame.new(at) }, stage.folder)
	local gui = new("BillboardGui", { Adornee = holder, AlwaysOnTop = true, LightInfluence = 0, Size = UDim2.fromScale(8.4 * small, 3 * small), ClipsDescendants = false }, holder)
	local box = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1) }, gui)
	local scale = new("UIScale", { Scale = 0 }, box)
	local rank = RANK[pet.rarity] or 1
	local color = LOOK[rank][3]
	letters(box, pet.name, 0.27, 0.5, if pet.variant ~= "Normal" and TINT[pet.variant] then TINT[pet.variant] else Color3.fromRGB(196, 214, 255), 3.5)
	local line = letters(box, if pet.variant == "Normal" then pet.rarity else pet.variant .. "  " .. pet.rarity, 0.72, 0.32, color, 3)
	if rank == 5 or pet.variant == "Rainbow" then
		local paint = line:FindFirstChildOfClass("UIGradient")
		paint.Rotation = 0
		task.spawn(function()
			while line.Parent and holder.Parent do
				local keys = {}
				for i = 0, 6 do
					keys[i + 1] = ColorSequenceKeypoint.new(i / 6, Color3.fromHSV((i / 6 + os.clock() * 0.5) % 1, 0.55, 1))
				end
				paint.Color = ColorSequence.new(keys)
				task.wait(0.05)
			end
		end)
	end
	if pet.new then
		local tag = new("TextLabel", {
			BackgroundColor3 = Color3.fromRGB(255, 60, 90), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.93, -0.04), Size = UDim2.fromScale(0.27, 0.3), Rotation = 12, Font = Enum.Font.FredokaOne, TextScaled = true, TextColor3 = WHITE, Text = " NEW! ",
		}, box)
		new("UICorner", { CornerRadius = UDim.new(0.35, 0) }, tag)
		new("UIStroke", { Thickness = 3, Color = BLACK, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, tag)
	end
	TweenService:Create(scale, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

------------------------------------------------------------------ the show

-- where each of n things stands, and how much room the camera needs
local function spots(count: number): ({ Vector3 }, number, number)
	if count == 1 then
		return { Vector3.zero }, 17, 9
	end
	local rows = if count <= 4 then 1 else 2
	local perRow = math.ceil(count / rows)
	local list = {}
	for i = 1, count do
		local row = (i - 1) // perRow
		local inRow = math.min(perRow, count - row * perRow)
		local column = (i - 1) % perRow
		list[i] = Vector3.new(((inRow - 1) / 2 - column) * 6.6, if rows == 2 then 5.2 - row * 9.4 else 0, 0)
	end
	return list, if rows == 2 then 28 else 19, perRow * 6.6 + 2.5
end

-- the pet jumps out of the light, turns round itself and lands
local function present(stage, pet: any, at: Vector3, small: number, live: { any })
	local rank = RANK[pet.rarity] or 1
	local body = petPuppet(pet, stage.folder)
	local fit = 4.7 * small / math.max(body.height, body.width * 0.85)
	local entry = { puppet = body, at = at, fit = fit, started = os.clock(), rank = rank }
	table.insert(live, entry)
	stage:burst("HatchBurst", ORIGIN + at + Vector3.new(0, 2.6 * small, 0), 0.62 * small)
	if rank >= 2 then
		stage:burst("Reveal" .. pet.rarity, ORIGIN + at + Vector3.new(0, 2.4 * small, 3), 0.72 * small)
	end
	sound("EggHatch", 1, 0.55)
	sound("PetPop", 1.05 - rank * 0.04)
	if rank >= 2 then
		sound("Reveal" .. pet.rarity)
	end
	plate(stage, pet, ORIGIN + at + Vector3.new(0, -1.75 * small, -1), small)
end

local function alive(stage, live: { any })
	return RunService.RenderStepped:Connect(function()
		for index, entry in live do
			local t = os.clock() - entry.started
			local rise = math.min(t / 0.55, 1)
			local size = entry.fit * math.max(backOut(rise), 0.03)
			local jump = math.sin(math.min(t / 0.7, 1) * math.pi) * 2.2
			local after = math.max(t - 0.7, 0)
			local land = math.exp(-after * 6) * math.cos(after * 22) * (if after > 0 then 0.22 else 0)
			local bob = if after > 0 then math.abs(math.sin(after * 2.6 + index)) * 0.22 else 0
			-- one and a half quick turns, then a slow sway that shows the sides
			local turn = (1 - math.min(t / 0.9, 1)) ^ 2 * math.pi * 4 + math.sin(after * 1.3) * 0.42
			entry.puppet:set(CFrame.new(ORIGIN + entry.at + Vector3.new(0, jump + bob, 0)) * CFrame.Angles(0, turn, 0), size * (1 + land), size * (1 - land))
		end
	end)
end

local function showDone(stage, best: number, count: number)
	stage.skip = false
	task.wait(0.35)
	stage.skip = false
	stage.hint.Text = "Tap to continue"
	stage:over(1 + best * 0.5 + math.min(count, 4) * 0.2)
	stage.skip = false
	TweenService:Create(stage.white, TweenInfo.new(0.16), { BackgroundTransparency = 0 }):Play()
	task.wait(0.18)
end

local function hatch(stage, info: any)
	local pets = table.clone(info.pets)
	-- the best one waits for last
	table.sort(pets, function(a, b)
		return (RANK[a.rarity] or 1) < (RANK[b.rarity] or 1)
	end)
	local count = #pets
	local best = RANK[pets[count].rarity] or 1
	local at, away, need = spots(count)
	local small = if count == 1 then 1 else 0.86
	stage.distance, stage.need = away, need
	if count > 4 then
		stage.height = 2.4
	end

	local eggs = {}
	for i = 1, count do
		local top, bottom = eggHalves(info.egg, stage.folder)
		local core = new("Part", { Shape = Enum.PartType.Ball, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Material = Enum.Material.Neon, Size = Vector3.one * 2.9 * small, Transparency = 1, Color = LOOK[1][3], CFrame = CFrame.new(ORIGIN + at[i] + Vector3.new(0, 2.6 * small, 0)) }, stage.folder)
		local glow = new("PointLight", { Range = 14, Brightness = 0, Shadows = false }, core)
		eggs[i] = { top = top, bottom = bottom, core = core, glow = glow, at = at[i], gap = 0, phase = i * 1.7, stand = bottom == nil }
	end
	local fit = 0.86 * small
	local function pose(egg, drop: number, lean: number, wide: number, tall: number, gap: number)
		local place = CFrame.new(ORIGIN + egg.at + Vector3.new(0, drop, 0)) * CFrame.Angles(0, 0, lean)
		if egg.bottom then
			egg.bottom:set(place, fit * wide, fit * tall)
			egg.top:set(place * CFrame.new(0, gap, 0) * CFrame.Angles(gap * 0.16, gap * 0.3, gap * 0.1), fit * wide, fit * tall)
		else
			egg.top:set(place, fit * wide * (1 + gap * 0.06), fit * tall)
		end
		egg.core.Transparency = if gap > 0.02 then 0.05 else 1
		egg.core.Color = stage.now[3]:Lerp(WHITE, 0.45)
		egg.core.CFrame = place * CFrame.new(0, 2.6 * fit + gap * 0.4, 0)
		egg.glow.Color = stage.now[3]
		egg.glow.Brightness = gap * 7
	end

	-- 1. the eggs fall in and bounce
	stage:flash(WHITE, 1, 0.3)
	for _, egg in eggs do
		pose(egg, 16, 0, 0.9, 1.12, 0)
	end
	local landed = {}
	stage:over(0.62 + (count - 1) * 0.07, function(alpha)
		local seconds = alpha * (0.62 + (count - 1) * 0.07)
		for i, egg in eggs do
			local t = math.clamp((seconds - (i - 1) * 0.07) / 0.62, 0, 1)
			local fall = math.min(t / 0.5, 1)
			local after = math.max(t - 0.5, 0) / 0.5
			if t >= 0.5 and not landed[i] then
				landed[i] = true
				sound("EggDrop", 0.94 + i * 0.05, 0.6)
				stage.trauma = math.max(stage.trauma, 0.5)
				stage:burst("VFX_DustWave", ORIGIN + egg.at, 0.25)
			end
			local squash = math.exp(-after * 4) * math.cos(after * 13) * (if t >= 0.5 then 0.24 else 0)
			pose(egg, 16 * (1 - fall * fall) + math.sin(after * math.pi) * 0.9 * (1 - after), 0, 1 + squash, 1 - squash, 0)
		end
	end)

	-- 2. it shakes, harder every time, and the colour climbs: the more rounds, the better the pet
	local rounds = if best <= 1 then 2 elseif best <= 3 then 3 else best
	for round = 1, rounds do
		if stage.skip then
			break
		end
		stage:over(math.max(0.26 - round * 0.03, 0.1))
		if stage.skip then
			break
		end
		local mood = math.min(math.ceil(round / rounds * best), best)
		if best == 5 and round == rounds then
			mood = 4
		end
		stage:mood(mood)
		stage.spin = 14 + round * 14
		stage.punch = 2 + round * 1.6
		stage.trauma = 0.28 + round * 0.09
		sound("EggShake", 0.86 + round * 0.1)
		if round > 1 then
			sound("EggCrack", 0.9 + round * 0.07, 0.6)
		end
		for _, egg in eggs do
			stage:burst("HatchCharge", ORIGIN + egg.at + Vector3.new(0, 2.6 * small, 0), 0.5 * small)
		end
		local gapFrom, gapTo = math.max(round - 2, 0) * 0.13, (round - 1) * 0.13
		stage.distance = away * (1 - round * 0.035)
		stage:over(0.5 + round * 0.05, function(alpha)
			local fade = 1 - alpha
			for _, egg in eggs do
				local swing = math.sin(alpha * math.pi * (5 + round) + egg.phase * 0.2) * fade * (0.13 + round * 0.035)
				local puff = math.sin(alpha * math.pi * 4) * fade * 0.05
				pose(egg, 0, swing, 1 + puff, 1 - puff, gapFrom + (gapTo - gapFrom) * math.min(alpha * 3, 1))
			end
		end)
	end

	-- 3. hold your breath. A secret turns off the light first
	local gap = (rounds - 1) * 0.13
	if best == 5 then
		stage:mood(5)
		stage.blend = 1
		stage.light.Brightness = 0
		stage.rays.ImageTransparency, stage.rays2.ImageTransparency = 1, 1
		stage:must(0.85, function(alpha)
			for _, egg in eggs do
				pose(egg, 0, math.noise(alpha * 30, egg.phase) * 0.06 * alpha, 1, 1, gap * (0.3 + alpha * 0.7))
			end
		end)
		stage.rainbow = true
		stage.light.Brightness = 1.6
		stage.rays.ImageTransparency, stage.rays2.ImageTransparency = 0.35, 0.55
	else
		stage:mood(best)
		stage:over(if best >= 4 then 0.4 else 0.16, function(alpha)
			for _, egg in eggs do
				pose(egg, 0, math.noise(alpha * 24, egg.phase) * 0.12, 1 - alpha * 0.1, 1 + alpha * 0.1, gap + alpha * 0.12)
			end
		end)
		if best >= 3 then
			stage.rays.ImageTransparency, stage.rays2.ImageTransparency = 0.55, 0.72
		end
	end

	-- 4. out they come, the best one last
	stage.distance, stage.spin = away, 26
	local live = {}
	local motion = alive(stage, live)
	for i, pet in pets do
		local egg, rank = eggs[i], RANK[pet.rarity] or 1
		if i == count and count > 1 and rank >= 3 then
			stage:must(0.4, function(alpha)
				pose(egg, 0, math.noise(alpha * 26, 3) * 0.2, 1 - alpha * 0.1, 1 + alpha * 0.12, gap + alpha * 0.2)
			end)
		end
		local lid = CFrame.new(ORIGIN + egg.at)
		egg.core:Destroy()
		if egg.bottom then
			egg.bottom:destroy()
		end
		-- the lid flies off
		local side = random:NextNumber(-7, 7)
		task.spawn(function()
			local start = os.clock()
			while os.clock() - start < 0.7 and egg.top.model.Parent do
				local t = os.clock() - start
				if egg.stand then
					break
				end
				egg.top:set(lid * CFrame.new(side * t * 1.6, t * 30 - t * t * 30, -t * 5) * CFrame.Angles(t * 9, t * 5, t * 7), fit * (1 - t), fit * (1 - t))
				RunService.RenderStepped:Wait()
			end
			egg.top:destroy()
		end)
		present(stage, pet, egg.at, small, live)
		stage:flash(if rank == 5 then WHITE else WHITE:Lerp(LOOK[rank][3], 0.35), if count == 1 or i == count then 0.55 + rank * 0.09 else 0.25, 0.3 + rank * 0.07)
		stage.punch, stage.trauma = 6 + rank * 2, math.min(0.45 + rank * 0.11, 1)
		if i < count then
			stage:must(if stage.skip then 0.07 else 0.24)
		end
	end
	if best >= 4 then
		local top = eggs[count].at
		task.delay(0.55, function()
			if stage.folder.Parent then
				stage:burst("BigWin", ORIGIN + top + Vector3.new(0, 3, 2), 0.5)
			end
		end)
	end
	showDone(stage, best, count)
	motion:Disconnect()
end

local function melt(stage, info: any)
	local to = info.to
	local rank = math.max(RANK[to.rarity] or 1, 2)
	stage.distance, stage.need, stage.height = 18, 12, 3.4
	stage:mood(math.min(RANK[to.rarity] or 1, 4))
	stage:flash(WHITE, 1, 0.3)
	local ring = {}
	for i, pet in info.from do
		if i > 8 then
			break
		end
		local body = petPuppet(pet, stage.folder)
		ring[i] = { puppet = body, fit = 2.9 / math.max(body.height, body.width * 0.85) }
	end
	local core = new("Part", { Shape = Enum.PartType.Ball, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Material = Enum.Material.Neon, Size = Vector3.one * 0.1, Color = WHITE, CFrame = CFrame.new(ORIGIN + Vector3.new(0, 3.2, 0)) }, stage.folder)
	local glow = new("PointLight", { Range = 24, Brightness = 0, Shadows = false }, core)
	local function pose(turn: number, radius: number, size: number, rise: number)
		for i, item in ring do
			local a = turn + i / #ring * math.pi * 2
			local spot = ORIGIN + Vector3.new(math.cos(a) * radius, rise + math.sin(a * 2) * 0.25, math.sin(a) * radius * 0.62)
			item.puppet:set(CFrame.new(spot) * CFrame.Angles(0, turn * 1.6 + i, 0), item.fit * size, item.fit * size)
		end
	end
	-- in with a hop, round and round, faster and closer, and white
	stage:over(0.5, function(alpha)
		pose(alpha * 0.4, 4.6, math.max(backOut(alpha), 0.05), 1.6)
	end)
	sound("Fuse")
	stage:burst("HatchCharge", ORIGIN + Vector3.new(0, 3.2, 0), 0.8)
	local tint = TINT[to.variant] or LOOK[rank][3]
	stage:over(1.7, function(alpha)
		local push = alpha * alpha
		pose(0.4 + push * 21, 4.6 * (1 - push * 0.95), 1 - push * 0.55, 1.6 + push * 0.9)
		core.Size = Vector3.one * (0.1 + push * 3.4)
		core.Color = tint:Lerp(WHITE, push)
		glow.Color, glow.Brightness = tint, push * 9
		stage.trauma = math.max(stage.trauma, push * 0.5)
		stage.spin = 14 + push * 120
		stage.distance = 18 - push * 3.5
	end)
	for _, item in ring do
		item.puppet:destroy()
	end
	stage:must(0.12, function(alpha)
		core.Size = Vector3.one * (3.5 - alpha * 3)
	end)
	core:Destroy()
	stage.distance, stage.spin, stage.punch, stage.trauma = 17, 30, 16, 0.95
	stage.rays.ImageTransparency, stage.rays2.ImageTransparency = 0.5, 0.68
	if to.variant == "Rainbow" then
		stage.rainbow = true
	end
	stage:flash(WHITE, 1, 0.55)
	stage:burst("FuseBurst", ORIGIN + Vector3.new(0, 2.8, 0), 0.7)
	local live = {}
	local motion = alive(stage, live)
	present(stage, to, Vector3.zero, 1, live)
	showDone(stage, rank, 1)
	motion:Disconnect()
end

local function run(act, info: any)
	while busy do
		task.wait(0.1)
	end
	busy = true
	local stage
	local ok, problem = pcall(function()
		stage = openStage()
		act(stage, info)
	end)
	if stage then
		pcall(stage.close, stage)
	end
	busy = false
	if not ok then
		error(problem, 0)
	end
end

------------------------------------------------------------------ auto hatch: cards at the side

local cards: ScreenGui? = nil
local shown = 0

local function card(pet: any)
	local rank = RANK[pet.rarity] or 1
	local look = LOOK[rank]
	if not cards or not cards.Parent then
		cards = new("ScreenGui", { Name = "HatchCards", ResetOnSpawn = false, DisplayOrder = 40 }, Players.LocalPlayer:WaitForChild("PlayerGui"))
		new("UIListLayout", { FillDirection = Enum.FillDirection.Vertical, VerticalAlignment = Enum.VerticalAlignment.Center, HorizontalAlignment = Enum.HorizontalAlignment.Right, Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, new("Frame", {
			Name = "List", BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -14, 0.52, 0), Size = UDim2.new(0, 230, 0.6, 0),
		}, cards))
	end
	local list = cards:FindFirstChild("List")
	shown += 1
	local slot = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromOffset(if rank >= 4 then 226 else 196, if rank >= 4 then 76 else 60), LayoutOrder = shown }, list)
	local face = new("Frame", { Size = UDim2.fromScale(1, 1), Position = UDim2.fromScale(1.4, 0), BackgroundColor3 = WHITE }, slot)
	new("UICorner", { CornerRadius = UDim.new(0, 14) }, face)
	new("UIStroke", { Thickness = 3.5, Color = BLACK }, face)
	new("UIGradient", { Rotation = 90, Color = ColorSequence.new(look[1], look[2]) }, face)
	local icons = module("UiIcons")
	local image = icons and picture(icons["Pet_" .. pet.id])
	if image then
		new("ImageLabel", { BackgroundTransparency = 1, Image = image, ScaleType = Enum.ScaleType.Fit, Size = UDim2.new(0, 62, 1, 6), Position = UDim2.fromOffset(4, -3) }, face)
	end
	local left = if image then 68 else 12
	for _, line in { { pet.name, 0.08, 0.5, WHITE }, { (if pet.variant == "Normal" then "" else pet.variant .. " ") .. pet.rarity .. (if pet.new then "  NEW!" else ""), 0.58, 0.34, look[3]:Lerp(WHITE, 0.4) } } do
		local label = new("TextLabel", {
			BackgroundTransparency = 1, Position = UDim2.new(0, left, line[2], 0), Size = UDim2.new(1, -left - 8, line[3], 0), Font = Enum.Font.FredokaOne, TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = line[4], Text = line[1],
		}, face)
		new("UIStroke", { Thickness = 2, Color = BLACK }, label)
	end
	TweenService:Create(face, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = UDim2.fromScale(0, 0) }):Play()
	sound("PetPop", 1.1 - rank * 0.05, 0.4)
	if rank >= 3 then
		sound("Reveal" .. pet.rarity, 1, 0.6)
	end
	task.delay(1.6 + rank * 0.5, function()
		local out = TweenService:Create(face, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = UDim2.fromScale(1.4, 0) })
		out:Play()
		out.Completed:Wait()
		slot:Destroy()
	end)
end

------------------------------------------------------------------

function HatchShow.play(info: any)
	if #info.pets == 0 then
		return
	end
	if info.fast then
		for _, pet in info.pets do
			card(pet)
			task.wait(0.09)
		end
		return
	end
	run(hatch, info)
end

function HatchShow.fuse(info: any)
	run(melt, info)
end

return HatchShow

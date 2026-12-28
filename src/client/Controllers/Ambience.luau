--[[
What makes the city feel alive, built to be cheap: one grading tween per district
change, one particle emitter that follows the camera, a handful of birds and
moving props. Timers only, no per-frame work.
]]
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config.Ambience)
local World = require(ReplicatedStorage.Shared.Config.World)
local sound = require(script.Parent.Sound)

local Ambience = {}
local player = Players.LocalPlayer
local random = Random.new()

local STEP = 0.1
local PROP_DISTANCE = 220

local function districtAt(position: Vector3): string
	for name, d in World.Districts do
		if math.abs(position.X - d.x) < d.w / 2 and math.abs(position.Z - d.z) < d.d / 2 then
			return name
		end
	end
	return "Road"
end

local function localPart(size: Vector3): Part
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Size = size
	return part
end

local GOLD = Color3.fromRGB(255, 200, 170)
local WARM_TINT = Color3.fromRGB(255, 240, 226)
local grade: ColorCorrectionEffect
local air: Atmosphere
local motes: ParticleEmitter
local moteBox: Part
local bed: Sound?
local calls: { string } = {}

local function enter(name: string)
	local mood = Config.Districts[name] or Config.Districts.Road
	local info = TweenInfo.new(Config.BlendSeconds, Enum.EasingStyle.Sine)
	TweenService:Create(grade, info, {
		TintColor = mood.tint:Lerp(WARM_TINT, 0.6), Saturation = mood.saturation + 0.04, Contrast = mood.contrast + 0.05,
	}):Play()
	TweenService:Create(air, info, { Color = mood.haze:Lerp(GOLD, 0.55) }):Play()
	motes.Enabled = mood.motes ~= nil
	if mood.motes then
		motes.Color = ColorSequence.new(mood.motes[1])
		motes.Rate = mood.motes[2]
	end
	calls = Config.Calls[name] or {}
	if bed then
		bed:Destroy()
	end
	bed = sound.loop("Bed_" .. name, SoundService)
end

local function build()
	grade = Instance.new("ColorCorrectionEffect")
	grade.Parent = Lighting
	air = Instance.new("Atmosphere")
	-- soft golden-hour haze
	air.Density = 0.33
	air.Offset = 0.1
	air.Haze = 1.9
	air.Glare = 0.35
	air.Color = GOLD
	air.Decay = Color3.fromRGB(146, 92, 112)
	air.Parent = Lighting

	moteBox = localPart(Vector3.new(70, 1, 70))
	moteBox.Transparency = 1
	motes = Instance.new("ParticleEmitter")
	motes.Size = NumberSequence.new(0.22)
	motes.Lifetime = NumberRange.new(5, 8)
	motes.Speed = NumberRange.new(0.3, 1.2)
	motes.Acceleration = Vector3.new(0.2, -0.15, 0)
	motes.SpreadAngle = Vector2.new(180, 180)
	motes.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.3), NumberSequenceKeypoint.new(1, 1),
	})
	motes.LightEmission = 0.5
	motes.Parent = moteBox
	moteBox.Parent = workspace

	-- the fountain throws a little water
	local spout = localPart(Vector3.one)
	spout.Transparency = 1
	spout.Position = Vector3.new(0, 7, 0)
	local water = Instance.new("ParticleEmitter")
	water.Color = ColorSequence.new(Color3.fromRGB(190, 230, 255))
	water.Size = NumberSequence.new(0.35)
	water.Lifetime = NumberRange.new(0.9, 1.2)
	water.Speed = NumberRange.new(9, 12)
	water.SpreadAngle = Vector2.new(22, 22)
	water.Acceleration = Vector3.new(0, -28, 0)
	water.Rate = 14
	water.Parent = spout
	spout.Parent = workspace
end

local function makeFlocks()
	local flocks = {}
	for _, spot in (World.info and World.info.Flocks) or Config.Flocks do
		local flock = { at = Vector3.new(spot.x, 0.4, spot.z), birds = {}, away = false }
		local assets = ReplicatedStorage:FindFirstChild("Assets")
		local pigeon = assets and assets:FindFirstChild("Models") and assets.Models:FindFirstChild("Pigeon")
		for _ = 1, 4 do
			local bird: any
			if pigeon and pigeon:IsA("Model") and pigeon.PrimaryPart then
				bird = pigeon:Clone()
				for _, part in bird:GetDescendants() do
					if part:IsA("BasePart") then
						part.CanCollide = false
						part.CanQuery = false
					end
				end
				bird.PrimaryPart.Anchored = true
			else
				bird = localPart(Vector3.new(0.7, 0.5, 1))
				bird.Color = Color3.fromRGB(150, 150, 168)
			end
			bird:PivotTo(CFrame.new(flock.at + Vector3.new(random:NextNumber(-3, 3), 0, random:NextNumber(-3, 3)))
				* CFrame.Angles(0, random:NextNumber(0, 6), 0))
			bird.Parent = workspace
			table.insert(flock.birds, { model = bird, home = bird:GetPivot() })
		end
		table.insert(flocks, flock)
	end
	return flocks
end

-- birds may be models, so they are flown by pivot for a second and a half
local function scatter(flock, from: Vector3)
	flock.away = true
	local direction = (flock.at - from) * Vector3.new(1, 0, 1)
	direction = if direction.Magnitude > 0.1 then direction.Unit else Vector3.zAxis
	local targets = {}
	for i, bird in flock.birds do
		local target = bird.home.Position + direction * random:NextNumber(20, 34)
			+ Vector3.new(random:NextNumber(-8, 8), random:NextNumber(16, 26), random:NextNumber(-8, 8))
		targets[i] = CFrame.lookAt(target, target + direction)
	end
	task.spawn(function()
		local started = os.clock()
		repeat
			task.wait()
			local alpha = math.min((os.clock() - started) / 1.5, 1)
			for i, bird in flock.birds do
				bird.model:PivotTo(bird.home:Lerp(targets[i], alpha * alpha))
			end
		until alpha >= 1
		for _, bird in flock.birds do
			bird.model.Parent = nil
		end
		task.wait(12)
		for _, bird in flock.birds do
			bird.model:PivotTo(bird.home)
			bird.model.Parent = workspace
		end
		flock.away = false
	end)
end

-- at most 8 nearby props move, ten times a second
local function movingProps(): { { model: Model, kind: string, home: CFrame } }
	local found = {}
	local world = workspace:FindFirstChild("World")
	local city = world and world:FindFirstChild("City")
	local eye = workspace.CurrentCamera.CFrame.Position
	for name, kind in Config.MovingProps do
		local folder = city and city:FindFirstChild(name)
		for _, model in folder and folder:GetChildren() or {} do
			if #found >= 8 then
				return found
			end
			if model:IsA("Model") and (model:GetPivot().Position - eye).Magnitude < PROP_DISTANCE then
				local home = model:GetAttribute("Home")
				if not home then
					home = model:GetPivot()
					model:SetAttribute("Home", home)
				end
				table.insert(found, { model = model, kind = kind, home = home })
			end
		end
	end
	return found
end

function Ambience.start()
	build()
	local flocks = makeFlocks()
	local district = ""
	local props = {}
	local tick, nextCall = 0, 8

	task.spawn(function()
		while true do
			task.wait(STEP)
			tick += 1
			local now = workspace:GetServerTimeNow()
			for index, prop in props do
				if prop.kind == "spin" then
					prop.model:PivotTo(prop.home * CFrame.Angles(0, now * 0.4, 0))
				else
					local wave = math.sin(now * 0.9 + index * 1.7)
					prop.model:PivotTo(prop.home * CFrame.new(0, wave * 0.5, 0) * CFrame.Angles(0, 0, wave * 0.025))
				end
			end

			if tick % 5 == 0 then -- twice a second
				local eye = workspace.CurrentCamera.CFrame.Position
				moteBox.Position = eye + Vector3.new(0, 6, 0)
				local here = districtAt(eye)
				if here ~= district then
					district = here
					enter(here)
				end
				local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
				if root then
					for _, flock in flocks do
						if not flock.away and (root.Position - flock.at).Magnitude < 11 then
							scatter(flock, root.Position)
						end
					end
				end
			end

			if tick % 30 == 0 then
				props = movingProps()
			end

			if tick * STEP >= nextCall then
				nextCall = tick * STEP + random:NextNumber(6, 16)
				if #calls > 0 then
					-- from somewhere around the listener, so it has a direction
					local eye = workspace.CurrentCamera.CFrame.Position
					local angle = random:NextNumber(0, math.pi * 2)
					sound(calls[random:NextInteger(1, #calls)], eye + Vector3.new(math.cos(angle) * 40, 4, math.sin(angle) * 40))
				end
			end
		end
	end)
end

return Ambience

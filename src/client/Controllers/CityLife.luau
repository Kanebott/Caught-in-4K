--[[
Traffic, walkers, turning sails and wheels, and looping effects, from the art
thread's Assets.Models.CityLife data. Everything is local, only exists near the
camera, and is capped so phones keep up.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local LoopPath = require(ReplicatedStorage.Shared.LoopPath)
local Crowd = require(ReplicatedStorage.Shared.Crowd)
local Animations = require(script.Parent.Animations)
local Studs = require(script.Parent.Parent.UI.Studs)
local sound = require(script.Parent.Sound)

local CityLife = {}
local player = Players.LocalPlayer

local NEAR = 220
local MAX_CARS, MAX_WALKERS, MAX_EMITTERS = 8, 22, 8

local models: Instance
local vfx: Instance?
local data: any
local movers: { any } = {} -- cars and walkers
local emitters: { any } = {}
local ferris: { [Model]: { Model } } = {}

local function clone(name: string): Model?
	local template = models:FindFirstChild(name)
	if not template or not template:IsA("Model") then
		return nil
	end
	local model = template:Clone()
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
		end
	end
	if model.PrimaryPart then
		model.PrimaryPart.Anchored = true
	end
	return model
end

local function addLoop(loop: any, count: number, name: (number) -> string, isCar: boolean)
	for i = 1, count do
		table.insert(movers, {
			points = loop.points, y = loop.y or 0, speed = loop.speed, i = i, count = count,
			name = name(i), lag = 0, car = isCar,
		})
	end
end

-- the server computes the same spot from the same clock when it rates a clip
local function place(mover: any): CFrame
	local along = LoopPath.along(mover.points, mover.speed, mover.i, mover.count, workspace:GetServerTimeNow())
	local position, direction = LoopPath.at(mover.points, along - mover.lag, mover.y)
	return CFrame.lookAt(position, position + direction)
end

local function bubble(mover: any, text: string)
	if mover.bubble == text then
		return
	end
	mover.bubble = text
	local root = mover.model and mover.model.PrimaryPart
	if not root then
		return
	end
	local gui = root:FindFirstChild("Bubble")
	if not gui then
		gui = Studs.make("BillboardGui", { Name = "Bubble", Size = UDim2.fromOffset(60, 28), StudsOffsetWorldSpace = Vector3.new(0, 7, 0), MaxDistance = 90 }, root)
		Studs.label(gui, "", { Name = "Text" })
	end
	(gui :: any).Text.Text = text
end

-- which loop walkers and cars are close enough to exist, nearest first, capped
local function choose()
	local eye = workspace.CurrentCamera.CFrame.Position
	local cars, walkers = 0, 0
	local order = {}
	for _, mover in movers do
		mover.distance = (place(mover).Position - eye).Magnitude
		table.insert(order, mover)
	end
	table.sort(order, function(a, b)
		return a.distance < b.distance
	end)
	for _, mover in order do
		local wanted = mover.distance < NEAR
		if wanted and mover.car then
			cars += 1
			wanted = cars <= MAX_CARS
		elseif wanted then
			walkers += 1
			wanted = walkers <= MAX_WALKERS
		end
		if wanted and not mover.model then
			local model = clone(mover.name)
			if model then
				mover.model, mover.bubble = model, nil
				model:PivotTo(place(mover))
				model.Parent = workspace
				if not mover.car then
					Animations.play(model, "Walk")
				end
			end
		elseif not wanted and mover.model then
			mover.model:Destroy()
			mover.model = nil
		end
	end

	-- looping effects: only the closest few run
	table.sort(emitters, function(a, b)
		return (a.at - eye).Magnitude < (b.at - eye).Magnitude
	end)
	for index, emitter in emitters do
		local wanted = index <= MAX_EMITTERS and (emitter.at - eye).Magnitude < NEAR
		if wanted and not emitter.model then
			local template = vfx and vfx:FindFirstChild(emitter.name)
			if template then
				emitter.model = template:Clone()
				emitter.model:PivotTo(CFrame.new(emitter.at))
				emitter.model.Parent = workspace
			end
		elseif not wanted and emitter.model then
			emitter.model:Destroy()
			emitter.model = nil
		end
	end
end

local function turn(now: number)
	local world = workspace:FindFirstChild("World")
	local city = world and world:FindFirstChild("City")
	if not city then
		return
	end
	local eye = workspace.CurrentCamera.CFrame.Position
	for name, roller in data.Rollers do
		local folder = city:FindFirstChild(name)
		for _, model in folder and folder:GetChildren() or {} do
			local origin = model:GetAttribute("Origin") :: CFrame?
			if not origin or not model:IsA("Model") then
				continue
			end
			local close = (origin.Position - eye).Magnitude < NEAR + 80
			local angle = math.rad(now * roller.speed)
			if close and model.PrimaryPart == nil then
				local hub = roller.hub * model:GetScale()
				-- rotate the pivot around the hub without depending on where the pivot is
				local spin = origin * CFrame.new(hub) * CFrame.Angles(0, 0, angle) * CFrame.new(-hub) * origin:Inverse()
				local rest = model:GetAttribute("Rest") :: CFrame?
				if not rest then
					rest = model:GetPivot()
					model:SetAttribute("Rest", rest)
				end
				model:PivotTo(spin * (rest :: CFrame))
			end
			if name ~= "FerrisRotor" then
				continue
			end
			local cabins = ferris[model]
			if close and not cabins then
				cabins = {}
				for _ = 1, data.Ferris.count do
					local cabin = clone(data.Ferris.cabin)
					if cabin then
						cabin.Parent = workspace
						table.insert(cabins, cabin)
					end
				end
				ferris[model] = cabins
			elseif not close and cabins then
				for _, cabin in cabins do
					cabin:Destroy()
				end
				ferris[model] = nil
				cabins = nil
			end
			for i, cabin in cabins or {} do
				local around = math.rad(i * 360 / data.Ferris.count) + angle
				local hang = (origin * CFrame.new(roller.hub)).Position
					+ origin:VectorToWorldSpace(Vector3.new(math.cos(around), math.sin(around), 0) * data.Ferris.radius)
				cabin:PivotTo(CFrame.new(hang - Vector3.new(0, data.Ferris.drop, 0)) * origin.Rotation)
			end
		end
	end
end

local function step(delta: number)
	local now = workspace:GetServerTimeNow()
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	for _, mover in movers do
		if not mover.model then
			mover.lag = 0
			continue
		end
		local at = place(mover)
		local blocked, greet = false, false
		if root then
			local offset = at:PointToObjectSpace(root.Position)
			if mover.car then
				blocked = offset.Z < -2 and offset.Z > -16 and math.abs(offset.X) < 5 and math.abs(offset.Y) < 8
			else
				greet = offset.Magnitude < 8
			end
		end
		if blocked or greet then
			mover.lag += mover.speed * delta
		end
		if blocked then
			if mover.bubble ~= "beep!" then
				sound("CarHorn", at.Position)
			end
			bubble(mover, "beep!")
		else
			-- after waiting for you, hurry back to where the clock says they should be
			if not greet then
				mover.lag = math.max(mover.lag - mover.speed * delta, 0)
			end
			bubble(mover, if greet then "👋" else "")
		end
		if greet and root then
			at = CFrame.lookAt(at.Position, Vector3.new(root.Position.X, at.Position.Y, root.Position.Z))
		end
		mover.model:PivotTo(at)
	end
	turn(now)
end

function CityLife.start()
	task.spawn(function()
		local assets = ReplicatedStorage:WaitForChild("Assets")
		models = assets:WaitForChild("Models")
		vfx = assets:FindFirstChild("VFX")
		local module = models:WaitForChild("CityLife", 30)
		if not module or not module:IsA("ModuleScript") then
			return
		end
		data = require(module) :: any
		for l, loop in data.Traffic do
			addLoop(loop, loop.cars, function(i)
				return (Crowd.car(data, l, i))
			end, true)
		end
		local walker = 0
		for _, loop in data.Walkers do
			addLoop(loop, Crowd.walkers(loop), function(i)
				walker += 1
				return if data.People then Crowd.person(data.People, walker) else loop.cast[(i - 1) % #loop.cast + 1]
			end, false)
		end
		for _, entry in data.Emitters do
			table.insert(emitters, { name = entry[1], at = entry[2] })
		end
		RunService.RenderStepped:Connect(step)
		while true do
			choose()
			task.wait(1)
		end
	end)
end

return CityLife

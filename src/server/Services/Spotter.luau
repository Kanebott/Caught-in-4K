--[[
What there is to film besides townspeople and scripted moments: other players and
what they are doing, their vehicles, passing traffic and walkers, and whatever
building or prop the camera is pointed at. Clips uses this to rate any scene.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LoopPath = require(ReplicatedStorage.Shared.LoopPath)
local Crowd = require(ReplicatedStorage.Shared.Crowd)

local Clips = require(script.Parent.Clips)
local World = require(script.Parent.World)

local Spotter = {}

local life: any

local function players(recorder: Player): { any }
	local things = {}
	for _, other in Players:GetPlayers() do
		local character = other ~= recorder and other.Character
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if not root or not humanoid then
			continue
		end
		local velocity = root.AssemblyLinearVelocity
		local wild, kind, label = 6, "player", other.DisplayName
		if root.AssemblyAngularVelocity.Magnitude > 6 then
			wild, kind, label = 45, "stunt", other.DisplayName .. " mid-flip"
		elseif math.abs(velocity.Y) > 25 then
			wild, kind, label = 30, "airtime", other.DisplayName .. " flying"
		elseif humanoid.SeatPart and velocity.Magnitude > 30 then
			wild, kind, label = 28, "speed", other.DisplayName .. " flooring it"
		elseif humanoid.SeatPart then
			wild, kind, label = 14, "ride", other.DisplayName .. " cruising"
		elseif velocity.Magnitude > 4 then
			wild = 10
		end
		table.insert(things, { key = "player" .. other.UserId, kind = kind, wild = wild, label = label, position = root.Position })
	end
	return things
end

-- spotting an expensive car is a moment of its own
local CARS = {
	Common = { "traffic", 7, "Rush hour" }, Uncommon = { "nicecar", 11, "A nice ride" },
	Rare = { "rarecar", 20, "A rare car" }, Exotic = { "supercar", 34, "A supercar spotted" },
}

local function along(things: { any }, loop: any, i: number, count: number, key: string, spot: { any }, now: number)
	local position = LoopPath.at(loop.points, LoopPath.along(loop.points, loop.speed, i, count, now), loop.y or 0)
	table.insert(things, { key = key, kind = spot[1], wild = spot[2], label = spot[3], position = position + Vector3.new(0, 3, 0) })
end

local function traffic(): { any }
	local things = {}
	if not life then
		return things
	end
	local now = workspace:GetServerTimeNow()
	for l, loop in life.Traffic do
		for i = 1, loop.cars do
			local _, tier = Crowd.car(life, l, i)
			along(things, loop, i, loop.cars, `car{l}_{i}`, CARS[tier], now)
		end
	end
	for l, loop in life.Walkers do
		local count = Crowd.walkers(loop)
		for i = 1, count do
			along(things, loop, i, count, `walker{l}_{i}`, { "walkers", 4, "People going by" }, now)
		end
	end
	return things
end

-- names that are worth more than an ordinary wall
local SIGHTS = { Ferris = 16, Windmill = 14, Balloon = 16, Carousel = 14, Boat = 9, Holo = 12, Crooked = 9, Fountain = 9 }

-- the building or prop in the middle of the frame, so there is always something to judge
local function scenery(_: Player, camera: CFrame): { any }
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { World.folder :: Folder }
	local hit = workspace:Raycast(camera.Position, camera.LookVector * 120, params)
	if not hit then
		return {}
	end
	local model = hit.Instance:FindFirstAncestorWhichIsA("Model")
	local name = if model and model.Parent and model.Name ~= "City" then model.Parent.Name else hit.Instance.Name
	if name == "City" or name == "World" or name == "Part" or name == "Ground" then
		name = if model and model.Name ~= "City" then model.Name else "Street"
	end
	local wild = 2
	for word, value in SIGHTS do
		if string.find(name, word) then
			wild = value
		end
	end
	local label = string.gsub(string.gsub(name, "[_%d]+", " "), "(%l)(%u)", "%1 %2")
	-- the ray already proved it can be seen
	return { { key = "scenery" .. name, kind = "scenery", wild = wild, label = label, position = hit.Position, seen = true } }
end

function Spotter.start()
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local models = assets and assets:FindFirstChild("Models")
	local module = models and models:FindFirstChild("CityLife")
	if module and module:IsA("ModuleScript") then
		life = require(module) :: any
	end
	Clips.addSource(players)
	Clips.addSource(traffic)
	Clips.addSource(scenery)
end

return Spotter

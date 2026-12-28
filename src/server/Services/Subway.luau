--[[
The subway: stand on a station and pick another on the map. An entrance stands at each
marker "Subway_<District>" the art places; other districts get one beside a street near
their middle. Locked districts cannot be travelled to.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Config.World)
local Net = require(ReplicatedStorage.Shared.Net)

local Data = require(script.Parent.Data)
local Pages = require(script.Parent.Pages)
local World = require(script.Parent.World)

local Subway = {}

-- places that already have an open spot; the rest are worked out from the street grid
local FIXED = { Downtown = Vector3.new(52.67, 0, 0) }
local RADIUS = 5

local stations: { [string]: CFrame } = {}
local inside: { [Player]: string } = {}

local function groundAt(x: number, z: number): number?
	local hit = workspace:Raycast(Vector3.new(x, 300, z), Vector3.new(0, -600, 0))
	return hit and hit.Position.Y
end

local function free(at: Vector3): boolean
	local params = OverlapParams.new()
	return #workspace:GetPartBoundsInBox(CFrame.new(at + Vector3.new(0, 6, 0)), Vector3.new(10, 9, 10), params) == 0
end

-- a clear patch of ground beside the street node nearest the middle of the district
local function findSpot(district: any): Vector3
	local roads = Layout.info and Layout.info.Roads
	local nodes = {}
	for _, node in roads and roads.nodes or {} do
		local x, z = node[1] or node.x, node[2] or node.z
		if math.abs(x - district.x) < district.w / 2 and math.abs(z - district.z) < district.d / 2 then
			table.insert(nodes, Vector2.new(x, z))
		end
	end
	local middle = Vector2.new(district.x, district.z)
	table.sort(nodes, function(a, b)
		return (a - middle).Magnitude < (b - middle).Magnitude
	end)
	table.insert(nodes, middle)
	for _, node in nodes do
		for _, offset in { Vector2.new(36, 36), Vector2.new(-36, 36), Vector2.new(36, -36), Vector2.new(-36, -36) } do
			local x, z = node.X + offset.X, node.Y + offset.Y
			local y = groundAt(x, z)
			if y and y < 8 and y > -3 and free(Vector3.new(x, y, z)) then
				return Vector3.new(x, y, z)
			end
		end
	end
	local y = groundAt(middle.X, middle.Y) or 0
	return Vector3.new(middle.X, y, middle.Y)
end

local function title(name: string): string
	return (string.gsub(name, "(%l)(%u)", "%1 %2"))
end

local function build(name: string, at: CFrame, entrance: boolean)
	local folder = Instance.new("Model")
	folder.Name = "Station_" .. name
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local models = assets and assets:FindFirstChild("Models")
	local template = models and (models:FindFirstChild("SubwayStation") or models:FindFirstChild("Subway"))
	if entrance and template and template:IsA("Model") then
		local model = template:Clone()
		for _, part in model:GetDescendants() do
			if part:IsA("BasePart") then
				part.Anchored = true
			end
		end
		model:PivotTo(at)
		model.Parent = folder
	end
	local pad = Instance.new("Part")
	pad.Name = "Pad"
	pad.Shape = Enum.PartType.Cylinder
	pad.Anchored, pad.CanCollide, pad.CanQuery = true, false, false
	pad.Size = Vector3.new(0.3, RADIUS * 2, RADIUS * 2)
	pad.CFrame = CFrame.new(at.Position + Vector3.new(0, 0.3, 0)) * CFrame.Angles(0, 0, math.rad(90))
	pad.Color = Color3.fromRGB(60, 220, 255)
	pad.Material = Enum.Material.Neon
	pad.Transparency = 0.45
	pad.Parent = folder
	local gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromOffset(190, 44)
	gui.StudsOffsetWorldSpace = Vector3.new(0, 13, 0)
	gui.AlwaysOnTop = true
	gui.MaxDistance = 320
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextStrokeTransparency = 0
	label.Text = "🚇 Subway"
	label.Parent = gui
	gui.Parent = pad
	-- the art's looping platform effect, when there is one
	local vfx = assets and assets:FindFirstChild("VFX")
	local idle = vfx and vfx:FindFirstChild("SubwayIdle")
	if idle then
		pcall(function()
			local effect = if idle:IsA("ModuleScript") then (require(idle) :: any)() else idle:Clone()
			if effect:IsA("ParticleEmitter") then
				effect.Parent = pad
			end
			for _, item in effect:GetDescendants() do
				if item:IsA("ParticleEmitter") then
					item.Parent = pad
				end
			end
		end)
	end
	folder.Parent = workspace
end

local function open(data: any, name: string): boolean
	local district = Layout.Districts[name]
	return data.followers >= district.followers or (district.rebirths ~= nil and data.rebirths >= district.rebirths)
end

local function list(player: Player, here: string): { any }
	local data = Data.get(player)
	local out = {}
	for name, at in stations do
		table.insert(out, {
			id = name, title = title(name), at = at.Position, here = name == here,
			locked = not data or not open(data, name), followers = Layout.Districts[name].followers,
		})
	end
	table.sort(out, function(a, b)
		return a.title < b.title
	end)
	return out
end

local function arrival(at: CFrame): CFrame
	return CFrame.new(at.Position + Vector3.new(0, 5, 0)) * at.Rotation
end

function Subway.start()
	for name, district in Layout.Districts do
		local marker = World.stands["Subway_" .. name]
		-- downtown's entrance is already part of the city
		local at = marker or CFrame.new(FIXED[name] or findSpot(district))
		stations[name] = at
		build(name, at, marker ~= nil or FIXED[name] == nil)
	end

	Pages.action("ride", function(player, name)
		local data = Data.get(player)
		local here = inside[player]
		local character = player.Character
		if not data or not here or type(name) ~= "string" or not stations[name] or name == here or not character then
			return nil
		end
		if not open(data, name) then
			return "That district is still locked."
		end
		inside[player] = name -- no menu on arrival until they step off
		pcall(player.RequestStreamAroundAsync, player, stations[name].Position, 3)
		local humanoid = character:FindFirstChildOfClass("Humanoid")
		if humanoid then
			humanoid.Sit = false
		end
		Net.get("Notice"):FireClient(player, "rode", title(name))
		character:PivotTo(arrival(stations[name]))
		return nil
	end)

	task.spawn(function()
		while task.wait(0.3) do
			for _, player in Players:GetPlayers() do
				local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
				if not root then
					continue
				end
				local found
				for name, at in stations do
					local d = root.Position - at.Position
					if Vector2.new(d.X, d.Z).Magnitude < RADIUS and math.abs(d.Y) < 12 then
						found = name
						break
					end
				end
				if found and not inside[player] then
					inside[player] = found
					Net.get("Notice"):FireClient(player, "subway", list(player, found))
				elseif not found then
					inside[player] = nil
				end
			end
		end
	end)
end

function Subway.remove(player: Player)
	inside[player] = nil
end

return Subway

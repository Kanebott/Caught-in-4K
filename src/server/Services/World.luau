-- Builds the city (or clones the art thread's City model) and exposes its markers.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Layout = require(ReplicatedStorage.Shared.Config.World)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Ambience = require(ReplicatedStorage.Shared.Config.Ambience)
local Career = require(ReplicatedStorage.Shared.Config.Career)

local Placeholder = require(script.Parent.PlaceholderCity)

local World = {}
World.folder = nil :: Folder?
World.markers = {} :: { [string]: CFrame }
World.newsroom = CFrame.identity
-- where the art wants egg stands ("Egg_<Id>"), the fusion machine and the boards ("Board_<Id>")
World.stands = {} :: { [string]: CFrame }
World.wifi = {} :: { CFrame }
World.mechanic = CFrame.identity
World.properties = {} :: { [string]: CFrame }
World.billboards = {} :: { BasePart }
World.vehicleSpawns = {} :: { CFrame }
World.spawn = CFrame.identity
World.homeDoor = CFrame.identity
World.homePlots = {} :: { CFrame } -- where each player's house stands; -Z faces the street
World.tradeDock = CFrame.identity

local function ground(entry): CFrame
	return CFrame.new(entry.x, 0, entry.z) * CFrame.Angles(0, math.rad(entry.yaw or 0), 0)
end

local function loadCity(): Instance?
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local models = assets and assets:FindFirstChild("Models")
	local asset = models and (models:FindFirstChild("City") or models:FindFirstChild("TownSquare"))
	if not asset then
		return nil
	end
	if asset:IsA("ModuleScript") then
		local ok, built = pcall(function()
			return (require(asset) :: any)()
		end)
		if not ok then
			warn("City builder failed: " .. tostring(built))
			return nil
		end
		return built
	end
	return asset:Clone()
end

-- city templates are only needed by the server; taking them out of ReplicatedStorage saves phone memory
local function keepOnlyActors()
	local actors = {}
	for id, moment in Moments do
		for name in moment.actors do
			actors[name] = true
			actors[id .. "_" .. name] = true
			local look = moment.looks and moment.looks[name]
			if look and look.model then
				actors[look.model] = true
			end
		end
	end
	local models = ReplicatedStorage.Assets.Models
	-- the living-city data and what it moves are drawn by clients
	local life = models:FindFirstChild("CityLife")
	if life then
		local data = (require(life) :: any)
		actors.CityLife = true
		actors.CityDetail = true
		actors.CityInfo = true
		actors[data.Ferris.cabin] = true
		actors.Pigeon = true
		for name in data.Rollers do
			actors[name] = true
		end
		for _, name in data.Cars do
			actors[name] = true
		end
		for _, name in data.People or {} do
			actors[name] = true
		end
	end
	for _, template in models:GetChildren() do
		if not actors[template.Name] and not string.match(template.Name, "^Npc_") then
			template.Parent = ServerStorage
		end
	end
end

-- where each turning prop's model origin is, worked out from one of its parts
local function markOrigins(city: Instance)
	local models = ReplicatedStorage.Assets.Models
	for _, name in { "WindmillSails", "FerrisRotor" } do
		local template = models:FindFirstChild(name)
		local folder = city:FindFirstChild(name)
		local root = template and template:IsA("Model") and template.PrimaryPart
		if not root or not folder then
			continue
		end
		local reference
		for _, part in (template :: Model):GetDescendants() do
			if part:IsA("BasePart") and part ~= root then
				reference = part
				break
			end
		end
		for _, model in folder:GetChildren() do
			local placed = model:FindFirstChildWhichIsA("BasePart", true)
			if model:IsA("Model") and placed and reference then
				local offset = root.CFrame:ToObjectSpace(reference.CFrame)
				local scaled = CFrame.new(offset.Position * model:GetScale()) * offset.Rotation
				model:SetAttribute("Origin", placed.CFrame * scaled:Inverse())
				model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
			end
		end
	end
end

local function readMarkers(city: Instance)
	local markers = city:FindFirstChild("Markers")
	if not markers then
		return
	end
	local vehicles, plots, wifi = {}, {}, {}
	for _, marker in markers:GetChildren() do
		if not marker:IsA("BasePart") then
			continue
		end
		local cf = marker.CFrame - Vector3.new(0, marker.Size.Y / 2, 0)
		local moment = string.match(marker.Name, "^Moment_(.+)$")
		if moment then
			World.markers[moment] = cf
		elseif string.match(marker.Name, "^Wifi_") or string.match(marker.Name, "^Upload_") then
			table.insert(wifi, cf)
		elseif string.match(marker.Name, "^Egg_") or string.match(marker.Name, "^Board_") or string.match(marker.Name, "^Subway_") or marker.Name == "Fusion" then
			World.stands[marker.Name] = cf
		elseif marker.Name == "Newsroom" then
			World.newsroom = cf
		elseif marker.Name == "Mechanic" then
			World.mechanic = cf
		elseif string.match(marker.Name, "^Property_") then
			World.properties[string.sub(marker.Name, 10)] = cf
		elseif string.match(marker.Name, "^Billboard") then
			table.insert(World.billboards, marker)
		elseif string.match(marker.Name, "^Vehicle_") then
			table.insert(vehicles, cf)
		elseif marker.Name == "PlayerSpawn" then
			World.spawn = cf
		elseif string.match(marker.Name, "^HomePlot_") then
			plots[tonumber(string.match(marker.Name, "%d+")) or #plots + 1] = cf
		elseif marker.Name == "HomeDoor" then
			World.homeDoor = cf
		elseif marker.Name == "TradeDock" then
			World.tradeDock = cf
		end
		marker.Transparency = 1
		marker.CanCollide = false
		marker.CanQuery = false
	end
	if #vehicles > 0 then
		World.vehicleSpawns = vehicles
	end
	if #wifi > 0 then
		World.wifi = wifi
	end
	if #plots > 0 then
		World.homePlots = plots
	end
end

local function sign(folder: Instance, name: string, at: CFrame, text: string, color: Color3, action: string, promptName: string): Part
	local pad = Instance.new("Part")
	pad.Name = name
	pad.Anchored = true
	pad.CanCollide = false
	pad.Size = Vector3.new(10, 0.4, 10)
	pad.CFrame = at + Vector3.new(0, 0.2, 0)
	pad.Color = color
	pad.Material = if promptName == "UploadPrompt" then Enum.Material.Neon else Enum.Material.SmoothPlastic
	pad.Parent = folder

	local billboard = Instance.new("BillboardGui")
	billboard.Size = UDim2.fromOffset(170, 40)
	billboard.StudsOffset = Vector3.new(0, 9, 0)
	billboard.AlwaysOnTop = true
	billboard.MaxDistance = 300
	billboard.Parent = pad
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.Text = text
	label.TextScaled = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextStrokeTransparency = 0
	label.Parent = billboard

	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = promptName
	prompt.ActionText = action
	prompt.ObjectText = text
	prompt.MaxActivationDistance = 14
	prompt.RequiresLineOfSight = false
	prompt.Parent = pad
	return pad
end

function World.build()
	local folder = Instance.new("Folder")
	folder.Name = "World"

	for name, moment in Moments do
		World.markers[name] = ground(moment.spot)
	end
	for name, moment in Moments do
		local spots = moment.site and Layout.info and Layout.info.Spots and Layout.info.Spots[moment.district]
		if spots then
			World.markers[name] = ground(spots[moment.site])
		end
	end
	World.newsroom = ground(Layout.Newsroom)
	for _, spot in Layout.WifiSpots do
		table.insert(World.wifi, ground(spot))
	end
	World.mechanic = ground(Layout.Mechanic)
	for _, property in Career.Properties do
		local at = property.at
		local info = Layout.info and Layout.info.Properties and Layout.info.Properties[property.id]
		World.properties[property.id] = if info then CFrame.new(info.x, info.y or 0, info.z) * CFrame.Angles(0, math.rad(info.yaw or 0), 0)
			else CFrame.new(at.x, at.y, at.z)
	end
	for _, entry in Layout.VehicleSpawns do
		table.insert(World.vehicleSpawns, ground(entry))
	end
	World.spawn = ground(Layout.PlayerSpawn)
	World.homeDoor = ground(Layout.HomeDoor)
	World.tradeDock = ground(Layout.TradeDock)
	table.clear(World.homePlots)
	for _, entry in Layout.HomePlots do
		table.insert(World.homePlots, ground(entry))
	end

	local city = loadCity()
	if city then
		city.Parent = folder
		readMarkers(city)
		markOrigins(city)
		for name in Ambience.MovingProps do
			local props = city:FindFirstChild(name)
			for _, model in props and props:GetChildren() or {} do
				if model:IsA("Model") then
					model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
				end
			end
		end
		keepOnlyActors()
	else
		Placeholder.build(folder)
	end
	for name, moment in Moments do
		if moment.share then
			World.markers[name] = World.markers[moment.share]
		end
	end

	local spawnPad = Instance.new("SpawnLocation")
	spawnPad.Anchored = true
	spawnPad.Size = Vector3.new(8, 0.4, 8)
	spawnPad.CFrame = World.spawn + Vector3.new(0, 0.2, 0)
	spawnPad.Transparency = 1
	spawnPad.CanCollide = false
	spawnPad.CanQuery = false
	spawnPad.Parent = folder

	-- where clips are sent, and where cars are tuned
	sign(folder, "NewsroomPad", World.newsroom, "📰 Newsroom", Color3.fromRGB(255, 205, 80), "Upload clip", "UploadPrompt")
	for i, cf in World.wifi do
		local pad = sign(folder, "WifiPad" .. i, cf, "📶 Free Wi-Fi", Color3.fromRGB(70, 200, 210), "Upload (480p)", "UploadPrompt")
		pad.Material = Enum.Material.SmoothPlastic;
		(pad:FindFirstChildOfClass("ProximityPrompt") :: ProximityPrompt):SetAttribute("Quality", Career.Upload.WifiQuality)
	end
	sign(folder, "MechanicPad", World.mechanic, "🔧 Mechanic", Color3.fromRGB(120, 200, 255), "Tune my car", "MechanicPrompt")
	for _, property in Career.Properties do
		sign(folder, "Property_" .. property.id, World.properties[property.id], "🔑 " .. property.title, Color3.fromRGB(190, 150, 255), "Property", "PropertyPrompt")
	end
	sign(folder, "HomeDoor", World.homeDoor, "🏠 My Home", Color3.fromRGB(150, 165, 150), "Go home", "HomePrompt")
	sign(folder, "TradeDock", World.tradeDock, "🤝 Trade Dock", Color3.fromRGB(170, 150, 130), "Trade", "TradePrompt")

	-- the client's map needs to know where home and town are
	ReplicatedStorage:SetAttribute("HomeDoorPosition", World.homeDoor.Position)

	ReplicatedStorage:SetAttribute("Newsroom", World.newsroom.Position)
	ReplicatedStorage:SetAttribute("Mechanic", World.mechanic.Position)
	local hotspots = Instance.new("Folder")
	hotspots.Name = "WifiSpots"
	for i, cf in World.wifi do
		local value = Instance.new("Vector3Value")
		value.Name = tostring(i)
		value.Value = cf.Position
		value.Parent = hotspots
	end
	hotspots.Parent = ReplicatedStorage
	local spots = Instance.new("Folder")
	spots.Name = "PropertySpots"
	for id, cf in World.properties do
		local value = Instance.new("Vector3Value")
		value.Name = id
		value.Value = cf.Position
		value.Parent = spots
	end
	spots.Parent = ReplicatedStorage
	folder.Parent = workspace
	World.folder = folder
end

-- Line of sight against static world geometry (actors exist only on clients).
function World.isVisible(from: Vector3, to: Vector3): boolean
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { World.folder :: Folder }
	local hit = workspace:Raycast(from, to - from, params)
	return hit == nil or hit.Instance.Transparency > 0.5 or (hit.Position - to).Magnitude < 4
end

return World

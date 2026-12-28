--[[
Homes: every player gets their own walk-in house on a plot in the Homes district.
Five tiers, free furniture placement (saved), screens with best clips, garage,
visits and likes. House models come from the art (House_<tier>, HouseForSale);
a plain house with the same invisible markers stands in until they exist.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Homes)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Net = require(ReplicatedStorage.Shared.Net)
local Career = require(ReplicatedStorage.Shared.Config.Career)
local Gear = require(ReplicatedStorage.Shared.Config.Gear)
local EconomyMath = require(ReplicatedStorage.Shared.Logic.Economy)

local Data = require(script.Parent.Data)
local Stats = require(script.Parent.Stats)
local Pages = require(script.Parent.Pages)
local World = require(script.Parent.World)
local Props = require(script.Parent.Props)

local Homes = {}

-- property interiors are built far away from the city, one spot per player
local AWAY = Vector3.new(9000, 600, 0)
local interiors: { [Player]: { id: string, model: Model, base: CFrame } } = {}

local rooms: { [Player]: Model } = {}
local plots: { [number]: Player } = {}
local plotOf: { [Player]: number } = {}
local forSale: { [number]: Model } = {}
local bases: { [Player]: CFrame } = {} -- middle of the floor; -Z is the wall with the screens
local inside: { [Player]: Player } = {} -- visitor -> owner
local liked: { [string]: boolean } = {}
local visitors: { [Player]: { string } } = {} -- visitor board, newest first

local function byId(list, id)
	for _, entry in list do
		if entry.id == id then
			return entry
		end
	end
	return nil
end

local function part(parent: Instance, size: Vector3, cframe: CFrame, color: Color3, name: string?): Part
	local p = Instance.new("Part")
	p.Name = name or "Part"
	p.Anchored = true
	p.Size = size
	p.CFrame = cframe
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.Parent = parent
	return p
end

local function marker(model: Instance, name: string, size: Vector3, cframe: CFrame)
	local p = part(model, size, cframe, Color3.new(), name)
	p.Transparency = 1
	p.CanCollide = false
	p.CanQuery = false
end

-- stand-in house, front towards -Z of the plot, same invisible parts as the art's houses
local function placeholder(tier: any, plot: CFrame): Model
	local model = Instance.new("Model")
	local w, d = tier.width, tier.depth
	local wall, trim = Color3.fromRGB(250, 232, 205), Color3.fromRGB(210, 110, 90)
	local function at(x: number, y: number, z: number): CFrame
		return plot * CFrame.new(x, y, z)
	end
	part(model, Vector3.new(w, 1, d), at(0, 0.1, 0), Color3.fromRGB(176, 128, 92), "Floor")
	part(model, Vector3.new(w, 14, 1), at(0, 7.5, d / 2), wall)
	local side = (w - 8) / 2
	part(model, Vector3.new(side, 14, 1), at(-(8 + side) / 2, 7.5, -d / 2), wall)
	part(model, Vector3.new(side, 14, 1), at((8 + side) / 2, 7.5, -d / 2), wall)
	part(model, Vector3.new(8, 4, 1), at(0, 12.5, -d / 2), trim)
	part(model, Vector3.new(1, 14, d), at(-w / 2, 7.5, 0), wall)
	part(model, Vector3.new(1, 14, d), at(w / 2, 7.5, 0), wall)
	part(model, Vector3.new(w + 3, 1.5, d + 3), at(0, 15.2, 0), trim)
	local lamp = Instance.new("PointLight")
	lamp.Range = 40
	lamp.Parent = part(model, Vector3.new(2, 0.5, 2), at(0, 14.2, 0), Color3.fromRGB(255, 240, 200))
	marker(model, "HomeDoor", Vector3.new(8, 10, 1), at(0, 5.6, -d / 2 - 2))
	marker(model, "HomeSpawn", Vector3.one, at(0, 3.5, -d / 2 + 5))
	-- screens hang on the back wall and face into the room (their -Z)
	for i = 1, tier.screens do
		local x = w / 2 - w * i / (tier.screens + 1)
		marker(model, "HomeScreen_" .. i, Vector3.new(math.min(9, w / (tier.screens + 1) - 1), 6, 0.4), at(x, 8, d / 2 - 0.8))
	end
	for i = 1, 3 do
		marker(model, "HomeShelf_" .. i, Vector3.one, at(-w / 2 + 1.2, 10, -d / 4 + i * 5))
	end
	for i = 1, tier.garage do
		marker(model, "Garage_" .. i, Vector3.new(6, 1, 9), at(-(tier.garage - 1) * 5 + (i - 1) * 10, 0.5, -d / 2 - 9))
	end
	return model
end

local function house(tier: any, plot: CFrame): Model
	local model = Props.place("House_" .. tier.id, plot, workspace)
	if not model then
		model = placeholder(tier, plot)
		model.Parent = workspace
	end
	local built = model :: Model
	built.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	for _, child in built:GetDescendants() do
		if child:IsA("BasePart") and (child.Name == "HomeDoor" or child.Name == "HomeSpawn" or string.match(child.Name, "^Home[SG]") or string.match(child.Name, "^Garage_")) then
			child.Transparency = 1
			child.CanCollide = false
			child.CanQuery = false
		end
	end
	return built
end

local function find(model: Instance, name: string): BasePart?
	local found = model:FindFirstChild(name, true)
	return if found and found:IsA("BasePart") then found else nil
end

local function showForSale(index: number)
	if forSale[index] then
		return
	end
	local model = Props.place("HouseForSale", World.homePlots[index], workspace)
	if model then
		forSale[index] = model
	end
end

local function claimPlot(player: Player): number?
	if plotOf[player] then
		return plotOf[player]
	end
	for index = 1, #World.homePlots do
		if not plots[index] then
			plots[index], plotOf[player] = player, index
			if forSale[index] then
				forSale[index]:Destroy()
				forSale[index] = nil
			end
			return index
		end
	end
	return nil
end

local function sign(model: Model, door: BasePart, owner: Player)
	local billboard = Instance.new("BillboardGui")
	billboard.Size = UDim2.fromOffset(200, 34)
	billboard.StudsOffsetWorldSpace = Vector3.new(0, 7, 0)
	billboard.MaxDistance = 120
	billboard.Parent = door
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextStrokeTransparency = 0
	label.Text = "🏠 " .. owner.DisplayName
	label.Parent = billboard

	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "HouseDoor"
	prompt.ActionText = "Home menu"
	prompt.MaxActivationDistance = 10
	prompt.RequiresLineOfSight = false
	prompt.Parent = door
	prompt.Triggered:Connect(function(visitor)
		if visitor ~= owner then
			inside[visitor] = owner
			local board = visitors[owner] or {}
			visitors[owner] = board
			table.insert(board, 1, visitor.DisplayName)
			board[6] = nil
		else
			inside[visitor] = owner
		end
		Pages.open(visitor, "home")
	end)
end

local function uploadPrompt(on: BasePart)
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "UploadPrompt"
	prompt.ActionText = "Upload from home"
	prompt.MaxActivationDistance = 10
	prompt.RequiresLineOfSight = false
	prompt.Parent = on
end

local function showPhoto(on: BasePart, text: string)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.Parent = on
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundColor3 = Color3.fromRGB(16, 18, 26)
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Font = Enum.Font.GothamBold
	label.TextScaled = true
	label.Text = if text == "" then "Frame a clip\nfrom My clips" else text
	label.Parent = gui
end

-- the showroom: your best vehicles on the garage spots, lit from above
local function parkGarage(player: Player, model: Model, spaces: number)
	local data = Data.get(player)
	local shown = 0
	for i = #Gear.Vehicles, 1, -1 do
		local entry = Gear.Vehicles[i]
		if shown >= spaces or not data or entry.range or not (data.owned[entry.id] or entry.cost == 0) then
			continue
		end
		local spot = find(model, "Garage_" .. (shown + 1)) or find(model, "Garage_1")
		if not spot then
			return
		end
		local ground = spot.CFrame * CFrame.new(0, -spot.Size.Y / 2, 0)
		if not find(model, "Garage_" .. (shown + 1)) then
			ground *= CFrame.new(shown * 9, 0, 0) -- more cars than marked spots: line them up
		end
		local press = (data.prestige[entry.id] or 0) > 0
		local parked = press and Props.place("Vehicle_" .. entry.id .. "_Press", ground, model)
			or Props.place("Vehicle_" .. entry.id, ground, model)
		if parked then
			-- display only: hundreds of small parts that nothing should bump into or raycast
			for _, piece in parked:GetDescendants() do
				if piece:IsA("BasePart") then
					piece.CanCollide, piece.CanQuery, piece.CanTouch = false, false, false
				end
			end
		else
			local colour = if press then Color3.fromRGB(20, 20, 24) else Color3.fromHSV((i % 9) / 9, 0.6, 0.9)
			part(model, Vector3.new(4, 1.5, 6), ground * CFrame.new(0, 0.75, 0), colour, entry.id)
		end
		local lamp = part(model, Vector3.new(1, 0.4, 1), ground * CFrame.new(0, 11, 0), Color3.fromRGB(255, 245, 220), "Spot")
		lamp.CanCollide = false
		local light = Instance.new("SpotLight")
		light.Face = Enum.NormalId.Bottom
		light.Range = 16
		light.Angle = 70
		light.Parent = lamp
		shown += 1
	end
end

local function build(player: Player): Model?
	local data = Data.get(player)
	local index = data and claimPlot(player)
	if not data or not index then
		return nil
	end
	if rooms[player] then
		rooms[player]:Destroy()
	end
	local tier = byId(Config.Tiers, data.home.tier) or Config.Tiers[1]
	local model = house(tier, World.homePlots[index])
	model.Name = "Home_" .. player.UserId
	local floor = find(model, "Floor")
	local base = if floor then floor.CFrame * CFrame.new(0, floor.Size.Y / 2, 0) else World.homePlots[index]
	bases[player] = base
	player:SetAttribute("HomeAt", base.Position)
	local w, d = tier.width, tier.depth

	local framed = 0
	for _, placed in data.home.layout do
		local item = byId(Config.Furniture, placed.id)
		if item then
			local size = Vector3.new(item.size[1], item.size[2], item.size[3])
			-- saved spots from an older, bigger room are pulled inside this one
			local x = math.clamp(placed.x, -w / 2 + 2, w / 2 - 2)
			local z = math.clamp(placed.z, -d / 2 + 2, d / 2 - 2)
			local cf = base * CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(placed.r), 0)
			local art = Props.place("Furniture_" .. item.id, cf, model)
			local shown: BasePart? = art and (art.PrimaryPart :: BasePart)
			if not art then
				local furniture = part(model, size, cf * CFrame.new(0, size.Y / 2, 0), Color3.fromRGB(item.color[1], item.color[2], item.color[3]))
				furniture.Name = item.id
				shown = furniture
			end
			if Career.Desks[item.id] and shown then
				uploadPrompt(shown)
			end
			local slots = Career.Frames.Slots[item.id]
			if slots and shown then
				local picture = art and art:FindFirstChild("Picture", true)
				local photos = {}
				for i = framed + 1, framed + slots do
					local photo = data.frames[i]
					if photo then
						table.insert(photos, `📸 {photo.title}`)
					end
				end
				framed += slots
				showPhoto(if picture and picture:IsA("BasePart") then picture else shown, table.concat(photos, "\n"))
			end
		end
	end

	-- wall of screens replaying the best clips
	local best = table.clone(data.bestClips)
	for i = 1, tier.screens do
		local spot = find(model, "HomeScreen_" .. i)
		if not spot then
			continue
		end
		local screen = part(model, spot.Size, spot.CFrame, Color3.fromRGB(20, 26, 42))
		local gui = Instance.new("SurfaceGui")
		gui.Face = Enum.NormalId.Front
		gui.Parent = screen
		local label = Instance.new("TextLabel")
		label.Size = UDim2.fromScale(1, 1)
		label.BackgroundColor3 = Color3.fromRGB(20, 26, 42)
		label.TextColor3 = Color3.new(1, 1, 1)
		label.Font = Enum.Font.FredokaOne
		label.TextScaled = true
		local clip = best[i]
		local title = clip and (if clip.momentId then Moments[clip.momentId] and Moments[clip.momentId].title else clip.title)
		label.Text = if title then `▶ {title}\n{clip.clicks} Clicks` else "No clip yet"
		label.Parent = gui
		if title then
			local prompt = Instance.new("ProximityPrompt")
			prompt.ActionText = "Watch replay"
			prompt.MaxActivationDistance = 12
			prompt.Parent = screen
			prompt.Triggered:Connect(function(viewer)
				Net.get("Notice"):FireClient(viewer, "replay", clip)
			end)
		end
	end

	parkGarage(player, model, tier.garage)
	for id in data.properties do
		player:SetAttribute("Owns_" .. id, true)
	end
	-- play buttons on the shelves as the audience grows
	for i, award in { { 1000, "PlayButtonSilver" }, { 10000, "Furniture_PlayButton" }, { 100000, "PlayButtonDiamond" } } do
		local shelf = data.followers >= award[1] and find(model, "HomeShelf_" .. i)
		if shelf and not Props.place(award[2], shelf.CFrame, model) then
			part(model, Vector3.new(0.4, 3, 4), shelf.CFrame, Color3.fromRGB(255, 200, 40))
		end
	end

	local door = find(model, "HomeDoor")
	if door then
		sign(model, door, player)
	end
	rooms[player] = model
	return model
end

local function teleport(player: Player, cframe: CFrame)
	local character = player.Character
	if not character then
		return
	end
	pcall(player.RequestStreamAroundAsync, player, cframe.Position, 3)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.Sit = false
	end
	character:PivotTo(cframe)
end

local function enter(visitor: Player, owner: Player)
	local model = rooms[owner] or build(owner)
	if not model then
		return
	end
	inside[visitor] = owner
	if visitor ~= owner then
		local board = visitors[owner] or {}
		visitors[owner] = board
		table.insert(board, 1, visitor.DisplayName)
		board[6] = nil
	end
	local spot = model:FindFirstChild("HomeSpawn", true) :: BasePart?
	teleport(visitor, if spot then spot.CFrame + Vector3.new(0, 1, 0) else bases[owner] * CFrame.new(0, 3, 0))
end

local function placedCount(data: any): number
	return #data.home.layout
end

local function homePage(player: Player)
	local data = Data.get(player)
	local rows = {}
	if not data then
		return "Home", rows
	end
	local tier = byId(Config.Tiers, data.home.tier)
	table.insert(rows, {
		text = "🏠 " .. tier.title,
		sub = `❤️ {data.home.likes} likes · {placedCount(data)} items placed`,
		buttons = {
			{ label = "Go", color = "green", action = "goHome" },
			{ label = "Town", color = "grey", action = "leaveHome" },
		},
	})
	if visitors[player] then
		table.insert(rows, { text = "🪧 Visitor board", sub = table.concat(visitors[player], ", ") })
	end
	local owner = inside[player]
	if owner and owner ~= player then
		table.insert(rows, { text = "Visiting " .. owner.DisplayName, buttons = { { label = "❤️ Like", color = "red", action = "like" } } })
	end
	table.insert(rows, { text = "Invite friends", buttons = { { label = "Invite", color = "pink", action = "invite" } } })
	table.insert(rows, { text = "Decorate (stand inside your home)", buttons = {
		{ label = "Furniture", color = "purple", action = "openPage", arg = "furniture" },
	} })
	for _, entry in Config.Tiers do
		if entry.id ~= data.home.tier then
			local owned = data.home.owned[entry.id]
			table.insert(rows, {
				text = entry.title,
				sub = if owned then "Owned" else `{entry.cost} 🖱️, needs {entry.followers} Clout`,
				buttons = { { label = if owned then "Move in" else "Buy", color = "blue", action = "home", arg = entry.id } },
			})
		end
	end
	for _, other in Players:GetPlayers() do
		if other ~= player then
			table.insert(rows, { text = (if other:GetAttribute("Press") then "🎤 " else "🔒 ") .. "Visit " .. other.DisplayName, buttons = { { label = "Visit", color = "blue", action = "visit", arg = other.UserId } } })
		end
	end
	return "Home", rows
end

local function furniturePage(player: Player)
	local data = Data.get(player)
	local rows = { { text = "Edit what is in front of you", buttons = {
		{ label = "Rotate", color = "blue", action = "rotateFurniture" },
		{ label = "Pick up", color = "red", action = "pickUpFurniture" },
	} } }
	if not data then
		return "Furniture", rows
	end
	for _, pack in Config.Packs do
		table.insert(rows, {
			text = "📦 " .. pack.title,
			sub = `One of each. {pack.followers} Clout.`,
			buttons = { { label = tostring(pack.cost), color = if data.cash >= pack.cost and data.followers >= pack.followers then "gold" else "grey", action = "buyPack", arg = pack.id } },
		})
	end
	for _, item in Config.Furniture do
		local count = data.furniture[item.id] or 0
		if item.pack and count == 0 then
			continue -- set pieces come in their pack
		end
		table.insert(rows, {
			text = item.title,
			sub = `In storage: {count}`,
			buttons = {
				{ label = item.cost .. " 🖱️", color = "green", action = "buyFurniture", arg = item.id },
				{ label = "Place", color = if count > 0 then "purple" else "grey", action = "placeFurniture", arg = item.id },
			},
		})
	end
	return "Furniture", rows
end

-- floor position in the player's own room, a few studs ahead of them
local function aim(player: Player): (number?, number?, any)
	local data = Data.get(player)
	local character = player.Character
	local base = bases[player]
	if not data or not base or not character then
		return nil
	end
	local tier = byId(Config.Tiers, data.home.tier)
	local pivot = character:GetPivot()
	local ahead = pivot.Position + pivot.LookVector * 4
	local offset = base:PointToObjectSpace(ahead)
	local here = base:PointToObjectSpace(pivot.Position)
	if math.abs(here.X) > tier.width / 2 or math.abs(here.Z) > tier.depth / 2 or here.Y > 20 then
		return nil -- only from inside your own house
	end
	local x = math.clamp(math.floor(offset.X + 0.5), -tier.width / 2 + 2, tier.width / 2 - 2)
	local z = math.clamp(math.floor(offset.Z + 0.5), -tier.depth / 2 + 2, tier.depth / 2 - 2)
	return x, z, data
end

local function nearest(data: any, x: number, z: number): number?
	local best, bestDistance = nil, 6
	for index, placed in data.home.layout do
		local distance = math.sqrt((placed.x - x) ^ 2 + (placed.z - z) ^ 2)
		if distance < bestDistance then
			best, bestDistance = index, distance
		end
	end
	return best
end

--[[ Properties: bought at a career tier, each with a built-in PC, frames and garage. ]]

local function propertyBase(player: Player, property: any): (Model, CFrame)
	local origin = CFrame.new(AWAY + Vector3.new((plotOf[player] or 1) * 220, 0, 0))
	local model = Props.place("Interior_" .. property.id, origin, workspace)
	if not model then
		local stand = placeholder({ width = 40, depth = 32, screens = 2, garage = property.garage }, origin)
		marker(stand, "Desk_1", Vector3.new(6, 3, 3), origin * CFrame.new(10, 2, 8))
		local desk = part(stand, Vector3.new(6, 3, 3), origin * CFrame.new(10, 2.1, 8), Color3.fromRGB(70, 90, 140), "DeskTop")
		desk.CanCollide = true
		stand.Parent = workspace
		model = stand
	end
	local built = model :: Model
	built.Name = "Interior_" .. player.UserId
	built.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	local floor = find(built, "Floor")
	return built, if floor then floor.CFrame * CFrame.new(0, floor.Size.Y / 2, 0) else origin
end

local function leaveProperty(player: Player)
	local current = interiors[player]
	if current then
		interiors[player] = nil
		task.delay(0.5, current.model.Destroy, current.model)
	end
end

local function enterProperty(player: Player, property: any)
	leaveProperty(player)
	local model, base = propertyBase(player, property)
	interiors[player] = { id = property.id, model = model, base = base }
	inside[player] = nil
	local desk = find(model, "Desk_1")
	if desk then
		uploadPrompt(desk)
	end
	local data = Data.get(player) :: any
	for i, photo in data.frames do
		local frame = find(model, "Frame_" .. i)
		if frame then
			showPhoto(frame, "📸 " .. photo.title)
		end
	end
	parkGarage(player, model, property.garage)
	local spawn = find(model, "HomeSpawn")
	teleport(player, if spawn then spawn.CFrame + Vector3.new(0, 1, 0) else base * CFrame.new(0, 3, 0))
end

local function within(player: Player, base: CFrame?, width: number, depth: number): boolean
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not base or not root then
		return false
	end
	local at = base:PointToObjectSpace(root.Position)
	return math.abs(at.X) <= width / 2 + 1 and math.abs(at.Z) <= depth / 2 + 1 and at.Y > -2 and at.Y < 20
end

-- where the player can send clips from right now: desk multiplier and whether it is instant
function Homes.uploadDesk(player: Player): (number?, boolean)
	local data = Data.get(player)
	if not data then
		return nil, false
	end
	local own = EconomyMath.deskBonus(data.home.layout)
	local current = interiors[player]
	if current then
		local property = byId(Career.Properties, current.id)
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root and (root.Position - current.base.Position).Magnitude < 60 then
			return math.max(own, Career.Desks[property.desk] or 0), property.instant == true
		end
	end
	local tier = byId(Config.Tiers, data.home.tier)
	if own > 0 and within(player, bases[player], tier.width, tier.depth) then
		return own, false
	end
	return nil, false
end

local function has(data: any, id: string): boolean
	for _, placed in data.home.layout do
		if placed.id == id then
			return true
		end
	end
	return false
end

function Homes.hasDish(player: Player): boolean
	local data = Data.get(player)
	return data ~= nil and has(data, "SatelliteDish")
end

function Homes.hasLift(player: Player): boolean
	local data = Data.get(player)
	if not data then
		return false
	end
	local tier = byId(Config.Tiers, data.home.tier)
	return has(data, "TuningLift") and within(player, bases[player], tier.width + 20, tier.depth + 20)
end

local function frameSlots(data: any): number
	local slots = EconomyMath.frameSlots(data.home.layout)
	for _ in data.properties do
		slots += 2
	end
	return math.min(slots, Career.Frames.MaxSlots)
end

local function propertyPage(player: Player)
	local data = Data.get(player)
	local rows = {}
	if not data then
		return "Property", rows
	end
	local tier = EconomyMath.tier(data.followers)
	local slots = frameSlots(data)
	local due = EconomyMath.adRevenue(data.frames, slots, data.adSince, os.time())
	table.insert(rows, {
		text = `📰 Career tier {tier}/{Career.MaxTier}`,
		sub = if tier < Career.MaxTier then `Next tier at {EconomyMath.cloutForTier(tier + 1)} Clout` else "Top of the business",
	})
	table.insert(rows, {
		text = "💸 Ad Revenue",
		sub = `{due} Clicks waiting. {math.min(#data.frames, slots)}/{slots} frames filled.`,
		buttons = { { label = "Collect", color = if due > 0 then "green" else "grey", action = "collectAds" } },
	})
	table.insert(rows, {
		text = "🎤 Press conference",
		sub = if player:GetAttribute("Press") then "Open: rivals can tour and vote" else "Closed to visitors",
		buttons = { { label = if player:GetAttribute("Press") then "Close" else "Open", color = "purple", action = "press" } },
	})
	for _, property in Career.Properties do
		local owned = data.properties[property.id]
		table.insert(rows, {
			text = "🔑 " .. property.title,
			sub = if owned then `PC +{math.floor(Career.Desks[property.desk] * 100)}% · garage for {property.garage}`
				else `Tier {property.tier} · {property.cost} Clicks · garage for {property.garage}`,
			buttons = if owned then {
				{ label = "Go", color = "green", action = "goProperty", arg = property.id },
				{ label = "Route", color = "blue", action = "route", arg = property.id },
			} else {
				{ label = "Buy", color = if tier >= property.tier and data.cash >= property.cost then "green" else "grey", action = "buyProperty", arg = property.id },
				{ label = "Route", color = "blue", action = "route", arg = property.id },
			},
		})
	end
	return "Property", rows
end

local function startProperties()
	Pages.page("property", propertyPage)
	Pages.action("buyProperty", function(player, id)
		local data = Data.get(player)
		local property = byId(Career.Properties, id)
		if not data or not property or data.properties[property.id] then
			return nil
		end
		if EconomyMath.tier(data.followers) < property.tier then
			return `Unlocks at tier {property.tier}.`
		end
		if not Stats.add(player, "cash", -property.cost, "property_" .. property.id) then
			return "Not enough Clicks."
		end
		data.properties[property.id] = true
		player:SetAttribute("Owns_" .. property.id, true)
		return `🔑 {property.title} is yours!`, "property"
	end)
	game:GetService("ProximityPromptService").PromptTriggered:Connect(function(prompt, player)
		if prompt.Name == "PropertyPrompt" then
			Pages.open(player, "property")
		end
	end)
	Pages.action("goProperty", function(player, id)
		local data = Data.get(player)
		local property = byId(Career.Properties, id)
		if not data or not property or not data.properties[property.id] then
			return nil
		end
		enterProperty(player, property)
		return "Home at the " .. property.title
	end)
	Pages.action("route", function(player, id)
		local cf = type(id) == "string" and World.properties[id]
		if cf then
			Net.get("Notice"):FireClient(player, "waypoint", cf.Position)
		end
		return nil
	end)
	Pages.action("press", function(player)
		local open = not player:GetAttribute("Press")
		player:SetAttribute("Press", open or nil)
		if open then
			Net.get("Notice"):FireAllClients("news", `🎤 {player.DisplayName} is holding a press conference. Visit and vote!`)
		end
		return nil, "property"
	end)
	Pages.action("collectAds", function(player)
		local data = Data.get(player)
		if not data then
			return nil
		end
		local due = EconomyMath.adRevenue(data.frames, frameSlots(data), data.adSince, os.time())
		if due <= 0 then
			return "Nothing yet. Frame some clips and come back."
		end
		data.adSince = os.time()
		Stats.add(player, "cash", due, "ad_revenue")
		return `💸 +{due} Clicks of Ad Revenue`, "property"
	end)
	Pages.action("frame", function(player, index)
		local data = Data.get(player)
		local clip = data and type(index) == "number" and data.bestClips[index]
		if not data or not clip then
			return nil
		end
		local slots = frameSlots(data)
		if slots == 0 then
			return "Put a picture frame in your house first."
		end
		for _, photo in data.frames do
			if photo.at == clip.at then
				return "Already on the wall."
			end
		end
		-- revenue so far is paid out before the wall changes
		local due = EconomyMath.adRevenue(data.frames, slots, data.adSince, os.time())
		if due > 0 then
			Stats.add(player, "cash", due, "ad_revenue")
		end
		data.adSince = os.time()
		local moment = clip.momentId and Moments[clip.momentId]
		table.insert(data.frames, 1, {
			at = clip.at, title = if moment then moment.title else clip.title or "Clip",
			clicks = clip.clicks, rarity = if moment then moment.rarity else "Scene",
		})
		while #data.frames > slots do
			table.remove(data.frames)
		end
		Homes.refresh(player)
		return "📸 Framed!"
	end)
	Pages.action("buyPack", function(player, id)
		local data = Data.get(player)
		local pack = byId(Config.Packs, id)
		if not data or not pack then
			return nil
		end
		if data.followers < pack.followers then
			return `You need {pack.followers} Clout.`
		end
		if not Stats.add(player, "cash", -pack.cost, "pack_" .. pack.id) then
			return "Not enough Clicks."
		end
		for _, item in Config.Furniture do
			if item.pack == pack.id then
				data.furniture[item.id] = (data.furniture[item.id] or 0) + 1
			end
		end
		return `📦 {pack.title} is in storage.`, "furniture"
	end)
	-- the drone pad sends a recon drone over the city now and then
	task.spawn(function()
		while true do
			task.wait(Career.DronePingSeconds)
			local best
			local active = ReplicatedStorage:FindFirstChild("ActiveMoments")
			for _, node in active and active:GetChildren() or {} do
				local moment = Moments[node:GetAttribute("MomentId")]
				if moment and (moment.rarity == "Rare" or moment.rarity == "Legendary") then
					best = { moment = moment, at = node:GetAttribute("Origin") }
				end
			end
			for _, player in Players:GetPlayers() do
				local data = Data.get(player)
				if best and data and has(data, "DronePad") then
					Net.get("Notice"):FireClient(player, "waypoint", best.at.Position)
					Pages.toast(player, `🛸 Your recon drone spotted {best.moment.title}!`)
				end
			end
		end
	end)
end

function Homes.start()
	-- the Ad Manager pass collects for you
	task.spawn(function()
		while task.wait(60) do
			for _, player in Players:GetPlayers() do
				local data = player:GetAttribute("Pass_AutoAds") and Data.get(player)
				if data then
					local due = EconomyMath.adRevenue(data.frames, frameSlots(data), data.adSince, os.time())
					if due > 0 then
						data.adSince = os.time()
						Stats.add(player, "cash", due, "ad_revenue")
					end
				end
			end
		end
	end)
	startProperties()
	Pages.page("home", homePage)
	Pages.page("furniture", furniturePage)
	Pages.action("openPage", function(_, page)
		return nil, if page == "furniture" then "furniture" else nil
	end)
	Pages.action("goHome", function(player)
		enter(player, player)
		return nil
	end)
	Pages.action("leaveHome", function(player)
		local current = interiors[player]
		if current then
			local door = World.properties[current.id]
			leaveProperty(player)
			teleport(player, door * CFrame.new(0, 4, 8))
		elseif inside[player] then
			inside[player] = nil
			teleport(player, World.spawn + Vector3.new(0, 4, 0))
		end
		return nil
	end)
	Pages.action("visit", function(player, userId)
		local owner = type(userId) == "number" and Players:GetPlayerByUserId(userId)
		if not owner then
			return "They left."
		end
		if owner ~= player and not owner:GetAttribute("Press") then
			return "Their doors are closed. Ask them to hold a press conference."
		end
		enter(player, owner)
		return "Visiting " .. owner.DisplayName, "home"
	end)
	Pages.action("like", function(player)
		local owner = inside[player]
		local data = owner and Data.get(owner)
		if not data or owner == player then
			return nil
		end
		local key = player.UserId .. "_" .. owner.UserId
		if liked[key] then
			return "Already liked."
		end
		liked[key] = true
		data.home.likes += 1
		Stats.add(owner :: Player, "followers", Career.Feed.CloutPerLike, "press_vote")
		Pages.toast(owner, `❤️ {player.DisplayName} liked your home.`)
		return "Liked!"
	end)
	Pages.action("home", function(player, id)
		local data = Data.get(player)
		local tier = byId(Config.Tiers, id)
		if not data or not tier then
			return nil
		end
		if not data.home.owned[tier.id] then
			if data.followers < tier.followers then
				return `You need {tier.followers} Clout.`
			end
			if not Stats.add(player, "cash", -tier.cost, "home_" .. tier.id) then
				return "Not enough Clicks."
			end
			data.home.owned[tier.id] = true
		end
		data.home.tier = tier.id
		-- pull furniture that would end up outside a smaller room back into storage
		for i = #data.home.layout, 1, -1 do
			local placed = data.home.layout[i]
			if math.abs(placed.x) > tier.width / 2 - 2 or math.abs(placed.z) > tier.depth / 2 - 2 or i > tier.slots then
				data.furniture[placed.id] = (data.furniture[placed.id] or 0) + 1
				table.remove(data.home.layout, i)
			end
		end
		build(player)
		enter(player, player)
		return "Welcome to your " .. tier.title, "home"
	end)
	Pages.action("buyFurniture", function(player, id)
		local data = Data.get(player)
		local item = byId(Config.Furniture, id)
		if not data or not item then
			return nil
		end
		if data.followers < (item.followers or 0) then
			return `You need {item.followers} Clout.`
		end
		if not Stats.add(player, "cash", -item.cost, "furniture_" .. item.id) then
			return "Not enough Clicks."
		end
		data.furniture[item.id] = (data.furniture[item.id] or 0) + 1
		return nil, "furniture"
	end)
	Pages.action("placeFurniture", function(player, id)
		local x, z, data = aim(player)
		if not x then
			return "Go inside your home first."
		end
		local tier = byId(Config.Tiers, data.home.tier)
		local slots_ = tier.slots * (if player:GetAttribute("Pass_VIP") then 2 else 1)
		if type(id) ~= "string" or (data.furniture[id] or 0) < 1 then
			return "Buy one first."
		end
		if #data.home.layout >= slots_ then
			return "This home is full."
		end
		data.furniture[id] -= 1
		table.insert(data.home.layout, { id = id, x = x, z = z, r = 0 })
		build(player)
		return nil, "furniture"
	end)
	Pages.action("rotateFurniture", function(player)
		local x, z, data = aim(player)
		local index = x and nearest(data, x, z)
		if index then
			data.home.layout[index].r = (data.home.layout[index].r + 45) % 360
			build(player)
		end
		return nil
	end)
	Pages.action("pickUpFurniture", function(player)
		local x, z, data = aim(player)
		local index = x and nearest(data, x, z)
		if index then
			local placed = table.remove(data.home.layout, index)
			data.furniture[placed.id] = (data.furniture[placed.id] or 0) + 1
			build(player)
			return nil, "furniture"
		end
		return "Nothing in front of you."
	end)

	Data.loaded:Connect(function(player)
		build(player)
	end)
	for index = 1, #World.homePlots do
		showForSale(index)
	end

	-- door prompts in the city
	game:GetService("ProximityPromptService").PromptTriggered:Connect(function(prompt, player)
		if prompt.Name == "HomePrompt" then
			Pages.open(player, "home")
		end
	end)
end

-- new clips and followers show up on the screens and shelves
function Homes.refresh(player: Player)
	if rooms[player] then
		build(player)
	end
end

function Homes.remove(player: Player)
	leaveProperty(player)
	if rooms[player] then
		rooms[player]:Destroy()
		rooms[player] = nil
	end
	bases[player] = nil
	inside[player] = nil
	visitors[player] = nil
	for visitor, owner in inside do
		if owner == player then
			inside[visitor] = nil
		end
	end
	local index = plotOf[player]
	plotOf[player] = nil
	if index then
		plots[index] = nil
		showForSale(index)
	end
end

return Homes

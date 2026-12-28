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

local Data = require(script.Parent.Data)
local Stats = require(script.Parent.Stats)
local Pages = require(script.Parent.Pages)
local World = require(script.Parent.World)
local Props = require(script.Parent.Props)

local Homes = {}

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
	p.TopSurface = Enum.SurfaceType.Studs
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
	local w, d = tier.width, tier.depth

	for _, placed in data.home.layout do
		local item = byId(Config.Furniture, placed.id)
		if item then
			local size = Vector3.new(item.size[1], item.size[2], item.size[3])
			-- saved spots from an older, bigger room are pulled inside this one
			local x = math.clamp(placed.x, -w / 2 + 2, w / 2 - 2)
			local z = math.clamp(placed.z, -d / 2 + 2, d / 2 - 2)
			local cf = base * CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(placed.r), 0)
			if not Props.place("Furniture_" .. item.id, cf, model) then
				local furniture = part(model, size, cf * CFrame.new(0, size.Y / 2, 0), Color3.fromRGB(item.color[1], item.color[2], item.color[3]))
				furniture.Name = item.id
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
		label.Text = if title then `▶ {title}\n{clip.clicks} clicks` else "No clip yet"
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

	-- garage: the vehicles you own, parked out front
	local shown = 0
	for _, id in { "Skateboard", "Scooter", "Car", "NewsVan", "Drone" } do
		local spot = data.owned[id] and shown < tier.garage and find(model, "Garage_" .. (shown + 1))
		if spot then
			local ground = spot.CFrame * CFrame.new(0, -spot.Size.Y / 2, 0)
			local parked = Props.place("Vehicle_" .. id, ground, model)
			if parked then
				-- display only: hundreds of small parts that nothing should bump into or raycast
				for _, piece in parked:GetDescendants() do
					if piece:IsA("BasePart") then
						piece.CanCollide, piece.CanQuery, piece.CanTouch = false, false, false
					end
				end
			else
				part(model, Vector3.new(4, 1.5, 6), ground * CFrame.new(0, 0.75, 0), Color3.fromHSV(shown / 6, 0.6, 0.9), id)
			end
			shown += 1
		end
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
				sub = if owned then "Owned" else `{entry.cost} 💵, needs {entry.followers} followers`,
				buttons = { { label = if owned then "Move in" else "Buy", color = "blue", action = "home", arg = entry.id } },
			})
		end
	end
	for _, other in Players:GetPlayers() do
		if other ~= player then
			table.insert(rows, { text = "Visit " .. other.DisplayName, buttons = { { label = "Visit", color = "blue", action = "visit", arg = other.UserId } } })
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
	for _, item in Config.Furniture do
		local count = data.furniture[item.id] or 0
		table.insert(rows, {
			text = item.title,
			sub = `In storage: {count}`,
			buttons = {
				{ label = item.cost .. " 💵", color = "green", action = "buyFurniture", arg = item.id },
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

function Homes.start()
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
		if inside[player] then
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
				return `You need {tier.followers} followers.`
			end
			if not Stats.add(player, "cash", -tier.cost, "home_" .. tier.id) then
				return "Not enough cash."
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
			return `You need {item.followers} followers.`
		end
		if not Stats.add(player, "cash", -item.cost, "furniture_" .. item.id) then
			return "Not enough cash."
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

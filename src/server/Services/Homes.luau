-- Homes: five tiers, free furniture placement (saved), screens with best clips, garage, visits and likes.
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

local ORIGIN = Vector3.new(6000, 500, 0)

local rooms: { [Player]: Model } = {}
local slots: { [number]: Player } = {}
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

local function slotOf(player: Player): number
	for index, owner in slots do
		if owner == player then
			return index
		end
	end
	local index = 1
	while slots[index] do
		index += 1
	end
	slots[index] = player
	return index
end

local function part(parent: Instance, size: Vector3, cframe: CFrame, color: Color3): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.Size = size
	p.CFrame = cframe
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Studs
	p.Parent = parent
	return p
end

local function centre(player: Player): CFrame
	return CFrame.new(ORIGIN + Vector3.new((slotOf(player) - 1) * 300, 0, 0))
end

local function build(player: Player): Model?
	local data = Data.get(player)
	if not data then
		return nil
	end
	if rooms[player] then
		rooms[player]:Destroy()
	end
	local tier = byId(Config.Tiers, data.home.tier) or Config.Tiers[1]
	local model = Instance.new("Model")
	model.Name = "Home_" .. player.UserId
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	local base = centre(player)
	local w, d = tier.width, tier.depth
	local wall = Color3.fromRGB(250, 232, 205)
	part(model, Vector3.new(w, 1, d), base * CFrame.new(0, -0.5, 0), Color3.fromRGB(176, 128, 92))
	part(model, Vector3.new(w, 14, 1), base * CFrame.new(0, 7, -d / 2), wall)
	part(model, Vector3.new(w, 14, 1), base * CFrame.new(0, 7, d / 2), wall).Transparency = 0.7
	part(model, Vector3.new(1, 14, d), base * CFrame.new(-w / 2, 7, 0), wall)
	part(model, Vector3.new(1, 14, d), base * CFrame.new(w / 2, 7, 0), wall)

	for _, placed in data.home.layout do
		local item = byId(Config.Furniture, placed.id)
		if item then
			local size = Vector3.new(item.size[1], item.size[2], item.size[3])
			local cf = base * CFrame.new(placed.x, size.Y / 2, placed.z) * CFrame.Angles(0, math.rad(placed.r), 0)
			if not Props.place("Furniture_" .. item.id, cf * CFrame.new(0, -size.Y / 2, 0), model) then
				local furniture = part(model, size, cf, Color3.fromRGB(item.color[1], item.color[2], item.color[3]))
				furniture.Name = item.id
			end
		end
	end

	-- wall of screens replaying the best clips
	local best = table.clone(data.bestClips)
	for i = 1, tier.screens do
		local x = -w / 2 + w * i / (tier.screens + 1)
		local screen = part(model, Vector3.new(math.min(10, w / (tier.screens + 1) - 1), 6, 0.4), base * CFrame.new(x, 8, -d / 2 + 0.8), Color3.fromRGB(20, 26, 42))
		local gui = Instance.new("SurfaceGui")
		gui.Face = Enum.NormalId.Back
		gui.Parent = screen
		local label = Instance.new("TextLabel")
		label.Size = UDim2.fromScale(1, 1)
		label.BackgroundColor3 = Color3.fromRGB(20, 26, 42)
		label.TextColor3 = Color3.new(1, 1, 1)
		label.Font = Enum.Font.FredokaOne
		label.TextScaled = true
		local clip = best[i]
		label.Text = if clip and Moments[clip.momentId] then `▶ {Moments[clip.momentId].title}\n{clip.clicks} clicks` else "No clip yet"
		label.Parent = gui
		if clip then
			local prompt = Instance.new("ProximityPrompt")
			prompt.ActionText = "Watch replay"
			prompt.MaxActivationDistance = 12
			prompt.Parent = screen
			prompt.Triggered:Connect(function(viewer)
				Net.get("Notice"):FireClient(viewer, "replay", clip)
			end)
		end
	end

	-- garage: a parked block per owned vehicle
	local shown = 0
	for _, id in { "Skateboard", "Scooter", "Car", "NewsVan", "Drone" } do
		if data.owned[id] and shown < tier.garage then
			local parked = part(model, Vector3.new(4, 1.5, 6), base * CFrame.new(-w / 2 + 4 + shown * 6, 0.75, d / 2 - 4), Color3.fromHSV(shown / 6, 0.6, 0.9))
			parked.Name = id
			shown += 1
		end
	end
	-- play buttons on the back wall as the audience grows
	for i, award in { { 1000, "PlayButtonSilver" }, { 10000, "Furniture_PlayButton" }, { 100000, "PlayButtonDiamond" } } do
		if data.followers >= award[1] then
			local cf = base * CFrame.new(-w / 2 + 1 + i * 5, 10, -d / 2 + 1.2)
			if not Props.place(award[2], cf, model) then
				part(model, Vector3.new(4, 3, 0.4), cf, Color3.fromRGB(255, 200, 40))
			end
		end
	end

	model.Parent = workspace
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
	if not build(owner) then
		return
	end
	inside[visitor] = owner
	if visitor ~= owner then
		local board = visitors[owner] or {}
		visitors[owner] = board
		table.insert(board, 1, visitor.DisplayName)
		board[6] = nil
	end
	teleport(visitor, centre(owner) * CFrame.new(0, 3, 4))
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
			{ label = "Leave", color = "grey", action = "leaveHome" },
		},
	})
	if visitors[player] then
		table.insert(rows, { text = "🪧 Visitor board", sub = table.concat(visitors[player], ", ") })
	end
	local owner = inside[player]
	if owner and owner ~= player then
		table.insert(rows, { text = "Visiting " .. owner.DisplayName, buttons = { { label = "❤️ Like", color = "red", action = "like" } } })
	end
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
	if not data or inside[player] ~= player or not character then
		return nil
	end
	local tier = byId(Config.Tiers, data.home.tier)
	local pivot = character:GetPivot()
	local ahead = pivot.Position + pivot.LookVector * 4
	local offset = centre(player):PointToObjectSpace(ahead)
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
			teleport(player, World.homeDoor * CFrame.new(0, 4, 10))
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

	-- door prompts in the city
	game:GetService("ProximityPromptService").PromptTriggered:Connect(function(prompt, player)
		if prompt.Name == "HomePrompt" then
			Pages.open(player, "home")
		end
	end)
end

function Homes.remove(player: Player)
	if rooms[player] then
		rooms[player]:Destroy()
		rooms[player] = nil
	end
	inside[player] = nil
	visitors[player] = nil
	for visitor, owner in inside do
		if owner == player then
			inside[visitor] = nil
			task.spawn(teleport, visitor, World.homeDoor * CFrame.new(0, 4, 10))
		end
	end
	for index, owner in slots do
		if owner == player then
			slots[index] = nil
		end
	end
end

return Homes

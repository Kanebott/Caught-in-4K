--[[
Pets (eggs, team, levels, fusion), the completion index and rebirth. The server owns
every roll and every number; the client only asks with an id and draws the answer.
Pets are inventory items, so trading them needs no second system.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Pets)
local GameConfig = require(ReplicatedStorage.Shared.Config.Game)
local Progression = require(ReplicatedStorage.Shared.Config.Progression)
local World = require(ReplicatedStorage.Shared.Config.World)
local PetMath = require(ReplicatedStorage.Shared.Logic.Pets)
local ProgressMath = require(ReplicatedStorage.Shared.Logic.Progression)
local Net = require(ReplicatedStorage.Shared.Net)

local Data = require(script.Parent.Data)
local Stats = require(script.Parent.Stats)
local Pages = require(script.Parent.Pages)
local Inventory = require(script.Parent.Inventory)
local Map = require(script.Parent.World)

local Collection = {}

local random = Random.new()
local busy: { [Player]: boolean } = {}
local auto: { [Player]: string? } = {}

local function has(player: Player, pass: string): boolean
	return player:GetAttribute("Pass_" .. pass) == true
end

function Collection.slots(player: Player): number
	return Config.EquipSlots + (if has(player, "PetSlots") then 3 else 0)
end

function Collection.capacity(player: Player): number
	return Config.Storage + (if has(player, "PetStorage") then 150 else 0)
end

local function owned(data: any): number
	local n = 0
	for _, item in data.items do
		if item.pet then
			n += 1
		end
	end
	return n
end

-- everything that multiplies the Clicks of an upload
function Collection.clickMultiplier(player: Player): number
	local data = Data.get(player)
	if not data then
		return 1
	end
	local team = PetMath.team(data.items, data.equipped)
	return team * ProgressMath.rebirthMultiplier(data.rebirths) * (1 + ProgressMath.indexBoost(data))
		* (if has(player, "DoubleClicks") then 2 else 1)
end

local function walk(player: Player)
	local data = Data.get(player)
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if data and humanoid then
		local _, speed = PetMath.team(data.items, data.equipped)
		humanoid.WalkSpeed = GameConfig.Player.WalkSpeed * (1 + speed)
	end
end

local function discover(data: any, petId: string, variant: number)
	data.discovered[petId .. ":" .. variant] = true
end

local function give(data: any, petId: string, variant: number, options: any?): string
	local pet = Config.ById[petId]
	local item = { pet = petId, variant = variant, level = 1 }
	local uid = Inventory.grant(data, "Pet_" .. petId, PetMath.title(item), options)
	local stored = data.items[uid]
	stored.pet, stored.variant, stored.level = pet.id, variant, 1
	discover(data, petId, variant)
	return uid
end

-- the client's picture of the collection; also tidies the team
function Collection.push(player: Player)
	local data = Data.get(player)
	if not data then
		return
	end
	-- traded or fused pets leave the team
	for index = #data.equipped, 1, -1 do
		local item = data.items[data.equipped[index]]
		if not item or index > Collection.slots(player) then
			table.remove(data.equipped, index)
		end
	end
	for _, number in ProgressMath.due(data) do
		local milestone = Progression.Index[number]
		data.indexClaimed[tostring(number)] = true
		if milestone.pet then
			give(data, milestone.pet, 2, { bound = true })
		end
		Pages.toast(player, `📖 Index milestone {milestone.need}: +{math.floor(milestone.boost * 100)}% Clicks forever`)
	end

	local pets, vouchers, follow = {}, {}, {}
	for uid, item in data.items do
		if item.pet then
			discover(data, item.pet, item.variant)
			table.insert(pets, {
				uid = uid, pet = item.pet, variant = item.variant, level = item.level, serial = item.serial,
				bound = item.bound, held = item.holdUntil > os.time(),
			})
		else
			local key = string.match(item.id, "^Voucher_(%a+)$")
			if key then
				vouchers[key] = (vouchers[key] or 0) + 1
			end
		end
	end
	for _, uid in data.equipped do
		local item = data.items[uid]
		table.insert(follow, item.pet .. ":" .. item.variant)
	end
	player:SetAttribute("Pets", table.concat(follow, ","))
	player:SetAttribute("Rebirths", data.rebirths)
	walk(player)
	Net.get("Collection"):FireClient(player, {
		pets = pets,
		equipped = data.equipped,
		slots = Collection.slots(player),
		capacity = Collection.capacity(player),
		discovered = data.discovered,
		moments = data.index,
		discoveries = ProgressMath.discoveries(data),
		claimed = data.indexClaimed,
		rebirths = data.rebirths,
		rebirthCost = ProgressMath.rebirthCost(data.rebirths),
		multiplier = Collection.clickMultiplier(player),
		vouchers = vouchers,
		auto = auto[player],
	})
end

local function eggById(id: any): any?
	for _, egg in Config.Eggs do
		if egg.id == id then
			return egg
		end
	end
	return nil
end

-- returns a message when nothing could be hatched
local function hatch(player: Player, egg: any): string?
	local data = Data.get(player)
	if not data then
		return "Still loading."
	end
	if not PetMath.available(egg, os.time()) then
		return "That egg is not on sale right now."
	end
	if data.rebirths < egg.rebirths then
		return `{egg.title} needs {egg.rebirths} rebirths.`
	end
	local amount = if has(player, "TripleHatch") then 3 else 1
	amount = math.min(amount, Collection.capacity(player) - owned(data), math.floor(data.cash / egg.cost))
	if owned(data) >= Collection.capacity(player) then
		return "Your pet storage is full. Fuse or release some pets."
	end
	if amount < 1 or not Stats.add(player, "cash", -egg.cost * amount, "egg_" .. egg.id) then
		return `You need {egg.cost} Clicks.`
	end
	busy[player] = true
	local results = {}
	for _ = 1, amount do
		local luck = (if has(player, "Lucky") then 2 else 1) * (1 + (player:GetAttribute("FriendLuck") or 0) / 100)
		local petId = PetMath.roll(egg, random:NextNumber(), luck)
		local options = nil
		if egg.event then
			options = { serial = Inventory.serial("Pet_" .. petId) } -- yields
		end
		if Data.get(player) ~= data then
			break -- left while we were asking for a serial number
		end
		local new = not data.discovered[petId .. ":1"]
		local uid = give(data, petId, 1, options)
		data.items[uid].event = egg.event and egg.id
		table.insert(results, { pet = petId, variant = 1, serial = data.items[uid].serial, new = new })
	end
	busy[player] = nil
	if Data.get(player) == data then
		Net.get("Notice"):FireClient(player, "hatched", { egg = egg.id, pets = results })
		Stats.event(player, "Hatch_" .. egg.id, #results)
		Collection.push(player)
	end
	return nil
end

local function petOf(player: Player, uid: any): (any, any)
	local data = Data.get(player)
	local item = data and type(uid) == "string" and data.items[uid]
	if not item or not item.pet then
		return nil, nil
	end
	return data, item
end

local function actions()
	Pages.action("hatch", function(player, id)
		local egg = eggById(id)
		if not egg or busy[player] then
			return nil
		end
		return hatch(player, egg)
	end)
	Pages.action("autoHatch", function(player, id)
		if not has(player, "AutoHatch") then
			return "Auto Hatch is a gamepass."
		end
		local egg = eggById(id)
		auto[player] = if egg and auto[player] ~= egg.id then egg.id else nil
		Collection.push(player)
		return nil
	end)
	Pages.action("petEquip", function(player, uid)
		local data = petOf(player, uid)
		if not data or table.find(data.equipped, uid) then
			return nil
		end
		if #data.equipped >= Collection.slots(player) then
			return "Your team is full. Unequip a pet first."
		end
		table.insert(data.equipped, uid)
		Collection.push(player)
		return nil
	end)
	Pages.action("petUnequip", function(player, uid)
		local data = petOf(player, uid)
		local index = data and table.find(data.equipped, uid)
		if index then
			table.remove(data.equipped, index)
			Collection.push(player)
		end
		return nil
	end)
	Pages.action("petBest", function(player)
		local data = Data.get(player)
		if not data then
			return nil
		end
		local all = {}
		for uid, item in data.items do
			if item.pet then
				table.insert(all, { uid = uid, power = PetMath.stats(item) })
			end
		end
		table.sort(all, function(a, b)
			return a.power > b.power
		end)
		data.equipped = {}
		for index = 1, math.min(#all, Collection.slots(player)) do
			table.insert(data.equipped, all[index].uid)
		end
		Collection.push(player)
		return nil
	end)
	Pages.action("petUpgrade", function(player, uid)
		local data, item = petOf(player, uid)
		if not data then
			return nil
		end
		if item.level >= Config.MaxLevel then
			return "Already at the top level."
		end
		local cost = PetMath.levelCost(item)
		if not Stats.add(player, "cash", -cost, "pet_level") then
			return `You need {cost} Clicks.`
		end
		item.level += 1
		Net.get("Notice"):FireClient(player, "levelled")
		Collection.push(player)
		return nil
	end)
	-- the chosen pet and two more of the same kind become one of the next variant
	Pages.action("petFuse", function(player, uid)
		local data, item = petOf(player, uid)
		if not data then
			return nil
		end
		if item.variant >= #Config.Variants then
			return "This pet is already Shiny."
		end
		local use = { uid }
		for other, extra in data.items do
			if #use < Config.FuseCount and other ~= uid and extra.pet == item.pet and extra.variant == item.variant
				and not extra.serial and not extra.bound and not table.find(data.equipped, other) then
				table.insert(use, other)
			end
		end
		if #use < Config.FuseCount then
			return `You need {Config.FuseCount} {PetMath.title(item)}s. Equipped, limited and reward pets are never used up.`
		end
		if item.serial then
			return "Limited pets cannot be fused."
		end
		local level, bound, hold = 1, false, 0
		for _, used in use do
			local old = data.items[used]
			level = math.max(level, old.level)
			bound = bound or old.bound == true
			hold = math.max(hold, old.holdUntil)
			data.items[used] = nil
			local index = table.find(data.equipped, used)
			if index then
				table.remove(data.equipped, index)
			end
		end
		local made = give(data, item.pet, item.variant + 1, { bound = bound })
		data.items[made].level = level
		data.items[made].holdUntil = hold
		Net.get("Notice"):FireClient(player, "fused", { pet = item.pet, variant = item.variant + 1, from = item.variant })
		Collection.push(player)
		return nil
	end)
	Pages.action("petRelease", function(player, uid)
		local data, item = petOf(player, uid)
		if not data then
			return nil
		end
		if table.find(data.equipped, uid) or item.serial or item.variant > 1 then
			return "Equipped, limited and fused pets cannot be released."
		end
		data.items[uid] = nil
		Collection.push(player)
		return nil
	end)
	Pages.action("rebirth", function(player)
		local data = Data.get(player)
		if not data then
			return nil
		end
		if data.rebirths >= Progression.Rebirth.Max then
			return "You are at the highest rebirth."
		end
		local cost = ProgressMath.rebirthCost(data.rebirths)
		if data.cash < cost then
			return `A rebirth needs {cost} Clicks.`
		end
		data.rebirths += 1
		Stats.add(player, "cash", -data.cash, "rebirth")
		Stats.add(player, "followers", -data.followers, "rebirth")
		Stats.event(player, "Rebirth", data.rebirths)
		Net.get("Notice"):FireClient(player, "rebirthed", data.rebirths)
		Collection.push(player)
		return `🔄 Rebirth {data.rebirths}! Clicks now x{string.format("%.2f", ProgressMath.rebirthMultiplier(data.rebirths))}`
	end)
	Pages.action("collection", function(player)
		Collection.push(player)
		return nil
	end)
end

-- visiting a district for the first time adds to the index
local function explore()
	while task.wait(3) do
		for _, player in Players:GetPlayers() do
			local data = Data.get(player)
			local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if data and root then
				for name, district in World.Districts do
					local p = root.Position
					if not data.zones[name] and math.abs(p.X - district.x) < district.w / 2 and math.abs(p.Z - district.z) < district.d / 2 then
						data.zones[name] = true
						Collection.push(player)
					end
				end
			end
		end
	end
end

local function autoLoop()
	while task.wait(1.5) do
		for player, id in auto do
			local egg = eggById(id)
			if egg and not busy[player] then
				task.spawn(function()
					local problem = hatch(player, egg)
					if problem then
						auto[player] = nil
						Pages.toast(player, problem)
						Collection.push(player)
					end
				end)
			end
		end
	end
end

-- 1 % better hatch odds for every friend in the server
local function friendLuck()
	for _, player in Players:GetPlayers() do
		task.spawn(function()
			local luck = 0
			for _, other in Players:GetPlayers() do
				if other ~= player then
					local ok, friends = pcall(player.IsFriendsWithAsync, player, other.UserId)
					if ok and friends then
						luck += 1
					end
				end
			end
			player:SetAttribute("FriendLuck", luck)
		end)
	end
end

local opens: { [ProximityPrompt]: { string } } = {}

-- an egg or the fusion machine you can walk up to
local function stand(modelName: string, at: CFrame, title: string, color: Color3, kind: string)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local models = assets and assets:FindFirstChild("Models")
	local template = models and models:FindFirstChild(modelName)
	local model: Instance
	if template and template:IsA("Model") then
		model = template:Clone()
		for _, part in model:GetDescendants() do
			if part:IsA("BasePart") then
				part.Anchored = true
			end
		end
		(model :: Model):PivotTo(at)
	else
		local part = Instance.new("Part")
		part.Anchored = true
		part.Shape = Enum.PartType.Ball
		part.Size = Vector3.one * 5
		part.Color = color
		part.Material = Enum.Material.Neon
		part.CFrame = at + Vector3.new(0, 3, 0)
		model = part
	end
	model.Name = modelName .. "_Stand"
	local anchor = Instance.new("Attachment")
	local base = if model:IsA("BasePart") then model else (model :: Model).PrimaryPart or model:FindFirstChildWhichIsA("BasePart", true)
	if not base then
		return
	end
	anchor.WorldPosition = base.Position
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = if kind == "fusion" then "Fuse pets" else "Hatch"
	prompt.ObjectText = title
	prompt.MaxActivationDistance = 16
	prompt.RequiresLineOfSight = false
	prompt.Parent = base
	opens[prompt] = { kind }
	model.Parent = workspace
end

local function stands()
	local beside = 0
	for _, egg in Config.Eggs do
		local at = Map.stands["Egg_" .. egg.id]
		if not at and egg.rebirths == 0 then
			at = Map.spawn * CFrame.new(-30 - beside * 10, 0, 8)
			beside += 1
		end
		if at then
			stand("Egg_" .. egg.id, at, egg.title, Color3.fromHSV(beside * 0.17 % 1, 0.6, 1), "egg")
		end
	end
	stand("FusionMachine", Map.stands.Fusion or Map.spawn * CFrame.new(30, 0, 8), "Fusion Machine", Color3.fromRGB(180, 90, 255), "fusion")
	game:GetService("ProximityPromptService").PromptTriggered:Connect(function(prompt, player)
		local open = opens[prompt]
		if open then
			Net.get("Notice"):FireClient(player, open[1])
		end
	end)
end

function Collection.start()
	actions()
	stands()
	Players.PlayerAdded:Connect(friendLuck)
	Players.PlayerRemoving:Connect(function()
		task.defer(friendLuck)
	end)
	Data.loaded:Connect(function(player)
		Collection.push(player)
	end)
	local function watch(player: Player)
		player.CharacterAdded:Connect(function(character)
			character:WaitForChild("Humanoid", 10)
			walk(player)
		end)
		player.AttributeChanged:Connect(function(name)
			if string.sub(name, 1, 5) == "Pass_" then
				Collection.push(player)
			end
		end)
	end
	Players.PlayerAdded:Connect(watch)
	for _, player in Players:GetPlayers() do
		watch(player)
	end
	task.spawn(explore)
	task.spawn(autoLoop)
end

function Collection.remove(player: Player)
	busy[player] = nil
	auto[player] = nil
end

return Collection

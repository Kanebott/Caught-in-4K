-- The shop for gear and vehicles, the mechanic (tuning and Press Editions), and spawning.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Gear = require(ReplicatedStorage.Shared.Config.Gear)
local Career = require(ReplicatedStorage.Shared.Config.Career)
local EconomyMath = require(ReplicatedStorage.Shared.Logic.Economy)

local Data = require(script.Parent.Data)
local Stats = require(script.Parent.Stats)
local Pages = require(script.Parent.Pages)
local Clips = require(script.Parent.Clips)
local Vehicles = require(script.Parent.Vehicles)
local Homes = require(script.Parent.Homes)
local World = require(script.Parent.World)

local Economy = {}

-- list, the profile field that holds the one in use (nil: all owned ones work), and the page it lives on
local shelves = {
	{ list = Gear.Cameras, slot = "camera", page = "gear" },
	{ list = Gear.Lenses, slot = "lens", page = "gear" },
	{ list = Career.Cards, slot = "card", page = "kit" },
	{ list = Career.Radars, slot = "radar", page = "kit" },
	{ list = Career.Uplinks, slot = "uplink", page = "kit" },
	{ list = Career.Attachments, slot = nil, page = "kit" },
	{ list = Gear.Vehicles, slot = "vehicle", page = "vehicles" },
}

local function find(id: any): (any, any)
	for _, shelf in shelves do
		for _, entry in shelf.list do
			if entry.id == id then
				return shelf, entry
			end
		end
	end
	return nil, nil
end

-- gear asks for Clout, career items for a tier: both are a Clout level
local function needed(entry: any): number
	return entry.followers or EconomyMath.cloutForTier(entry.tier or 1)
end

local function detail(entry: any): string
	if entry.speed then
		return "Top speed " .. entry.speed
	elseif entry.clips then
		return entry.clips .. " clips"
	elseif entry.lead then
		return if entry.lead > 0 then entry.lead .. " s early warning" else "Hear it with everyone else"
	elseif entry.seconds then
		return entry.seconds .. " s per upload"
	elseif entry.night then
		return if entry.night > 0 then `+{math.floor(entry.night * 100)}% after dark` else `+{math.floor(entry.always * 100)}% always`
	end
	return "Owned"
end

local function rows(player: Player, page: string): { any }
	local data = Data.get(player)
	local result = {}
	if not data then
		return result
	end
	for _, shelf in shelves do
		if shelf.page ~= page then
			continue
		end
		for _, entry in shelf.list do
			-- the free starting items count as owned
			local owned = data.owned[entry.id] or entry.cost == 0
			local buttons
			if shelf.slot == "vehicle" and owned then
				buttons = { { label = if entry.range then "Fly" else "Ride", color = "blue", action = "spawnVehicle", arg = entry.id } }
			elseif owned and shelf.slot then
				local equipped = data[shelf.slot] == entry.id
				buttons = { { label = if equipped then "In use" else "Use", color = if equipped then "grey" else "blue", action = "equip", arg = entry.id } }
			elseif owned then
				buttons = { { label = "Fitted", color = "grey" } }
			else
				local can = data.cash >= entry.cost and data.followers >= needed(entry)
				buttons = { { label = entry.cost .. " 🖱️", color = if can then "green" else "grey", action = "buy", arg = entry.id } }
			end
			table.insert(result, {
				text = entry.title,
				sub = if owned or data.followers >= needed(entry) then detail(entry) else `Tier {EconomyMath.tier(needed(entry))} · {needed(entry)} Clout`,
				buttons = buttons,
			})
		end
	end
	return result
end

local function vehicleEntry(id: any): any
	local shelf, entry = find(id)
	return if shelf and shelf.slot == "vehicle" and not entry.range then entry else nil
end

-- tuning needs a lift: the mechanic, or one of your own at home
local function atLift(player: Player): boolean
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root and (root.Position - World.mechanic.Position).Magnitude < 40 then
		return true
	end
	return Homes.hasLift(player)
end


local function tuningPage(player: Player)
	local data = Data.get(player)
	local result = {}
	if not data then
		return "Tuning", result
	end
	local entry = vehicleEntry(data.vehicle) or vehicleEntry("Skateboard")
	local levels = data.tuning[entry.id] or {}
	local prestige = data.prestige[entry.id] or 0
	local stats = EconomyMath.vehicle(entry.speed, levels, prestige)
	table.insert(result, {
		text = `🔧 {entry.title}{if prestige > 0 then " · Press Edition " .. prestige else ""}`,
		sub = `Top speed {math.floor(stats.speed)}. Ride another vehicle to tune that one.`,
	})
	for _, part in Career.Tuning.Order do
		local level = levels[part] or 0
		local maxed = level >= Career.Tuning.MaxLevel
		local cost = EconomyMath.tuneCost(part, level)
		table.insert(result, {
			text = `{part}  {level}/{Career.Tuning.MaxLevel}`,
			sub = Career.Tuning.Parts[part].text,
			buttons = { { label = if maxed then "MAX" else cost .. " 🖱️", color = if not maxed and data.cash >= cost then "green" else "grey", action = "tune", arg = part } },
		})
	end
	if EconomyMath.maxed(levels) and prestige < Career.Tuning.MaxPrestige then
		table.insert(result, {
			text = "📰 Press Edition",
			sub = "Reset the parts for a black and gold livery and +10% speed for good.",
			buttons = { { label = "Rebirth", color = "gold", action = "rebirth" } },
		})
	end
	return "Tuning", result
end

function Economy.start()
	Pages.page("gear", function(player)
		return "Cameras and lenses", rows(player, "gear")
	end)
	Pages.page("kit", function(player)
		return "Cards, scanners and uploads", rows(player, "kit")
	end)
	Pages.page("vehicles", function(player)
		local list = rows(player, "vehicles")
		table.insert(list, { text = "Put away", buttons = { { label = "Park", color = "red", action = "park" } } })
		return "Garage", list
	end)
	Pages.page("tuning", tuningPage)

	Pages.action("buy", function(player, id)
		local data = Data.get(player)
		local shelf, entry = find(id)
		if not data or not shelf or data.owned[entry.id] or entry.cost == 0 then
			return nil
		end
		if data.followers < needed(entry) then
			return `You need {needed(entry)} Clout.`
		end
		if not Stats.add(player, "cash", -entry.cost, "buy_" .. entry.id) then
			return "Not enough Clicks."
		end
		data.owned[entry.id] = true
		if shelf.slot and shelf.slot ~= "vehicle" then
			data[shelf.slot] = entry.id
		end
		Clips.send(player)
		return "Bought " .. entry.title .. "!", shelf.page
	end)

	Pages.action("equip", function(player, id)
		local data = Data.get(player)
		local shelf, entry = find(id)
		if not data or not shelf or not shelf.slot or (entry.cost > 0 and not data.owned[entry.id]) or Clips.isRecording(player) then
			return nil
		end
		data[shelf.slot] = entry.id
		Clips.send(player)
		return entry.title .. " in use.", shelf.page
	end)

	Pages.action("spawnVehicle", function(player, id)
		local data = Data.get(player)
		local shelf, entry = find(id)
		if not data or not shelf or shelf.slot ~= "vehicle" or (entry.cost > 0 and not data.owned[entry.id]) then
			return nil
		end
		data.vehicle = entry.id
		return Vehicles.spawn(player, entry)
	end)
	Pages.action("park", function(player)
		Vehicles.remove(player)
		return "Parked."
	end)

	Pages.action("tune", function(player, part)
		local data = Data.get(player)
		local entry = data and (vehicleEntry(data.vehicle) or vehicleEntry("Skateboard"))
		if not data or not entry or type(part) ~= "string" or not Career.Tuning.Parts[part] then
			return nil
		end
		if not atLift(player) then
			return "Go to the 🔧 Mechanic (or your own tuning lift) to work on it."
		end
		local levels = data.tuning[entry.id] or {}
		local level = levels[part] or 0
		if level >= Career.Tuning.MaxLevel then
			return "Already maxed."
		end
		if not Stats.add(player, "cash", -EconomyMath.tuneCost(part, level), "tune_" .. part) then
			return "Not enough Clicks."
		end
		levels[part] = level + 1
		data.tuning[entry.id] = levels
		Vehicles.remove(player) -- it comes back tuned
		return `{part} {level + 1}. Ride it to feel it.`, "tuning"
	end)
	Pages.action("rebirth", function(player)
		local data = Data.get(player)
		local entry = data and vehicleEntry(data.vehicle)
		if not data or not entry or not atLift(player) then
			return "Go to the 🔧 Mechanic for that."
		end
		local prestige = data.prestige[entry.id] or 0
		if not EconomyMath.maxed(data.tuning[entry.id] or {}) or prestige >= Career.Tuning.MaxPrestige then
			return nil
		end
		data.prestige[entry.id] = prestige + 1
		data.tuning[entry.id] = {}
		Vehicles.remove(player)
		return `📰 {entry.title} is now a Press Edition!`, "tuning"
	end)

	game:GetService("ProximityPromptService").PromptTriggered:Connect(function(prompt, player)
		if prompt.Name == "MechanicPrompt" then
			Pages.open(player, "tuning")
		end
	end)
end

return Economy

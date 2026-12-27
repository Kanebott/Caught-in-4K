-- Gear and vehicle shop (Cash + Followers), and spawning vehicles.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Gear = require(ReplicatedStorage.Shared.Config.Gear)

local Data = require(script.Parent.Data)
local Stats = require(script.Parent.Stats)
local Pages = require(script.Parent.Pages)
local Clips = require(script.Parent.Clips)
local Vehicles = require(script.Parent.Vehicles)

local Economy = {}

local slots = { Cameras = "camera", Lenses = "lens", Vehicles = "vehicle" }

local function find(id: any): (string?, any)
	for category, list in Gear do
		for _, entry in list do
			if entry.id == id then
				return category, entry
			end
		end
	end
	return nil, nil
end

local function rows(player: Player, categories: { string }): { any }
	local data = Data.get(player)
	local result = {}
	if not data then
		return result
	end
	for _, category in categories do
		for _, entry in Gear[category] do
			local owned = data.owned[entry.id]
			local equipped = data[slots[category]] == entry.id
			local buttons
			if category == "Vehicles" and owned then
				buttons = { { label = if entry.id == "Drone" then "Fly" else "Ride", color = "blue", action = "spawnVehicle", arg = entry.id } }
			elseif owned then
				buttons = { { label = if equipped then "Equipped" else "Equip", color = if equipped then "grey" else "blue", action = "equip", arg = entry.id } }
			else
				buttons = { { label = entry.cost .. " 💵", color = if data.cash >= entry.cost and data.followers >= entry.followers then "green" else "grey", action = "buy", arg = entry.id } }
			end
			table.insert(result, {
				text = entry.title,
				sub = if owned then (if entry.speed then "Speed " .. entry.speed else "Owned") else `Needs {entry.followers} followers`,
				buttons = buttons,
			})
		end
	end
	return result
end

function Economy.start()
	Pages.page("gear", function(player)
		return "Cameras and lenses", rows(player, { "Cameras", "Lenses" })
	end)
	Pages.page("vehicles", function(player)
		local list = rows(player, { "Vehicles" })
		table.insert(list, { text = "Put my vehicle away", buttons = { { label = "Park", color = "red", action = "park" } } })
		return "Garage", list
	end)

	Pages.action("buy", function(player, id)
		local data = Data.get(player)
		local category, entry = find(id)
		if not data or not category or data.owned[entry.id] then
			return nil
		end
		if data.followers < entry.followers then
			return `You need {entry.followers} followers.`
		end
		if not Stats.add(player, "cash", -entry.cost, "buy_" .. entry.id) then
			return "Not enough cash."
		end
		data.owned[entry.id] = true
		if category ~= "Vehicles" then
			data[slots[category]] = entry.id
			Clips.send(player)
		end
		return "Bought " .. entry.title .. "!", if category == "Vehicles" then "vehicles" else "gear"
	end)

	Pages.action("equip", function(player, id)
		local data = Data.get(player)
		local category, entry = find(id)
		if not data or not category or not data.owned[entry.id] or Clips.isRecording(player) then
			return nil
		end
		data[slots[category]] = entry.id
		Clips.send(player)
		return entry.title .. " equipped.", "gear"
	end)

	Pages.action("spawnVehicle", function(player, id)
		local data = Data.get(player)
		local category, entry = find(id)
		if not data or category ~= "Vehicles" or not data.owned[entry.id] then
			return nil
		end
		data.vehicle = entry.id
		return Vehicles.spawn(player, entry)
	end)
	Pages.action("park", function(player)
		Vehicles.remove(player)
		return "Parked."
	end)
end

return Economy

-- Pet maths on plain tables, so it can be tested.
local Config = require(script.Parent.Parent.Config.Pets)

local Pets = {}

-- is the egg on sale at `now`?
function Pets.available(egg: any, now: number): boolean
	local event = egg.event
	if not event then
		return true
	end
	if event.weekends then
		local day = os.date("!*t", now).wday
		return day == 1 or day == 7
	end
	return now >= event.from and now < event.to
end

--[[ Weighted draw. `roll` is 0..1. Luck multiplies the odds of everything rarer than Common/Rare. ]]
function Pets.weights(egg: any, luck: number): ({ { id: string, weight: number } }, number)
	local list, total = {}, 0
	for _, pet in Config.List do
		local weight = egg.weights[pet.id]
		if weight then
			if pet.rarity ~= "Common" and pet.rarity ~= "Rare" then
				weight *= luck
			end
			total += weight
			table.insert(list, { id = pet.id, weight = weight })
		end
	end
	return list, total
end

function Pets.roll(egg: any, roll: number, luck: number): string
	local list, total = Pets.weights(egg, luck)
	local left = roll * total
	for _, entry in list do
		left -= entry.weight
		if left <= 0 then
			return entry.id
		end
	end
	return list[#list].id
end

-- stats of one owned pet item: { pet, variant (1..4), level }
function Pets.stats(item: any): (number, number)
	local pet = Config.ById[item.pet]
	if not pet then
		return 0, 0
	end
	local variant = Config.Variants[item.variant or 1].mult
	local level = 1 + Config.LevelBonus * ((item.level or 1) - 1)
	return pet.power * variant * level, pet.speed
end

function Pets.title(item: any): string
	local pet = Config.ById[item.pet]
	local variant = Config.Variants[item.variant or 1].id
	return (if variant == "" then "" else variant .. " ") .. (pet and pet.title or "?")
end

function Pets.levelCost(item: any): number
	local rarity = Config.ById[item.pet].rarity
	local factor = ({ Common = 1, Rare = 2, Epic = 4, Legendary = 10, Secret = 30 } :: any)[rarity]
	return math.floor(Config.LevelBase * factor * Config.LevelGrowth ^ ((item.level or 1) - 1))
end

-- clicks multiplier and walk bonus of the equipped team
function Pets.team(items: { [string]: any }, equipped: { string }): (number, number)
	local power, speed = 0, 0
	for _, uid in equipped do
		local item = items[uid]
		if item and item.pet then
			local p, s = Pets.stats(item)
			power += p
			speed += s
		end
	end
	return 1 + power, math.min(speed / 100, Config.MaxWalkBonus)
end

return Pets

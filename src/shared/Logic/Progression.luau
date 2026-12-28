-- Rebirth and completion index maths.
local Config = require(script.Parent.Parent.Config.Progression)

local Progression = {}

function Progression.rebirthCost(rebirths: number): number
	return math.floor(Config.Rebirth.Base * Config.Rebirth.Growth ^ rebirths)
end

function Progression.rebirthMultiplier(rebirths: number): number
	return Config.Rebirth.Multiplier ^ rebirths
end

local function count(map: { [any]: any }): number
	local n = 0
	for _ in map do
		n += 1
	end
	return n
end

-- different pets (every variant counts) plus different moments filmed
function Progression.discoveries(profile: any): number
	return count(profile.discovered) + count(profile.index)
end

-- permanent boost from claimed index milestones and visited zones, as a share (0.25 = +25 %)
function Progression.indexBoost(profile: any): number
	local boost = count(profile.zones) * Config.ZoneBoost
	for number, milestone in Config.Index do
		if profile.indexClaimed[tostring(number)] then
			boost += milestone.boost
		end
	end
	return boost
end

-- milestone numbers that are reached and not yet claimed
function Progression.due(profile: any): { number }
	local have, due = Progression.discoveries(profile), {}
	for number, milestone in Config.Index do
		if have >= milestone.need and not profile.indexClaimed[tostring(number)] then
			table.insert(due, number)
		end
	end
	return due
end

return Progression

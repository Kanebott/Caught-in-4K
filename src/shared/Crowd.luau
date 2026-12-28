--[[
Who walks and what drives where. Server and clients work it out from the same
numbers, so the car a phone draws is the car the server rates.
The art's CityLife data may give People = { model names } and CarTier = { car = tier }.
]]
local Config = require(script.Parent.Config.Game)

local Crowd = {}

local TIERS = { "Common", "Uncommon", "Rare", "Exotic" }

-- 0..1, the same for the same inputs everywhere
local function roll(a: number, b: number): number
	local x = math.sin(a * 127.1 + b * 311.7) * 43758.5453
	return x - math.floor(x)
end

-- expensive cars are rare: pick a tier by its odds, then a car of that tier
function Crowd.car(life: any, loop: number, i: number): (string, string)
	local tiers = life.CarTier or {}
	local byTier: { [string]: { string } } = {}
	for _, name in life.Cars do
		local tier = tiers[name] or "Common"
		byTier[tier] = byTier[tier] or {}
		table.insert(byTier[tier], name)
	end
	local total = 0
	for _, tier in TIERS do
		if byTier[tier] then
			total += Config.Crowd.CarOdds[tier]
		end
	end
	local at = roll(loop, i) * total
	for _, tier in TIERS do
		local names = byTier[tier]
		if names then
			at -= Config.Crowd.CarOdds[tier]
			if at <= 0 then
				return names[math.floor(roll(i + 7, loop + 3) * #names) + 1], tier
			end
		end
	end
	return life.Cars[1], "Common"
end

-- a stride with no factor in common with the cast size visits everyone before anyone repeats
local function step(count: number): number
	local stride = 7
	local function gcd(a: number, b: number): number
		return if b == 0 then a else gcd(b, a % b)
	end
	while gcd(stride, count) ~= 1 do
		stride += 1
	end
	return stride
end

function Crowd.person(people: { string }, index: number): string
	return people[(index * step(#people)) % #people + 1]
end

-- how many walkers a loop carries
function Crowd.walkers(loop: any): number
	return math.floor(loop.people * Config.Crowd.WalkerDensity + 0.5)
end

return Crowd

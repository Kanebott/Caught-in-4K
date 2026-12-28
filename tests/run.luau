--!nocheck
-- Headless checks of the pure game logic. Run from the repo root: lune run tests/run
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

-- a stand-in for `script` so `require(script.Parent.X)` works outside Roblox
local cache = {}
local function node(path: string)
	return setmetatable({ path = path }, {
		__index = function(_, key)
			if key == "Parent" then
				return node((path:match("^(.*)/[^/]+$")))
			end
			return node(path .. "/" .. key)
		end,
	})
end

local function load(path: string)
	if cache[path] == nil then
		local chunk = luau.load(fs.readFile(path .. ".luau"), {
			debugName = path,
			environment = {
				script = node(path),
				require = function(target)
					return load(target.path)
				end,
				CFrame = roblox.CFrame,
				Vector3 = roblox.Vector3,
			},
		})
		cache[path] = chunk()
	end
	return cache[path]
end

local Config = load("src/shared/Config/Game")
local Moments = load("src/shared/Config/Moments")
local World = load("src/shared/Config/World")
local MomentPath = load("src/shared/MomentPath")
local ClipJudge = load("src/shared/ClipJudge")
local Scoring = load("src/shared/Scoring")
local Daily = load("src/shared/Logic/Daily")
local Trade = load("src/shared/Logic/Trade")
local Profile = load("src/shared/Logic/Profile")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- built from yaw and pitch: lune's own CFrame.lookAt does not match Roblox
local function lookAt(eye, target)
	local d = target - eye
	local yaw = math.atan2(-d.X, -d.Z)
	local pitch = math.atan2(d.Y, math.sqrt(d.X * d.X + d.Z * d.Z))
	return CFrame.new(eye) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0)
end

local failures, checks = 0, 0
local function check(ok, message)
	checks += 1
	if not ok then
		failures += 1
		print("FAIL " .. message)
	end
end

-- the modeling side's set pieces join the same checks
if fs.isFile("assets/InsaneMoments.luau") then
	for id, moment in load("assets/InsaneMoments") do
		check(Moments[id] == nil, id .. ": the same moment id twice")
		moment.wild = true
		Moments[id] = Moments[id] or moment
	end
end
local Spots = load("assets/models/CityInfo").Spots
for id, moment in Moments do
	if moment.site then
		check(Spots[moment.district] and Spots[moment.district][moment.site] ~= nil, id .. ": no free circle for it")
	end
	for _, source in { moment, moment.endings.A, moment.endings.B } do
		for _, effect in source.effects or {} do
			check(effect[1] < moment.duration and effect[2]:match("^%u+_%a+$") ~= nil, id .. ": bad effect")
		end
	end
	if not moment.looks then
		for actor in moment.actors do
			local has = fs.isFile(`assets/models/{id}_{actor}.rbxmx`) or fs.isFile(`assets/models/{actor}.rbxmx`)
				or fs.isFile(`assets/models/{id}_{actor}.luau`) or fs.isFile(`assets/models/{actor}.luau`)
			check(has, id .. ": no model for " .. actor)
		end
	end
	for actor in moment.actors do
		if moment.wild and moment.effects and moment.looks then
			check(moment.looks[actor] ~= nil, id .. ": no look for " .. actor)
		end
	end
end

local count, moods, universes = 0, {}, {}
for id, moment in Moments do
	count += 1
	moods[moment.mood] = (moods[moment.mood] or 0) + 1
	universes[moment.universe] = true
	check(World.Districts[moment.district] ~= nil, id .. ": unknown district " .. moment.district)
	check(moment.hook < moment.payoff and moment.payoff < moment.duration, id .. ": phase order")
	for _, subject in moment.subjects do
		check(moment.actors[subject] ~= nil, id .. ": subject " .. subject .. " has no motion")
	end
	for _, ending in { "A", "B" } do
		for actor in moment.endings[ending] do
			if actor == "effects" or actor == "shake" then
				continue
			end
			check(moment.actors[actor] ~= nil, id .. ": ending moves unknown actor " .. actor)
		end
	end
	for actor, keys in moment.actors do
		local lists = { keys, moment.endings.A[actor] or {}, moment.endings.B[actor] or {} }
		for _, list in lists do
			for i = 2, #list do
				check(list[i][1] >= list[i - 1][1], `{id}: {actor} keys out of order at t={list[i][1]}`)
			end
		end
	end

	-- a camera that follows the subjects from 26 studs must be able to film it
	for _, ending in { "A", "B" } do
		local samples = {}
		local origin = CFrame.new(0, 0, 0)
		local from = math.max(moment.hook - 1, 0)
		for i = 0, math.floor((moment.payoff + 3 - from) / Config.Camera.SampleInterval) do
			local t = from + i * Config.Camera.SampleInterval
			local e = if t >= moment.payoff then ending else nil
			local first = MomentPath.sample(id, moment.subjects[1], e, t, origin).Position + Vector3.new(0, 2.5, 0)
			local eye = Vector3.new(first.X, 6, first.Z + 26)
			table.insert(samples, { time = 100 + t, camera = lookAt(eye, first) })
		end
		local clipLength = samples[#samples].time - samples[1].time
		local result = ClipJudge.judge(samples, { { uid = 1, momentId = id, start = 100, origin = origin, ending = ending } }, function()
			return true
		end)
		check(result ~= nil and result.hook and result.payoff and result.framing > 0.3,
			`{id} ending {ending}: not filmable (hook {result and result.hook}, payoff {result and result.payoff}, framing {result and result.framing})`)
		check(clipLength <= 17, `{id}: hook to payoff needs a {clipLength}s clip`)
	end
end

local moodCount = 0
for mood, n in moods do
	moodCount += 1
	check(n >= 3, "fewer than 3 moments for " .. mood)
end
check(moodCount == 13, "expected the 13 moods of the brief, got " .. moodCount)

local base = { rarity = "Common", framing = 1, hook = false, payoff = false, ageSeconds = 999, earlierUploaders = 0, ownRepeat = false, trending = false, captionMatches = true }
local function score(changes)
	local upload = table.clone(base)
	for k, v in changes do
		upload[k] = v
	end
	return (Scoring.clicks(upload))
end
check(score({}) == 120, "base score " .. score({}))
check(score({ earlierUploaders = 1 }) < score({}) / 2, "copies earn much less")
check(score({ earlierUploaders = 9 }) == score({ earlierUploaders = 2 }), "copy floor")
check(score({ hook = true, payoff = true, trending = true }) > score({}) * 2, "bonuses stack")
check(score({ ageSeconds = 0 }) > score({ ageSeconds = 30 }), "speed matters")

local contracts = { day = 0, list = {} }
Daily.refresh(contracts, 100)
check(#contracts.list == 3, "3 contracts a day")
Daily.refresh(contracts, 100)
check(#contracts.list == 3, "refresh is idempotent")
Daily.refresh(contracts, 110)
check(#contracts.list == 9, "stack is capped at 3 days: " .. #contracts.list)
local daily = { lastClaimDay = 0, streak = 0 }
check(Daily.claim(daily, 10, Config.DailyRewards) == 1000, "day 1")
check(Daily.claim(daily, 10, Config.DailyRewards) == nil, "once a day")
check(Daily.claim(daily, 12, Config.DailyRewards) == 1500, "one missed day forgiven")
check(Daily.claim(daily, 20, Config.DailyRewards) == 1000, "long gap restarts")

-- a clip of anything has no momentId and must still upload (it once filled the SD card for good)
local Money = load("src/shared/Logic/Economy")
check(Money.sendable({ id = 1 }, Moments), "scene clips upload")
check(not Money.sendable({ id = 2, momentId = "Gone" }, Moments), "retired moment")

-- pets, rebirth and the index
do
	local PetConfig = load("src/shared/Config/Pets")
	local PetMath = load("src/shared/Logic/Pets")
	local Progression = load("src/shared/Logic/Progression")
	for _, egg in PetConfig.Eggs do
		for id in egg.weights do
			check(PetConfig.ById[id] ~= nil, egg.id .. " hatches a pet that exists: " .. id)
		end
		check(PetConfig.ById[PetMath.roll(egg, 0, 1)] ~= nil and PetConfig.ById[PetMath.roll(egg, 0.999999, 2)] ~= nil, egg.id .. " rolls at both ends")
	end
	local street = PetConfig.Eggs[1]
	local function share(luck)
		local weights, total = PetMath.weights(street, luck)
		for _, entry in weights do
			if entry.id == "GoldenGoose" then
				return entry.weight / total
			end
		end
		return 0
	end
	check(share(2) > share(1) * 1.8, "luck raises legendary odds")
	local plain = { pet = "Pigeon", variant = 1, level = 1 }
	check(PetMath.stats({ pet = "Pigeon", variant = 2, level = 1 }) > PetMath.stats(plain) * 2, "golden beats three plain levels")
	check(PetConfig.Variants[2].mult < PetConfig.FuseCount, "fusing trades total power for a team slot")
	local power, speed = PetMath.team({ a = plain }, { "a", "gone" })
	check(power > 1 and speed > 0, "a missing uid is ignored")
	check(Progression.rebirthCost(1) == Progression.rebirthCost(0) * 3, "rebirth cost grows")
	check(Progression.rebirthMultiplier(2) > 3, "rebirth multiplier compounds")
	local profile = Profile.new(0)
	for i = 1, 5 do
		profile.discovered["p" .. i] = true
	end
	check(#Progression.due(profile) == 1, "first index milestone")
	profile.indexClaimed["1"] = true
	check(#Progression.due(profile) == 0 and Progression.indexBoost(profile) > 0, "claimed once")
	local weekend = PetConfig.Eggs[#PetConfig.Eggs]
	check(PetMath.available(weekend, 1767441600) ~= PetMath.available(weekend, 1767441600 + 3 * 86400), "weekend egg comes and goes")
	local holding = Profile.new(0)
	holding.items.x = { title = "Pigeon", holdUntil = 0 }
	holding.equipped = { "x" }
	check(Trade.check(holding, { "x" }, 10, 6) ~= nil, "equipped pets cannot be traded")
end

local a, b = Profile.new(0), Profile.new(0)
a.userId, b.userId = 1, 2
a.items.x = { id = "Cap", title = "Cap", holdUntil = 0, history = {} }
b.items.y = { id = "Hat", title = "Hat", holdUntil = 0, history = {}, bound = true }
check(Trade.check(a, { "x" }, 10, 6) == nil, "tradable")
check(Trade.check(a, { "x", "x" }, 10, 6) ~= nil, "same item twice")
check(Trade.check(a, { "nope" }, 10, 6) ~= nil, "missing item")
check(Trade.check(b, { "y" }, 10, 6) ~= nil, "bought items are bound")
local received = { x = a.items.x }
check(Trade.apply(a, "t1", { "x" }, {}, 2, 10, 100), "apply a")
check(Trade.apply(b, "t1", {}, received, 1, 10, 100), "apply b")
check(not Trade.apply(b, "t1", {}, received, 1, 10, 100), "applying twice does nothing")
check(a.items.x == nil and b.items.x ~= nil, "item moved exactly once")
check(Trade.check(b, { "x" }, 50, 6) ~= nil, "3 day hold")
check(Trade.check(b, { "x" }, 200, 6) == nil, "hold expires")

local old = { version = 1, cash = 5, lens = "Wide", owned = { Phone = true, Car = true, Wide = true } }
Profile.migrate(old, 0)
check(old.lens == "LensWide" and old.owned.LensWide and old.card == "SDCard1", "old lenses carry over")
check(old.cash == 50 and old.owned.Car and old.album and old.home.tier == "Room", "migration keeps and fills")

-- any scene is judged: wilder scenes rate higher, and crowds do not stack without limit
local SceneJudge = load("src/shared/SceneJudge")
local LoopPath = load("src/shared/LoopPath")
local function rate(list)
	local seen = {}
	for _, thing in list do
		for _ = 1, 15 do
			SceneJudge.see(seen, thing, 0.8)
		end
	end
	return (SceneJudge.rate(seen))
end
local wall = { key = "w", kind = "scenery", wild = 2, label = "Wall" }
local slip = { key = "s", kind = "slip", wild = 45, label = "Someone wiping out" }
local flee = { key = "f", kind = "flee", wild = 30, label = "People running" }
check(rate({}) == 0, "empty scene scores nothing")
check(rate({ wall }) < rate({ slip }), "a wipeout beats a wall")
check(rate({ slip, flee }) > rate({ slip }), "more going on scores more")
local crowd = {}
for i = 1, 30 do
	table.insert(crowd, { key = "n" .. i, kind = "townsfolk", wild = 4, label = "A passer-by" })
end
check(rate(crowd) < 10, "a standing crowd is not wild: " .. rate(crowd))
check(Scoring.scene(40, 0, 999) > Scoring.scene(5, 0, 999), "wilder clip, more clicks")
check(Scoring.scene(40, 1, 999) < Scoring.scene(40, 0, 999) / 2, "posting the same scene again earns less")
local square = { Vector3.new(0, 0, 0), Vector3.new(10, 0, 0), Vector3.new(10, 0, 10), Vector3.new(0, 0, 10) }
check(LoopPath.at(square, 15, 0) == Vector3.new(10, 0, 5), "loop position")
check(LoopPath.at(square, 55, 0) == Vector3.new(10, 0, 5), "loop wraps")

-- big moments: there has to be something to announce in every open district set
local big = 0
for _, moment in Moments do
	if moment.wild and not moment.tool and moment.district == "Downtown" then
		big += 1
	end
end
check(big >= 2, "a new player needs big moments in Downtown: " .. big)

-- money, tuning and the clock
local Career = load("src/shared/Config/Career")
local Gear = load("src/shared/Config/Gear")
local Economy = load("src/shared/Logic/Economy")
local Route = load("src/shared/Route")
check(Economy.tier(0) == 1 and Economy.tier(Economy.cloutForTier(8)) == 8 and Economy.tier(1e9) == 20, "career tiers")
check(Economy.tuneCost("Engine", 1) > Economy.tuneCost("Engine", 0), "tuning gets dearer")
local stock, full = Economy.vehicle(60, {}, 0), Economy.vehicle(60, { Engine = 10, Turbo = 10, Tires = 10, Brakes = 10, Nitro = 10 }, 1)
check(full.speed > stock.speed and full.accel > stock.accel and full.turn > stock.turn and stock.nitro == 0, "tuning helps")
check(Economy.payout(100, "newsroom", 0.5) == 125 and Economy.payout(100, "home", 0.5) == 150, "upload payouts")
check(Economy.payout(100, "wifi", 0.5) == 60 and Economy.quality("wifi") == "480p" and Economy.quality("newsroom") == nil, "public Wi-Fi pays less and drops quality")
check(Economy.uploadSeconds(8, "wifi", 0) > Economy.uploadSeconds(8, "newsroom", 0), "public Wi-Fi is slower")
check(Economy.uploadSeconds(8, "home", 3) < Economy.uploadSeconds(8, "newsroom", 0), "home is faster")
local frames = { { clicks = 1000, rarity = "Legendary" } }
check(Economy.adRevenue(frames, 1, 0, 3600) == 100 and Economy.adRevenue(frames, 1, 0, 1e7) == 800 and Economy.adRevenue(frames, 0, 0, 3600) == 0, "ad revenue is capped")
check(Economy.night(900) == 0 and Economy.night(2700) == 1, "half an hour each of day and night")
for _, property in Career.Properties do
	check(Career.Desks[property.desk] ~= nil, "property desk " .. property.id)
end
for _, part in Career.Tuning.Order do
	check(Career.Tuning.Parts[part] ~= nil, "tuning part " .. part)
end
for _, vehicle in Gear.Vehicles do
	check(vehicle.speed or vehicle.range, "vehicle needs a speed: " .. vehicle.id)
end
local roads = { nodes = { { 0, 0 }, { 100, 0 }, { 100, 100 } }, links = { { 1, 2 }, { 2, 3 } } }
local path = Route.find(roads, Vector3.new(0, 0, 5), Vector3.new(100, 0, 110))
check(#path == 4 and path[2] == Vector3.new(100, 0, 0), "route follows the roads: " .. #path)

-- the client's page names must all exist on the server
local menu = fs.readFile("src/client/Controllers/Menu.luau")
local server = ""
for _, name in fs.readDir("src/server/Services") do
	server ..= fs.readFile("src/server/Services/" .. name)
end
for page in string.gmatch(menu, '{ "[%a ]+", "([%a_]+)", "%a+", "%a+" }') do
	local family = page:match("^(index)_")
	local found = if family then server:find('"index_" .. rarity', 1, true) else server:find(`Pages.page("{page}"`, 1, true)
	check(page == "tools" or found ~= nil, "menu tab has no server page: " .. page)
end

for page in string.gmatch(menu, '{ "[%a ]+", "([%a_]+)" }') do
	check(server:find(`Pages.page("{page}"`, 1, true), "phone app has no server page: " .. page)
end

-- expensive cars are rarer, and everyone in the cast gets to walk
local Crowd = load("src/shared/Crowd")
local life = { Cars = { "a", "b", "c", "d", "e" }, CarTier = { a = "Common", b = "Common", c = "Uncommon", d = "Rare", e = "Exotic" } }
local seen = {}
for l = 1, 40 do
	for i = 1, 25 do
		local _, tier = Crowd.car(life, l, i)
		seen[tier] = (seen[tier] or 0) + 1
	end
end
check(seen.Common > seen.Uncommon and seen.Uncommon > seen.Rare and seen.Rare > (seen.Exotic or 0) and (seen.Exotic or 0) > 0,
	`car odds {seen.Common} {seen.Uncommon} {seen.Rare} {seen.Exotic}`)
check(Crowd.car(life, 3, 4) == Crowd.car(life, 3, 4), "same car for server and client")
for _, size in { 7, 14, 24 } do
	local people, used, n = {}, {}, 0
	for i = 1, size do
		people[i] = "P" .. i
	end
	for i = 1, size do
		local name = Crowd.person(people, i)
		n += if used[name] then 0 else 1
		used[name] = true
	end
	check(n == size, `cast of {size}: only {n} used`)
end

print(`{count} moments, {checks} checks, {failures} failed`)
if failures > 0 then
	process.exit(1)
end

-- Schedules moments, mashups and the weekly event, and publishes them for clients to draw.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Game)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Universes = require(ReplicatedStorage.Shared.Config.Universes)
local Live = require(ReplicatedStorage.Shared.Config.Live)
local Layout = require(ReplicatedStorage.Shared.Config.World)
local Net = require(ReplicatedStorage.Shared.Net)
local World = require(script.Parent.World)

local Director = {}
Director.runs = {} :: { any } -- active and recently finished, for judging clips

local RARITY_WEIGHT = { Common = 10, Uncommon = 6, Rare = 3, Legendary = 1 }
-- a moment that has just ended may set off another
local CHAINS = {
	SeagullSandwich = "WrongWave", IceCreamKarma = "HatDog", BrakesGone = "FallingTray",
	ParkingFight = "BrokenBus", RaccoonCake = "BinBagSplit", PianoRope = "RabbitShow",
}

local random = Random.new()
local nextUid = 0
local folder = Instance.new("Folder")

local function news(text: string)
	Net.get("Notice"):FireAllClients("news", text)
end

function Director.isActive(momentId: string): boolean
	local now = workspace:GetServerTimeNow()
	for _, run in Director.runs do
		if run.momentId == momentId and now < run.start + Moments[momentId].duration then
			return true
		end
	end
	return false
end

function Director.mashup(): (string, string)
	local ids = {}
	for id in Universes do
		if id ~= "Street" then
			table.insert(ids, id)
		end
	end
	table.sort(ids)
	local hour = math.floor(os.time() / 3600)
	local first = hour % #ids
	local second = (first + 1 + hour % (#ids - 1)) % #ids
	return ids[first + 1], ids[second + 1]
end

function Director.spawn(momentId: string, origin: CFrame?, chained: boolean?)
	local moment = Moments[momentId]
	nextUid += 1
	local first, second = Director.mashup()
	local run = {
		uid = nextUid,
		momentId = momentId,
		start = workspace:GetServerTimeNow(),
		origin = origin or World.markers[momentId],
		ending = if random:NextNumber() < 0.5 then "A" else "B",
		mashup = moment.universe == first or moment.universe == second,
	}
	table.insert(Director.runs, run)

	local node = Instance.new("Configuration")
	node.Name = tostring(run.uid)
	node:SetAttribute("MomentId", momentId)
	node:SetAttribute("Start", run.start)
	node:SetAttribute("Origin", run.origin)
	node:SetAttribute("Tool", moment.tool == true)
	node.Parent = folder
	if moment.rarity == "Legendary" then
		news("🚨 NEWS: " .. moment.title .. " at " .. moment.district .. "! Get there first!")
	end
	task.delay(moment.payoff, function()
		node:SetAttribute("Ending", run.ending)
	end)
	task.delay(moment.duration, function()
		node:Destroy()
		local nextId = CHAINS[momentId]
		if nextId and not chained and random:NextNumber() < 0.5 and not Director.isActive(nextId) then
			Director.spawn(nextId, nil, true)
		end
	end)
	return run
end

local function openDistricts(): { [string]: boolean }
	-- districts at least one player in the server has unlocked
	local best = 0
	for _, player in Players:GetPlayers() do
		local leaderstats = player:FindFirstChild("leaderstats") :: any
		best = math.max(best, leaderstats and leaderstats.Followers.Value or 0)
	end
	local open = {}
	for name, district in Layout.Districts do
		open[name] = best >= district.followers
	end
	return open
end

local function pick(): string?
	local open = openDistricts()
	local first, second = Director.mashup()
	local choices, total = {}, 0
	for id, moment in Moments do
		if not moment.tool and moment.rarity ~= "Legendary" and open[moment.district] and not Director.isActive(id) then
			local weight = RARITY_WEIGHT[moment.rarity]
			if moment.universe == first or moment.universe == second then
				weight *= Config.Mashup.WeightMultiplier
			end
			-- the town square is where new players are, so it stays busiest
			if moment.district == "Downtown" then
				weight *= 2
			end
			total += weight
			table.insert(choices, { id = id, upTo = total })
		end
	end
	table.sort(choices, function(a, b)
		return a.upTo < b.upTo
	end)
	local roll = random:NextNumber() * total
	for _, choice in choices do
		if roll <= choice.upTo then
			return choice.id
		end
	end
	return nil
end

local function scheduledCount(): number
	local count = 0
	for _, node in folder:GetChildren() do
		if not node:GetAttribute("Tool") then
			count += 1
		end
	end
	return count
end

local function prune()
	local now = workspace:GetServerTimeNow()
	for i = #Director.runs, 1, -1 do
		local run = Director.runs[i]
		if now > run.start + Moments[run.momentId].duration + 20 then
			table.remove(Director.runs, i)
		end
	end
end

local function weeklyEventRunning(): boolean
	local date = os.date("!*t")
	local weekly = Live.Weekly
	return date.wday == weekly.weekday and date.hour == weekly.hourUtc and date.min < weekly.minutes
end

local function rotateTrend()
	local moods, seen = {}, {}
	for _, moment in Moments do
		if not seen[moment.mood] then
			seen[moment.mood] = true
			table.insert(moods, moment.mood)
		end
	end
	table.sort(moods)
	local index = random:NextInteger(1, #moods)
	while true do
		ReplicatedStorage:SetAttribute("TrendMood", moods[index])
		task.wait(Config.Director.TrendSeconds)
		index = index % #moods + 1
	end
end

function Director.start()
	folder.Name = "ActiveMoments"
	folder.Parent = ReplicatedStorage
	task.spawn(rotateTrend)
	task.spawn(function()
		local hour
		while true do
			if math.floor(os.time() / 3600) ~= hour then
				hour = math.floor(os.time() / 3600)
				local first, second = Director.mashup()
				local text = Universes[first].title .. " × " .. Universes[second].title
				ReplicatedStorage:SetAttribute("Mashup", text)
				news("🌀 Universes are merging: " .. text)
			end
			task.wait(5)
		end
	end)
	task.spawn(function()
		while #Players:GetPlayers() == 0 do
			task.wait(0.5)
		end
		task.wait(Config.Director.FirstDelay)
		-- a new player's first moment is always right by the spawn
		Director.spawn("SeagullSandwich")
		while true do
			task.wait(Config.Director.Interval)
			prune()
			local count = #Players:GetPlayers()
			if count > 0 then
				if weeklyEventRunning() and not Director.isActive(Live.Weekly.moment) then
					Director.spawn(Live.Weekly.moment)
				end
				-- more players, more going on at once
				local limit = Config.Director.MaxActive + math.floor(count / 3)
				if scheduledCount() < limit then
					local id = pick()
					if id then
						Director.spawn(id)
					end
				end
			end
		end
	end)
end

return Director

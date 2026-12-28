-- Schedules moments, mashups and the weekly event, and publishes them for clients to draw.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Game)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Universes = require(ReplicatedStorage.Shared.Config.Universes)
local Live = require(ReplicatedStorage.Shared.Config.Live)
local Layout = require(ReplicatedStorage.Shared.Config.World)
local Career = require(ReplicatedStorage.Shared.Config.Career)
local Net = require(ReplicatedStorage.Shared.Net)
local World = require(script.Parent.World)

local Director = {}
Director.radarLead = function(_: Player): number
	return 0 -- replaced by the career service
end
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
local upcoming = Instance.new("Folder") -- big occasions that have been announced but not started
local announced: { [string]: { origin: CFrame, at: number, deadline: number } } = {}
local quietSince = 0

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

local function isBig(moment: any): boolean
	return moment.wild == true and not moment.tool
end

-- two moments never play on top of each other
local function taken(at: CFrame): boolean
	local now = workspace:GetServerTimeNow()
	for _, run in Director.runs do
		if now < run.start + Moments[run.momentId].duration and (run.origin.Position - at.Position).Magnitude < 30 then
			return true
		end
	end
	for _, entry in announced do
		if (entry.origin.Position - at.Position).Magnitude < 30 then
			return true
		end
	end
	return false
end

local lastSpot: { [string]: Vector3 } = {}
local history: { string } = {}
local nextGap = Config.Occasions.Gap

--[[ A moment does not always happen in the same place: any spot another moment of its
district uses will do (big set pieces only swap with big ones), plus the art's free spots. ]]
local function spotFor(id: string): CFrame?
	local moment = Moments[id]
	local pool = {}
	for other, entry in Moments do
		if entry.district == moment.district and isBig(entry) == isBig(moment) and World.markers[other] then
			table.insert(pool, World.markers[other])
		end
	end
	for _, spot in Layout.info and Layout.info.Spots and Layout.info.Spots[moment.district] or {} do
		table.insert(pool, CFrame.new(spot.x, 0, spot.z))
	end
	local choices = {}
	for _, at in pool do
		local last = lastSpot[id]
		if not taken(at) and not (last and (at.Position - last).Magnitude < 40) then
			table.insert(choices, at)
		end
	end
	if #choices == 0 then
		local own = World.markers[id]
		return if own and not taken(own) then own else nil
	end
	local at = choices[random:NextInteger(1, #choices)]
	return at
end

-- most runs are ordinary; golden and rainbow ones look different and pay more
local function rollVariant(): string
	local roll = random:NextNumber()
	return if roll < 0.03 then "Rainbow" elseif roll < 0.14 then "Golden" else ""
end

function Director.spawn(momentId: string, origin: CFrame?, chained: boolean?, variant: string?)
	local moment = Moments[momentId]
	origin = origin or spotFor(momentId) or World.markers[momentId]
	lastSpot[momentId] = (origin :: CFrame).Position
	nextUid += 1
	local first, second = Director.mashup()
	local run = {
		uid = nextUid,
		momentId = momentId,
		start = workspace:GetServerTimeNow(),
		origin = origin :: CFrame,
		variant = variant or rollVariant(),
		cast = random:NextInteger(0, 9999),
		ending = if random:NextNumber() < 0.5 then "A" else "B",
		mashup = moment.universe == first or moment.universe == second,
	}
	table.insert(Director.runs, run)

	local node = Instance.new("Configuration")
	node.Name = tostring(run.uid)
	node:SetAttribute("MomentId", momentId)
	node:SetAttribute("Start", run.start)
	node:SetAttribute("Origin", run.origin)
	node:SetAttribute("Variant", run.variant)
	node:SetAttribute("Cast", run.cast)
	node:SetAttribute("Tool", moment.tool == true)
	node.Parent = folder
	if isBig(moment) then
		news("🚨 LIVE NOW: " .. moment.title .. " at " .. moment.district .. "!")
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
		best = math.max(best, leaderstats and leaderstats.Clout.Value or 0)
	end
	local open = {}
	for name, district in Layout.Districts do
		open[name] = best >= district.followers
	end
	return open
end

local function weeklyEventRunning(): boolean
	local date = os.date("!*t")
	local weekly = Live.Weekly
	return date.wday == weekly.weekday and date.hour == weekly.hourUtc and date.min < weekly.minutes
end

local function pick(big: boolean): string?
	local open = openDistricts()
	local first, second = Director.mashup()
	local choices, total = {}, 0
	for id, moment in Moments do
		if not moment.tool and isBig(moment) == big and open[moment.district] and not Director.isActive(id) and not announced[id] and not table.find(history, id) then
			local weight = RARITY_WEIGHT[moment.rarity]
			-- alerts should mostly be the outrageous set pieces
			if big and moment.insane then
				weight = 10
			end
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

local function flat(a: Vector3, b: Vector3): number
	return Vector3.new(a.X - b.X, 0, a.Z - b.Z).Magnitude
end

local function rootOf(player: Player): BasePart?
	local character = player.Character
	return character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
end

-- long enough for the farthest player who is allowed there to run it
local function countdown(moment: any, spot: Vector3): number
	local farthest = 0
	local needed = Layout.Districts[moment.district].followers
	for _, player in Players:GetPlayers() do
		local root = rootOf(player)
		local leaderstats = player:FindFirstChild("leaderstats") :: any
		if root and leaderstats and leaderstats.Clout.Value >= needed then
			farthest = math.max(farthest, flat(root.Position, spot))
		end
	end
	local occasions = Config.Occasions
	local seconds = farthest / Config.Player.WalkSpeed * occasions.TravelSlack + 10
	return math.ceil(math.clamp(seconds, occasions.MinCountdown, occasions.MaxCountdown))
end

function Director.announce(momentId: string)
	local moment = Moments[momentId]
	local origin = moment and spotFor(momentId)
	if not moment or not origin or announced[momentId] or Director.isActive(momentId) then
		return
	end
	-- scanners hear first; the rest of the server `head` seconds later
	local head = 0
	for _, lead in Career.Radars do
		head = math.max(head, lead.lead)
	end
	local listening = false
	for _, player in Players:GetPlayers() do
		listening = listening or Director.radarLead(player) > 0
	end
	head = if listening then head else 0

	local now = workspace:GetServerTimeNow()
	local seconds = countdown(moment, origin.Position) + head
	local entry = { origin = origin, at = now + head, deadline = now + seconds, variant = rollVariant() }
	lastSpot[momentId] = origin.Position
	table.insert(history, momentId)
	if #history > 14 then
		table.remove(history, 1)
	end
	announced[momentId] = entry

	for _, player in Players:GetPlayers() do
		local lead = math.min(Director.radarLead(player), head)
		if lead > 0 then
			task.delay(head - lead, function()
				if announced[momentId] == entry and player.Parent then
					Net.get("Notice"):FireClient(player, "radar", { momentId = momentId, origin = origin, startsAt = entry.deadline })
				end
			end)
		end
	end
	task.delay(head, function()
		if announced[momentId] ~= entry then
			return
		end
		local node = Instance.new("Configuration")
		node.Name = momentId
		node:SetAttribute("Origin", origin)
		node:SetAttribute("StartsAt", entry.deadline)
		node:SetAttribute("Variant", entry.variant)
		node.Parent = upcoming
		local mark = if entry.variant == "Rainbow" then "🌈 RAINBOW " elseif entry.variant == "Golden" then "✨ GOLDEN " else ""
		news(`⭐ {mark}BIG MOMENT: {moment.title} in {math.ceil(entry.deadline - workspace:GetServerTimeNow())}s. Check the map!`)
	end)
end

local function anyoneThere(spot: Vector3): boolean
	for _, player in Players:GetPlayers() do
		local root = rootOf(player)
		if root and flat(root.Position, spot) <= Config.Occasions.ArriveRadius then
			return true
		end
	end
	return false
end

-- an announced occasion starts when the first player gets there, or when its countdown runs out
local function startDue()
	local now = workspace:GetServerTimeNow()
	for momentId, entry in announced do
		if now >= entry.deadline or (now - entry.at >= Config.Occasions.MinNotice and anyoneThere(entry.origin.Position)) then
			announced[momentId] = nil
			local node = upcoming:FindFirstChild(momentId)
			if node then
				node:Destroy()
			end
			Director.spawn(momentId, entry.origin, nil, entry.variant)
		end
	end
end

local function bigBusy(): boolean
	local count = 0
	for _ in announced do
		count += 1
	end
	for _, node in folder:GetChildren() do
		local moment = Moments[node:GetAttribute("MomentId")]
		if moment and isBig(moment) then
			count += 1
		end
	end
	return count >= Config.Occasions.MaxAtOnce
end

local function occasionLoop()
	quietSince = os.clock() + Config.Occasions.FirstDelay - Config.Occasions.Gap
	while true do
		task.wait(0.5)
		if #Players:GetPlayers() == 0 then
			continue
		end
		startDue()
		local weekly = Live.Weekly.moment
		if weeklyEventRunning() and not Director.isActive(weekly) then
			Director.announce(weekly)
		end
		if bigBusy() then
			quietSince = os.clock()
		elseif os.clock() - quietSince >= nextGap then
			nextGap = random:NextNumber(Config.Occasions.Gap / 2, Config.Occasions.Gap * 5)
			local id = pick(true)
			if id then
				Director.announce(id)
				quietSince = os.clock()
			end
		end
	end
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
	upcoming.Name = "UpcomingMoments"
	upcoming.Parent = ReplicatedStorage
	task.spawn(rotateTrend)
	task.spawn(occasionLoop)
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
				-- more players, more going on at once
				local limit = Config.Director.MaxActive + math.floor(count / 2)
				if scheduledCount() < limit then
					local id = pick(false)
					if id then
						Director.spawn(id)
					end
				end
			end
		end
	end)
end

return Director

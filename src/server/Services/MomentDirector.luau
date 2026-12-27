-- Schedules moments and publishes them as Configuration objects the clients render.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Game)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local World = require(script.Parent.World)

local Director = {}
Director.runs = {} :: { any } -- active and recently finished, for judging clips

local random = Random.new()
local nextUid = 0
local deck: { string } = {}
local folder = Instance.new("Folder")

local function isActive(momentId: string): boolean
	local now = workspace:GetServerTimeNow()
	for _, run in Director.runs do
		if run.momentId == momentId and now < run.start + Moments[momentId].duration then
			return true
		end
	end
	return false
end

local function drawCard(): string?
	if #deck == 0 then
		for id in Moments do
			table.insert(deck, id)
		end
		random:Shuffle(deck)
	end
	for index, id in deck do
		if not isActive(id) then
			table.remove(deck, index)
			return id
		end
	end
	return nil
end

function Director.spawn(momentId: string)
	local moment = Moments[momentId]
	nextUid += 1
	local run = {
		uid = nextUid,
		momentId = momentId,
		start = workspace:GetServerTimeNow(),
		origin = World.markers[momentId],
		ending = if random:NextNumber() < 0.5 then "A" else "B",
	}
	table.insert(Director.runs, run)

	local node = Instance.new("Configuration")
	node.Name = tostring(run.uid)
	node:SetAttribute("MomentId", momentId)
	node:SetAttribute("Start", run.start)
	node:SetAttribute("Origin", run.origin)
	node.Parent = folder
	task.delay(moment.payoff, function()
		node:SetAttribute("Ending", run.ending)
	end)
	task.delay(moment.duration, function()
		node:Destroy()
	end)
end

local function activeCount(): number
	return #folder:GetChildren()
end

local function prune()
	local now = workspace:GetServerTimeNow()
	for i = #Director.runs, 1, -1 do
		local run = Director.runs[i]
		if now > run.start + Moments[run.momentId].duration + Config.Camera.MaxClipSeconds then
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
	task.spawn(rotateTrend)
	task.spawn(function()
		while #Players:GetPlayers() == 0 do
			task.wait(0.5)
		end
		task.wait(Config.Director.FirstDelay)
		while true do
			prune()
			if activeCount() < Config.Director.MaxActive and #Players:GetPlayers() > 0 then
				local id = drawCard()
				if id then
					Director.spawn(id)
				end
			end
			task.wait(Config.Director.Interval)
		end
	end)
end

return Director

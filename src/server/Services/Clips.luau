-- Records camera samples per player and judges the clip when recording stops.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Game)
local Net = require(ReplicatedStorage.Shared.Net)
local ClipJudge = require(ReplicatedStorage.Shared.ClipJudge)

local Director = require(script.Parent.MomentDirector)
local World = require(script.Parent.World)
local Stats = require(script.Parent.Stats)
local RateLimit = require(script.Parent.RateLimit)

local Clips = {}

local recordings: { [Player]: { startedAt: number, samples: { ClipJudge.Sample } } } = {}
local held: { [Player]: { any } } = {}
local nextId = 0

local function send(player: Player)
	Net.get("ClipState"):FireClient(player, {
		recording = recordings[player] ~= nil,
		clips = held[player] or {},
	})
end

local function stop(player: Player)
	local recording = recordings[player]
	if not recording then
		return
	end
	recordings[player] = nil

	local result
	if workspace:GetServerTimeNow() - recording.startedAt >= Config.Camera.MinClipSeconds then
		result = ClipJudge.judge(recording.samples, Director.runs, World.isVisible)
	end
	if result then
		nextId += 1
		local list = held[player] or {}
		held[player] = list
		table.insert(list, {
			id = nextId,
			uid = result.uid,
			momentId = result.momentId,
			framing = result.framing,
			hook = result.hook,
			payoff = result.payoff,
			recordedAt = workspace:GetServerTimeNow(),
		})
		while #list > Config.Camera.MaxClipsHeld do
			table.remove(list, 1)
		end
		Stats.funnel(player, 3)
		Net.get("Notice"):FireClient(player, "clip", list[#list])
	else
		Net.get("Notice"):FireClient(player, "toast", "Nothing caught. Keep them inside the frame a bit longer.")
	end
	send(player)
end

local function start(player: Player)
	if recordings[player] then
		return
	end
	local recording = { startedAt = workspace:GetServerTimeNow(), samples = {} }
	recordings[player] = recording
	Stats.funnel(player, 2)
	send(player)
	task.delay(Config.Camera.MaxClipSeconds, function()
		if recordings[player] == recording then
			stop(player)
		end
	end)
end

local function isFiniteCFrame(value: any): boolean
	if typeof(value) ~= "CFrame" then
		return false
	end
	for _, number in { value:GetComponents() } do
		if number ~= number or math.abs(number) > 1e5 then
			return false
		end
	end
	return true
end

local function onSample(player: Player, camera: any, clientTime: any)
	local recording = recordings[player]
	if not recording or not isFiniteCFrame(camera) or type(clientTime) ~= "number" or clientTime ~= clientTime then
		return
	end
	local head = player.Character and player.Character:FindFirstChild("Head") :: BasePart?
	if not head or (camera.Position - head.Position).Magnitude > Config.Camera.MaxCameraOffset then
		return
	end
	if not RateLimit.check(player, "sample", Config.Camera.SampleInterval * 0.6) then
		return
	end
	local now = workspace:GetServerTimeNow()
	local samples = recording.samples
	if #samples >= Config.Camera.MaxClipSeconds / Config.Camera.SampleInterval + 5 then
		return
	end
	-- trust the client's clock only within normal network delay, and never backwards
	local earliest = math.max(now - 0.6, recording.startedAt, samples[#samples] and samples[#samples].time or 0)
	table.insert(samples, { time = math.clamp(clientTime, math.min(earliest, now), now), camera = camera })
end

function Clips.start()
	Net.get("SetRecording").OnServerEvent:Connect(function(player: Player, on: any)
		if on == true then
			if RateLimit.check(player, "record", 1) then
				start(player)
			else
				send(player)
			end
		elseif on == false then
			stop(player)
		end
	end)
	Net.get("CameraSample").OnServerEvent:Connect(onSample)
end

function Clips.take(player: Player, clipId: number): any?
	for index, clip in held[player] or {} do
		if clip.id == clipId then
			table.remove(held[player], index)
			send(player)
			return clip
		end
	end
	return nil
end

function Clips.remove(player: Player)
	recordings[player] = nil
	held[player] = nil
end

return Clips

-- Records camera samples per player and judges the clip when recording stops.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Game)
local Gear = require(ReplicatedStorage.Shared.Config.Gear)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Net = require(ReplicatedStorage.Shared.Net)
local ClipJudge = require(ReplicatedStorage.Shared.ClipJudge)
local Framing = require(ReplicatedStorage.Shared.Framing)

local Data = require(script.Parent.Data)
local Director = require(script.Parent.MomentDirector)
local World = require(script.Parent.World)
local Stats = require(script.Parent.Stats)
local RateLimit = require(script.Parent.RateLimit)
local Props = require(script.Parent.Props)

local Clips = {}

local recordings: { [Player]: any } = {}
local held: { [Player]: { any } } = {}
local nextId = 0

local function byId(list, id)
	for _, entry in list do
		if entry.id == id then
			return entry
		end
	end
	return list[1]
end

function Clips.lens(player: Player): number
	local data = Data.get(player)
	return byId(Gear.Lenses, data and data.lens).fov
end

function Clips.isRecording(player: Player): boolean
	return recordings[player] ~= nil
end

local function maxSeconds(player: Player): number
	local data = Data.get(player)
	return byId(Gear.Cameras, data and data.camera).maxSeconds
end

local function capacity(player: Player): number
	return Config.Camera.MaxClipsHeld + (if player:GetAttribute("Pass_ExtraClips") then 2 else 0)
end

local function send(player: Player)
	Net.get("ClipState"):FireClient(player, {
		recording = recordings[player] ~= nil,
		clips = held[player] or {},
		fov = Clips.lens(player),
		maxSeconds = maxSeconds(player),
	})
end
Clips.send = send

-- how many rivals' heads ended up in this clip
local function photobombers(player: Player, recording: any): { Player }
	local bombers = {}
	for other, frames in recording.bombs do
		if frames >= 5 and other.Parent then
			table.insert(bombers, other)
		end
	end
	return bombers
end

local function stop(player: Player)
	local recording = recordings[player]
	if not recording then
		return
	end
	recordings[player] = nil
	Props.hold(player.Character, nil, "HeldCamera")

	local result
	if workspace:GetServerTimeNow() - recording.startedAt >= Config.Camera.MinClipSeconds then
		result = ClipJudge.judge(recording.samples, Director.runs, World.isVisible, recording.fov)
	end
	if result then
		nextId += 1
		local list = held[player] or {}
		held[player] = list

		local run
		for _, candidate in Director.runs do
			if candidate.uid == result.uid then
				run = candidate
			end
		end
		local bombers = photobombers(player, recording)
		for _, bomber in bombers do
			Stats.add(bomber, "followers", 5, "photobomb")
			Net.get("Notice"):FireClient(bomber, "toast", "📸 You photobombed " .. player.DisplayName .. "! +5 followers")
		end

		-- compact camera path for replays: seconds after the moment started, then the CFrame
		local path = {}
		for _, sample in recording.samples do
			table.insert(path, { sample.time - run.start, sample.camera })
		end
		table.insert(list, {
			id = nextId,
			uid = result.uid,
			momentId = result.momentId,
			framing = result.framing,
			hook = result.hook,
			payoff = result.payoff,
			mashup = run.mashup,
			photobombed = #bombers > 0,
			ending = run.ending,
			origin = run.origin,
			fov = recording.fov,
			path = path,
			recordedAt = workspace:GetServerTimeNow(),
		})
		while #list > capacity(player) do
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
	if recordings[player] or not Data.get(player) then
		return
	end
	local recording = { startedAt = workspace:GetServerTimeNow(), samples = {}, bombs = {}, fov = Clips.lens(player) }
	recordings[player] = recording
	local data = Data.get(player) :: any
	local camera = Props.hold(player.Character, "Camera_" .. data.camera, "HeldCamera")
	if camera and data.lens ~= "Stock" and camera.PrimaryPart then
		Props.weld("Lens_" .. data.lens, camera.PrimaryPart, CFrame.new(0, 0, -0.4), camera)
	end
	Stats.funnel(player, 2)
	send(player)
	task.delay(maxSeconds(player), function()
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

-- a camera may be at head height, or out on the drone the player owns and has in the air
local function allowedOffset(player: Player): number
	local data = Data.get(player)
	if player:GetAttribute("Drone") and data and data.owned.Drone then
		return byId(Gear.Vehicles, "Drone").range + 10
	end
	return Config.Camera.MaxCameraOffset
end

local function onSample(player: Player, camera: any, clientTime: any)
	local recording = recordings[player]
	if not recording or not isFiniteCFrame(camera) or type(clientTime) ~= "number" or clientTime ~= clientTime then
		return
	end
	local head = player.Character and player.Character:FindFirstChild("Head") :: BasePart?
	if not head or (camera.Position - head.Position).Magnitude > allowedOffset(player) then
		return
	end
	if not RateLimit.check(player, "sample", Config.Camera.SampleInterval * 0.6) then
		return
	end
	local now = workspace:GetServerTimeNow()
	local samples = recording.samples
	if #samples >= maxSeconds(player) / Config.Camera.SampleInterval + 5 then
		return
	end
	local last = samples[#samples]
	-- trust the client's clock only within normal network delay, and never backwards
	local earliest = math.max(now - 0.6, recording.startedAt, last and last.time or 0)
	local time = math.clamp(clientTime, math.min(earliest, now), now)
	if last and (camera.Position - last.camera.Position).Magnitude > Config.Camera.MaxCameraSpeed * math.max(time - last.time, 0.2) then
		return
	end
	table.insert(samples, { time = time, camera = camera })

	for _, other in Players:GetPlayers() do
		local otherHead = other ~= player and other.Character and other.Character:FindFirstChild("Head") :: BasePart?
		if otherHead and (otherHead.Position - camera.Position).Magnitude < 20
			and Framing.pointQuality(camera, otherHead.Position, recording.fov) > 0.3 then
			recording.bombs[other] = (recording.bombs[other] or 0) + 1
		end
	end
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
		if clip.id == clipId and Moments[clip.momentId] then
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

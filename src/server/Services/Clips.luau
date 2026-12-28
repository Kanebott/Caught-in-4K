-- Records camera samples per player and judges the clip when recording stops.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Game)
local Gear = require(ReplicatedStorage.Shared.Config.Gear)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Net = require(ReplicatedStorage.Shared.Net)
local Career = require(ReplicatedStorage.Shared.Config.Career)
local ClipJudge = require(ReplicatedStorage.Shared.ClipJudge)
local Framing = require(ReplicatedStorage.Shared.Framing)
local SceneJudge = require(ReplicatedStorage.Shared.SceneJudge)
local EconomyMath = require(ReplicatedStorage.Shared.Logic.Economy)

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
-- other services say what is out there to be filmed: (recorder, camera) -> things with a position
local sources: { (Player, CFrame) -> { any } } = {}

function Clips.addSource(source: (Player, CFrame) -> { any })
	table.insert(sources, source)
end

-- everything framed and not behind a wall gets counted towards the scene rating
local function look(player: Player, recording: any, camera: CFrame)
	for _, source in sources do
		for _, thing in source(player, camera) do
			local quality = Framing.pointQuality(camera, thing.position, recording.fov)
			if quality > 0 and (thing.seen or World.isVisible(camera.Position, thing.position)) then
				SceneJudge.see(recording.seen, thing, quality)
			end
		end
	end
end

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
	local data = Data.get(player)
	return byId(Career.Cards, data and data.card).clips + (if player:GetAttribute("Pass_ExtraClips") then 2 else 0)
end

local function send(player: Player)
	Net.get("ClipState"):FireClient(player, {
		recording = recordings[player] ~= nil,
		clips = held[player] or {},
		fov = Clips.lens(player),
		maxSeconds = maxSeconds(player),
		capacity = capacity(player),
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

	if workspace:GetServerTimeNow() - recording.startedAt < Config.Camera.MinClipSeconds or #recording.samples < 2 then
		Net.get("Notice"):FireClient(player, "toast", "Too short. Hold it for a couple of seconds.")
		send(player)
		return
	end

	-- every clip is judged; a scripted moment in the frame makes it a moment clip
	local result = ClipJudge.judge(recording.samples, Director.runs, World.isVisible, recording.fov)
	local points, rating, title, labels, signature = SceneJudge.rate(recording.seen)
	nextId += 1
	local list = held[player] or {}
	held[player] = list

	local run
	for _, candidate in Director.runs do
		if result and candidate.uid == result.uid then
			run = candidate
		end
	end
	local bombers = photobombers(player, recording)
	for _, bomber in bombers do
		Stats.add(bomber, "followers", 5, "photobomb")
		Net.get("Notice"):FireClient(bomber, "toast", "📸 You photobombed " .. player.DisplayName .. "! +5 Clout")
	end

	-- compact camera path for replays: seconds after the moment (or clip) started, then the CFrame
	local from = if run then run.start else recording.startedAt
	local path = {}
	for _, sample in recording.samples do
		table.insert(path, { sample.time - from, sample.camera })
	end
	local first = recording.samples[1].camera.Position
	local clip: any = {
		id = nextId,
		points = points,
		rating = rating,
		title = title,
		labels = labels,
		signature = `{signature}@{math.floor(first.X / 40)},{math.floor(first.Z / 40)}`,
		photobombed = #bombers > 0,
		origin = CFrame.new(first),
		fov = recording.fov,
		path = path,
		recordedAt = workspace:GetServerTimeNow(),
	}
	if result and run then
		clip.uid = result.uid
		clip.momentId = result.momentId
		clip.title = Moments[result.momentId].title
		clip.framing = result.framing
		clip.hook = result.hook
		clip.payoff = result.payoff
		clip.mashup = run.mashup
		clip.variant = run.variant
		clip.cast = run.cast
		clip.ending = run.ending
		clip.origin = run.origin
	end
	clip.night = ReplicatedStorage:GetAttribute("Night") == true
	table.insert(list, clip)
	Stats.funnel(player, 3)
	Net.get("Notice"):FireClient(player, "clip", clip)
	send(player)
end

local function start(player: Player)
	if recordings[player] or not Data.get(player) then
		return
	end
	if #(held[player] or {}) >= capacity(player) then
		Net.get("Notice"):FireClient(player, "toast", "💾 SD card full. Upload a clip or buy a bigger card.")
		send(player)
		return
	end
	local recording = { startedAt = workspace:GetServerTimeNow(), samples = {}, bombs = {}, seen = {}, fov = Clips.lens(player) }
	recordings[player] = recording
	local data = Data.get(player) :: any
	local camera = Props.hold(player.Character, "Gear_" .. data.camera, "HeldCamera")
		or Props.hold(player.Character, "Camera_" .. data.camera, "HeldCamera")
	if camera and data.lens ~= "Stock" and camera.PrimaryPart then
		if not Props.weld("Gear_" .. data.lens, camera.PrimaryPart, CFrame.new(0, 0, -0.4), camera) then
			Props.weld("Lens_" .. string.gsub(data.lens, "^Lens", ""), camera.PrimaryPart, CFrame.new(0, 0, -0.4), camera)
		end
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
	look(player, recording, camera)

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
		if clip.id == clipId and EconomyMath.sendable(clip, Moments) then
			table.remove(held[player], index)
			send(player)
			return clip
		end
	end
	return nil
end

-- throw a clip away to make room on the card
function Clips.discard(player: Player, clipId: number)
	for index, clip in held[player] or {} do
		if clip.id == clipId then
			table.remove(held[player], index)
			break
		end
	end
	send(player)
end

function Clips.remove(player: Player)
	recordings[player] = nil
	held[player] = nil
end

return Clips

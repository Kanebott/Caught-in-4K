--[[
Townspeople. The server decides what each one does; clients only interpolate.
Behaviours (they feed each other):
 1 wander  2 sit  3 chat  4 snack  5 feedPigeons  6 chasePigeons  7 jog  8 busk
 9 watch (gathers at buskers and moments)  10 cheer  11 selfie  12 sweep (removes peels)
 13 walkDog  14 slip (on a peel)  15 laugh (at a slip)  16 flee (from a horn)
 17 grumpy (pigeons nearby)  18 pose (when a player films them)
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Config = require(ReplicatedStorage.Shared.Config.Game)
local Crowd = require(ReplicatedStorage.Shared.Crowd)
local Layout = require(ReplicatedStorage.Shared.Config.World)

local Data = require(script.Parent.Data)
local Director = require(script.Parent.MomentDirector)
local Progress = require(script.Parent.Progress)
local Clips = require(script.Parent.Clips)
local Pages = require(script.Parent.Pages)
local RateLimit = require(script.Parent.RateLimit)
local Props = require(script.Parent.Props)

local Npcs = {}

local COUNT = Config.Crowd.Townsfolk
local AREA = 170 * ((Layout.info and Layout.info.Scale) or 1)
local WALK = 7

local random = Random.new()
local folder = Instance.new("Folder")
local npcs: { any } = {}
local peels: { any } = {}
local pigeonSpot: { position: Vector3, untilTime: number }? = nil

local function now(): number
	return workspace:GetServerTimeNow()
end

local function position(npc): Vector3
	local alpha = if npc.duration > 0 then math.clamp((now() - npc.start) / npc.duration, 0, 1) else 1
	return npc.from:Lerp(npc.to, alpha)
end

local function set(npc, behaviour: string, to: Vector3?, speed: number?, hold: number?)
	local from = position(npc)
	to = to or from
	npc.from, npc.to = from, to
	npc.start = now()
	npc.duration = if speed then (to - from).Magnitude / speed else 0
	npc.behaviour = behaviour
	npc.busyUntil = npc.start + npc.duration + (hold or 0)
	local node = npc.node
	node:SetAttribute("From", from)
	node:SetAttribute("To", to)
	node:SetAttribute("Start", npc.start)
	node:SetAttribute("Duration", npc.duration)
	node:SetAttribute("Behaviour", behaviour)
end

local function randomPoint(): Vector3
	return Vector3.new(random:NextNumber(-AREA, AREA), 0, random:NextNumber(-AREA, AREA))
end

local function near(point: Vector3, radius: number, except: any?): { any }
	local found = {}
	for _, other in npcs do
		if other ~= except and (position(other) - point).Magnitude < radius then
			table.insert(found, other)
		end
	end
	return found
end

local function around(point: Vector3, distance: number): Vector3
	local angle = random:NextNumber(0, math.pi * 2)
	return point + Vector3.new(math.cos(angle) * distance, 0, math.sin(angle) * distance)
end

local function choose(npc)
	local here = position(npc)
	if npc.role == "Janitor" and #peels > 0 then
		local peel = peels[1]
		set(npc, "sweep", peel.position, WALK, 1.5)
		npc.onArrive = function()
			local index = table.find(peels, peel)
			if index then
				table.remove(peels, index)
				peel.node:Destroy()
			end
		end
		return
	end
	if npc.role == "Busker" then
		set(npc, "busk", nil, nil, 20)
		for _, other in near(here, 45, npc) do
			if other.role ~= "Busker" and random:NextNumber() < 0.6 then
				set(other, "watch", around(here, 7), WALK, 8)
				other.onArrive = function()
					set(other, "cheer", nil, nil, 4)
				end
			end
		end
		return
	end
	if pigeonSpot and now() < pigeonSpot.untilTime and (here - pigeonSpot.position).Magnitude < 40 then
		if npc.role == "Kid" then
			set(npc, "chasePigeons", around(pigeonSpot.position, 3), WALK * 2, 2)
			return
		elseif random:NextNumber() < 0.3 then
			set(npc, "grumpy", nil, nil, 3)
			return
		end
	end

	local roll = random:NextInteger(1, 9)
	if roll == 1 then
		set(npc, "sit", nil, nil, random:NextNumber(5, 10))
	elseif roll == 2 then
		local other = near(here, 30, npc)[1]
		if other and other.busyUntil < now() + 2 then
			local spot = position(other)
			set(npc, "chat", around(spot, 3), WALK, 7)
			set(other, "chat", spot, nil, 7)
		else
			set(npc, "wander", randomPoint(), WALK, 1)
		end
	elseif roll == 3 then
		set(npc, "snack", around(Vector3.new(120, 0, -20) * ((Layout.info and Layout.info.Scale) or 1), 6), WALK, 4)
	elseif roll == 4 then
		set(npc, "feedPigeons", nil, nil, 8)
		pigeonSpot = { position = here, untilTime = now() + 12 }
	elseif roll == 5 then
		set(npc, "jog", randomPoint(), WALK * 1.8, 0.5)
	elseif roll == 6 then
		set(npc, "selfie", nil, nil, 4)
	elseif roll == 7 then
		set(npc, "walkDog", randomPoint(), WALK * 0.8, 1)
	else
		-- curious: head over to whatever is happening
		for _, run in Director.runs do
			local t = now() - run.start
			if t < Moments[run.momentId].payoff and (run.origin.Position - here).Magnitude < 70 then
				set(npc, "watch", around(run.origin.Position, 22), WALK, 8)
				return
			end
		end
		set(npc, "wander", randomPoint(), WALK, 2)
	end
end

local function slip(npc, peel)
	local index = table.find(peels, peel)
	if not index then
		return
	end
	table.remove(peels, index)
	peel.node:Destroy()
	set(npc, "slip", nil, nil, 10)
	-- the slip is a real, filmable moment
	Director.spawn("BananaSlip", CFrame.new(peel.position))
	for _, other in near(peel.position, 25, npc) do
		set(other, "laugh", nil, nil, 4)
	end
	if peel.owner and peel.owner.Parent then
		Pages.toast(peel.owner, "🍌 Someone slipped on your peel. Film it!")
	end
end

local function tick()
	for _, npc in npcs do
		local here = position(npc)
		if npc.behaviour ~= "slip" then
			for _, peel in peels do
				if npc.role ~= "Janitor" and (here - peel.position).Magnitude < 2.5 then
					slip(npc, peel)
					break
				end
			end
		end
		if now() >= npc.start + npc.duration and npc.onArrive then
			local arrive = npc.onArrive
			npc.onArrive = nil
			arrive()
		end
		if now() >= npc.busyUntil then
			choose(npc)
		end
	end
	-- players holding a camera get poses
	for _, player in Players:GetPlayers() do
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root and Clips.isRecording(player) then
			for _, npc in near(Vector3.new(root.Position.X, 0, root.Position.Z), 18) do
				if npc.behaviour == "wander" or npc.behaviour == "sit" then
					set(npc, "pose", nil, nil, 3)
				end
			end
		end
	end
end

local function rootPosition(player: Player): Vector3?
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	return root and Vector3.new(root.Position.X, 0, root.Position.Z)
end

-- harmless tools that start chain reactions
local function useTool(player: Player, tool: any): string?
	local here = rootPosition(player)
	if not here or not Data.get(player) or not RateLimit.check(player, "tool", 6) then
		return "Your tools are cooling down."
	end
	local ahead = here + (player.Character :: Model):GetPivot().LookVector * Vector3.new(6, 0, 6)
	local held = if tool == "horn" then "Tool_AirHorn" elseif tool == "pigeons" then "Tool_BirdSeed" else nil
	if held then
		local character = player.Character
		Props.hold(character, held, "HeldTool")
		task.delay(1.5, Props.hold, character, nil, "HeldTool")
	end
	if tool == "banana" then
		local node = Instance.new("Configuration")
		node.Name = "Peel"
		node:SetAttribute("Position", ahead)
		node.Parent = ReplicatedStorage:FindFirstChild("Peels")
		local peel = { position = ahead, owner = player, node = node }
		table.insert(peels, peel)
		if #peels > 8 then
			table.remove(peels, 1).node:Destroy()
		end
		-- the nearest passer-by does not look where they are going
		local victim = near(ahead, 40)[1]
		if victim and victim.role ~= "Janitor" then
			set(victim, "wander", ahead, WALK, 0)
		end
		return "🍌 Peel dropped."
	elseif tool == "pigeons" then
		if Director.isActive("PigeonStorm") then
			return "The pigeons are busy."
		end
		pigeonSpot = { position = ahead, untilTime = now() + 15 }
		Director.spawn("PigeonStorm", CFrame.new(ahead))
		return "🐦 Pigeons incoming!"
	elseif tool == "horn" then
		if Director.isActive("HornScare") then
			return "Your ears are still ringing."
		end
		local scared = near(here, 30)
		for _, npc in scared do
			set(npc, "flee", position(npc) + (position(npc) - here).Unit * Vector3.new(30, 0, 30), WALK * 2.5, 1)
		end
		Director.spawn("HornScare", CFrame.new(ahead))
		return "📢 HONK!"
	end
	return nil
end

-- small good deeds: a balloon or wallet pops up, whoever grabs it first helps
local function helpLoop()
	while true do
		task.wait(35)
		if #Players:GetPlayers() > 0 then
			local balloon = random:NextNumber() < 0.5
			local part = Instance.new("Part")
			part.Name = "Helpable"
			part.Anchored = true
			part.CanCollide = false
			part.CanQuery = false
			part.Shape = if balloon then Enum.PartType.Ball else Enum.PartType.Block
			part.Size = if balloon then Vector3.new(3, 3, 3) else Vector3.new(1.5, 0.4, 1)
			part.Color = if balloon then Color3.fromRGB(235, 70, 90) else Color3.fromRGB(120, 80, 50)
			part.Position = randomPoint() * 0.6 + Vector3.new(0, if balloon then 6 else 0.5, 0)
			local prompt = Instance.new("ProximityPrompt")
			prompt.ActionText = if balloon then "Catch the balloon" else "Return the wallet"
			prompt.ObjectText = "Help someone"
			prompt.MaxActivationDistance = 10
			prompt.Parent = part
			local taken = false
			prompt.Triggered:Connect(function(player)
				if taken then
					return
				end
				taken = true
				part:Destroy()
				Progress.help(player, 3)
				Pages.toast(player, "💛 +1 reputation, +3 Clout")
			end)
			part.Parent = workspace
			task.delay(30, function()
				part:Destroy()
			end)
		end
	end
end

-- how much of a scene each thing a townsperson can be doing is worth
local SPECTACLE = {
	slip = { 45, "Someone wiping out" }, flee = { 30, "People running for their lives" },
	chasePigeons = { 18, "A kid chasing pigeons" }, busk = { 15, "A street performance" }, grumpy = { 15, "A very grumpy local" },
	cheer = { 12, "A cheering crowd" }, laugh = { 12, "People cracking up" }, feedPigeons = { 10, "Pigeon feeding time" },
	walkDog = { 10, "Dog walkies" }, selfie = { 8, "Selfie time" }, jog = { 8, "A jogger" }, pose = { 8, "Someone posing for you" },
	sweep = { 6, "The clean-up" }, chat = { 5, "A gossip" }, watch = { 5, "Rubberneckers" },
}

local function onScreen(): { any }
	local things = {}
	for _, npc in npcs do
		local spectacle = SPECTACLE[npc.behaviour]
		table.insert(things, {
			key = npc.node.Name, kind = if spectacle then npc.behaviour else "townsfolk",
			wild = if spectacle then spectacle[1] else 4, label = if spectacle then spectacle[2] else "A passer-by",
			position = position(npc) + Vector3.new(0, 3, 0),
		})
	end
	return things
end

function Npcs.start()
	Clips.addSource(onScreen)
	folder.Name = "Npcs"
	folder.Parent = ReplicatedStorage
	local peelFolder = Instance.new("Folder")
	peelFolder.Name = "Peels"
	peelFolder.Parent = ReplicatedStorage

	local models = ReplicatedStorage:FindFirstChild("Assets") and ReplicatedStorage.Assets:FindFirstChild("Models")
	local life = models and models:FindFirstChild("CityLife")
	local people = life and (require(life :: ModuleScript) :: any).People
	local roles = { "Busker", "Busker", "Janitor", "Janitor", "Kid", "Kid", "Kid" }
	for i = 1, COUNT do
		local node = Instance.new("Configuration")
		node.Name = "Npc" .. i
		local role = roles[i] or "Townie"
		node:SetAttribute("Role", role)
		-- townies and kids wear the cast; buskers and janitors keep their work clothes
		if people and (role == "Townie" or role == "Kid") then
			node:SetAttribute("Look", Crowd.person(people, i))
		end
		local start = randomPoint()
		local npc = { node = node, role = roles[i] or "Townie", from = start, to = start, start = now(), duration = 0, busyUntil = 0, behaviour = "wander" }
		set(npc, "wander", nil, nil, random:NextNumber(0, 4))
		node.Parent = folder
		table.insert(npcs, npc)
	end

	Pages.action("tool", function(player, tool)
		return useTool(player, tool)
	end)
	task.spawn(function()
		while true do
			task.wait(0.25)
			tick()
		end
	end)
	task.spawn(helpLoop)
end

return Npcs

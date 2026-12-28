-- play(name) is flat; play(name, position) is heard from that spot, up to about 120 studs.
-- play.loop(name, parent) returns a looping Sound, or nil. Ids of 0 stay silent.
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")

local ids = require(ReplicatedStorage:WaitForChild("Assets"):WaitForChild("SoundIds"))

local RANGE = 120

local UNTIL_UPLOADED = {
	CoinTick = "Coins", Swipe = "Whoosh", LikePop = "Sparkle", PetPop = "Sparkle", TradeDone = "Confetti", QuestDone = "Confetti",
	SubwayTravel = "Whoosh", BigWin = "Firework", Rebirth = "Firework", Fuse = "Electric", EggShake = "Step", EggCrack = "BrickBurst",
}

local function make(name: string): Sound?
	local id = ids[name]
	if (not id or id == 0) and UNTIL_UPLOADED[name] then
		id = ids[UNTIL_UPLOADED[name]]
	end
	if not id or id == 0 then
		return nil
	end
	local sound = Instance.new("Sound")
	sound.SoundId = "rbxassetid://" .. id
	return sound
end

local function play(name: string, position: Vector3?)
	local sound = make(name)
	if not sound then
		return
	end
	if position then
		local at = Instance.new("Attachment")
		at.WorldPosition = position
		sound.RollOffMode = Enum.RollOffMode.InverseTapered
		sound.RollOffMinDistance = 12
		sound.RollOffMaxDistance = RANGE
		sound.Parent = at
		at.Parent = workspace.Terrain
		sound:Play()
		Debris:AddItem(at, 8)
	else
		SoundService:PlayLocalSound(sound)
		Debris:AddItem(sound, 8)
	end
end

local Sound = {}

function Sound.loop(name: string, parent: Instance): Sound?
	local sound = make(name)
	if sound then
		sound.Looped = true
		sound.Volume = 0.35
		sound.Parent = parent
		sound:Play()
	end
	return sound
end

return setmetatable(Sound, {
	__call = function(_, name: string, position: Vector3?)
		play(name, position)
	end,
})

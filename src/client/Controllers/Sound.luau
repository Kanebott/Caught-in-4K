local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")

local ids = require(ReplicatedStorage:WaitForChild("Assets"):WaitForChild("SoundIds"))
local cache: { [string]: Sound } = {}

return function(name: string)
	local id = ids[name]
	if not id or id == 0 then
		return
	end
	local sound = cache[name]
	if not sound then
		sound = Instance.new("Sound")
		sound.SoundId = "rbxassetid://" .. id
		sound.Parent = SoundService
		cache[name] = sound
	end
	SoundService:PlayLocalSound(sound)
end

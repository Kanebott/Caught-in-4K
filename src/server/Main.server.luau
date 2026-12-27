local Players = game:GetService("Players")

local Services = script.Parent.Services
local World = require(Services.World)
local Director = require(Services.MomentDirector)
local Stats = require(Services.Stats)
local Clips = require(Services.Clips)
local Upload = require(Services.Upload)

World.build()
Stats.start()
Director.start()
Clips.start()
Upload.start()

local function onPlayer(player: Player)
	Stats.add(player)
end
Players.PlayerAdded:Connect(onPlayer)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayer, player)
end
Players.PlayerRemoving:Connect(function(player)
	Clips.remove(player)
	Upload.remove(player)
	Stats.remove(player)
end)

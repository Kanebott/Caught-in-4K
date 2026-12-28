local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")

local Config = require(ReplicatedStorage.Shared.Config.Game)
local Services = script.Parent.Services
local World = require(Services.World)
local Data = require(Services.Data)
local Pages = require(Services.Pages)
local Director = require(Services.MomentDirector)
local Stats = require(Services.Stats)
local Clips = require(Services.Clips)
local Upload = require(Services.Upload)
local Progress = require(Services.Progress)
local Rivals = require(Services.Rivals)
local Npcs = require(Services.Npcs)
local Economy = require(Services.Economy)
local Vehicles = require(Services.Vehicles)
local Homes = require(Services.Homes)
local Shop = require(Services.Shop)
local Trading = require(Services.Trading)
local Flex = require(Services.Flex)
local LiveConfig = require(Services.LiveConfig)
local Spotter = require(Services.Spotter)
local DayNight = require(Services.DayNight)
local Feed = require(Services.Feed)
local MapRaster = require(Services.MapRaster)
local Collection = require(Services.Collection)
local Boards = require(Services.Boards)
local Subway = require(Services.Subway)
local StripStuds = require(ReplicatedStorage.Shared.StripStuds)
local Career = require(ReplicatedStorage.Shared.Config.Career)

-- the city, the remotes and everything that listens for a loaded profile come first
-- nobody spawns before there is ground to stand on (the city builds over several frames)
Players.CharacterAutoLoads = false
StarterPlayer.CharacterWalkSpeed = Config.Player.WalkSpeed
World.build()
StripStuds.watch(workspace)
Players.CharacterAutoLoads = true
for _, player in Players:GetPlayers() do
	task.spawn(player.LoadCharacter, player)
end
Pages.start()
Data.loaded:Connect(function(player)
	Stats.setup(player)
	Clips.send(player)
end)
Collection.start() -- before Shop, so redeemed perks reach it
Shop.start()
Trading.start()
Director.start()
Clips.start()
Upload.start()
Progress.start()
Rivals.start()
Npcs.start()
Spotter.start()
DayNight.start()
Feed.start()
MapRaster.start()
Boards.start()
Subway.start()
-- scanners hear about big moments first
Director.radarLead = function(player)
	local data = Data.get(player)
	local pro = if player:GetAttribute("Pass_RadarPro") then 10 else 0
	for _, radar in Career.Radars do
		if data and radar.id == data.radar then
			return radar.lead + pro
		end
	end
	return pro
end
Economy.start()
Homes.start()
Flex.start()
LiveConfig.start()
Data.start()

Players.PlayerRemoving:Connect(function(player)
	Trading.remove(player)
	Collection.remove(player)
	Boards.remove(player)
	Subway.remove(player)
	Clips.remove(player)
	Upload.remove(player)
	Rivals.remove(player)
	Vehicles.remove(player)
	Homes.remove(player)
	Flex.remove(player)
	Stats.remove(player)
	Data.release(player)
end)

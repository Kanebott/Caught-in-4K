--[[
Change numbers without restarting servers: write a table to the DataStore
"LiveConfig" key "v1", for example { Score = { TrendBonus = 2 } }. Only numbers
and booleans that already exist in Config/Game can be overridden.
(Roblox also offers Configs/Experiments for this; check Creator Hub.)
]]
local DataStoreService = game:GetService("DataStoreService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Game)

local LiveConfig = {}

local function merge(target: any, patch: any)
	for key, value in patch do
		local current = target[key]
		if type(current) == "table" and type(value) == "table" then
			merge(current, value)
		elseif type(current) == type(value) and (type(value) == "number" or type(value) == "boolean") then
			target[key] = value
		end
	end
end

function LiveConfig.start()
	task.spawn(function()
		while true do
			local ok, patch = pcall(function()
				return DataStoreService:GetDataStore("LiveConfig"):GetAsync("v1")
			end)
			if ok and type(patch) == "table" then
				merge(Config, patch)
			end
			task.wait(60)
		end
	end)
end

return LiveConfig

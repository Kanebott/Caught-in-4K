--[[
Saving with a session lock. One key per player: { data, lock = { job, at } }.
If a profile cannot be loaded in a live game the player is asked to rejoin rather
than given an empty profile that would overwrite the real one.
]]
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Profile = require(ReplicatedStorage.Shared.Logic.Profile)

local Data = {}

local LOCK_EXPIRES = 180
local AUTOSAVE = 60

local store: DataStore?
local profiles: { [Player]: any } = {}
local ephemeral: { [Player]: boolean } = {}
local loaded = Instance.new("BindableEvent")
Data.loaded = loaded.Event

local function key(userId: number): string
	return "player_" .. userId
end

local function retry<T>(run: () -> T): (boolean, T?)
	for attempt = 1, 3 do
		local ok, result = pcall(run)
		if ok then
			return true, result
		end
		warn("DataStore: " .. tostring(result))
		task.wait(2 ^ attempt)
	end
	return false, nil
end

local function lockedElsewhere(record: any): boolean
	local lock = record and record.lock
	return lock ~= nil and lock.job ~= game.JobId and os.time() - lock.at < LOCK_EXPIRES
end

local function load(player: Player)
	local data
	if store then
		for attempt = 1, 4 do
			local busy = false
			local ok, record = retry(function()
				return (store :: DataStore):UpdateAsync(key(player.UserId), function(old)
					busy = lockedElsewhere(old)
					if busy then
						return nil
					end
					old = old or {}
					old.lock = { job = game.JobId, at = os.time() }
					return old
				end)
			end)
			if ok and not busy and record then
				data = record.data or Profile.new(os.time())
				break
			end
			if not ok then
				break
			end
			task.wait(5 * attempt)
		end
	end
	if not data then
		if not RunService:IsStudio() then
			player:Kick("Your save could not be loaded safely. Please rejoin in a minute.")
			return
		end
		warn("Data: playing without saving (enable Studio access to API services to test saves).")
		ephemeral[player] = true
		data = Profile.new(os.time())
	end
	if not player.Parent then
		return
	end
	Profile.migrate(data, os.time())
	data.userId = player.UserId
	data.stats.sessions += 1
	profiles[player] = data
	loaded:Fire(player, data)
end

function Data.get(player: Player): any?
	return profiles[player]
end

-- true when the write reached the store (or saving is off in Studio)
function Data.save(player: Player, release: boolean?): boolean
	local data = profiles[player]
	if not data then
		return false
	end
	if ephemeral[player] or not store then
		return RunService:IsStudio()
	end
	local lost = false
	local ok = retry(function()
		return (store :: DataStore):UpdateAsync(key(player.UserId), function(old)
			if lockedElsewhere(old) then
				lost = true
				return nil
			end
			return { data = data, lock = if release then nil else { job = game.JobId, at = os.time() } }
		end)
	end)
	return ok and not lost
end

function Data.start()
	local ok, result = pcall(function()
		return DataStoreService:GetDataStore("Profiles_v1")
	end)
	store = ok and result or nil

	Players.PlayerAdded:Connect(load)
	for _, player in Players:GetPlayers() do
		task.spawn(load, player)
	end

	task.spawn(function()
		while true do
			task.wait(AUTOSAVE)
			for player in profiles do
				task.spawn(Data.save, player)
			end
		end
	end)

	game:BindToClose(function()
		local pending = 0
		for player in profiles do
			pending += 1
			task.spawn(function()
				Data.save(player, true)
				pending -= 1
			end)
		end
		while pending > 0 do
			task.wait(0.2)
		end
	end)
end

-- call after every other service has finished with a leaving player
function Data.release(player: Player)
	Data.save(player, true)
	profiles[player] = nil
	ephemeral[player] = nil
end

return Data

-- What the server last told us about our clips.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Net = require(ReplicatedStorage.Shared.Net)

local State = {}
State.recording = false
State.clips = {} :: { any }
State.viewfinder = false

local changed = Instance.new("BindableEvent")
State.changed = changed.Event

function State.fire()
	changed:Fire()
end

function State.start()
	Net.get("ClipState").OnClientEvent:Connect(function(data)
		State.recording = data.recording
		State.clips = data.clips
		changed:Fire()
	end)
end

return State

-- What the server last told us about our clips.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Net = require(ReplicatedStorage.Shared.Net)

local State = {}
State.recording = false
State.clips = {} :: { any }
State.viewfinder = false
State.fov = 50
State.maxSeconds = 12
State.target = nil :: Vector3? -- a place picked on the map

local changed = Instance.new("BindableEvent")
State.changed = changed.Event

function State.fire()
	changed:Fire()
end

function State.start()
	Net.get("ClipState").OnClientEvent:Connect(function(data)
		State.recording = data.recording
		State.clips = data.clips
		State.fov = data.fov
		State.maxSeconds = data.maxSeconds
		changed:Fire()
	end)
end

return State

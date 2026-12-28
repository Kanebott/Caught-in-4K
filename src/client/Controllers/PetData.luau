-- The last picture of the player's pets, index and rebirth that the server sent.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)

local PetData = {}
PetData.data = nil :: any

local changed = Instance.new("BindableEvent")
PetData.changed = changed.Event

function PetData.start()
	Net.get("Collection").OnClientEvent:Connect(function(data)
		PetData.data = data
		changed:Fire()
	end)
	Net.get("Action"):FireServer("collection")
end

return PetData

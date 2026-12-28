-- Every remote is declared here. The server creates them, the client waits for them.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local remotes = {
	SetRecording = "RemoteEvent", -- client: boolean
	CameraSample = "UnreliableRemoteEvent", -- client: CFrame, serverTime
	Upload = "RemoteEvent", -- client: clipId, caption
	ClipState = "RemoteEvent", -- server: { recording, clips }
	Notice = "RemoteEvent", -- server: kind, payload
	Query = "RemoteFunction", -- client: page -> { title, rows }
	Action = "RemoteEvent", -- client: action, argument
	Collection = "RemoteEvent", -- server: pets, index and rebirth of this player
	Trade = "RemoteEvent", -- server: the open trade, or nil when it is over
	MapImage = "RemoteFunction", -- client asks once; server: the painted map (run-length colours)
}

local Net = {}
local folder: Folder

if RunService:IsServer() then
	folder = Instance.new("Folder")
	folder.Name = "Net"
	for name, className in remotes do
		local remote = Instance.new(className)
		remote.Name = name
		remote.Parent = folder
	end
	folder.Parent = ReplicatedStorage
else
	folder = ReplicatedStorage:WaitForChild("Net") :: Folder
end

function Net.get(name: string): any
	return folder:WaitForChild(name)
end

return Net

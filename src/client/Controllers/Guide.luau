-- A beam from the player to the next goal: nearest moment, or the Wi-Fi spot when holding a clip.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local State = require(script.Parent.State)
local MomentRenderer = require(script.Parent.MomentRenderer)

local Guide = {}
local player = Players.LocalPlayer

function Guide.start()
	local terrain = workspace.Terrain
	local from = Instance.new("Attachment")
	local to = Instance.new("Attachment")
	from.Parent, to.Parent = terrain, terrain
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = from, to
	beam.FaceCamera = true
	beam.Width0, beam.Width1 = 0.5, 0.5
	beam.Transparency = NumberSequence.new(0.35)
	beam.Parent = terrain

	RunService.RenderStepped:Connect(function()
		local rootPart = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local target: Vector3?
		-- a place picked on the map comes first, until you get there
		if rootPart and State.target and (State.target - rootPart.Position).Magnitude < 40 then
			State.target = nil
		end
		if rootPart and not State.viewfinder then
			if State.target then
				target = State.target
				beam.Color = ColorSequence.new(Color3.fromRGB(190, 110, 255))
			elseif #State.clips > 0 then
				local spots = ReplicatedStorage:FindFirstChild("UploadSpots")
				local best = math.huge
				for _, spot in spots and spots:GetChildren() or {} do
					local position = (spot :: Vector3Value).Value
					local distance = (position - rootPart.Position).Magnitude
					if distance < best then
						best, target = distance, position
					end
				end
				beam.Color = ColorSequence.new(Color3.fromRGB(255, 205, 80))
			else
				local best = math.huge
				for _, run in MomentRenderer.active do
					local distance = (run.origin.Position - rootPart.Position).Magnitude
					if distance < best then
						best, target = distance, run.origin.Position
					end
				end
				beam.Color = ColorSequence.new(Color3.fromRGB(255, 205, 80))
			end
		end
		if rootPart and target and (target - rootPart.Position).Magnitude > 16 then
			from.WorldPosition = rootPart.Position - Vector3.new(0, 2, 0)
			to.WorldPosition = target + Vector3.new(0, 1, 0)
			beam.Enabled = true
		else
			beam.Enabled = false
		end
	end)
end

return Guide

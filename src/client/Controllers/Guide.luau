-- A beam from the player to the next goal: your waypoint, the Newsroom when holding a clip, or the nearest moment.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Layout = require(ReplicatedStorage.Shared.Config.World)
local Route = require(ReplicatedStorage.Shared.Route)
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

	local path: { Vector3 } = {}
	local pathFor: Vector3?
	local pathAt = 0
	-- the next corner of the road route towards `goal`
	local function along(from: Vector3, goal: Vector3): Vector3
		local roads = Layout.info and Layout.info.Roads
		if pathFor ~= goal or os.clock() - pathAt > 1 then
			pathFor, pathAt = goal, os.clock()
			path = Route.find(roads, from, goal)
		end
		while #path > 1 and ((path[1] - from) * Vector3.new(1, 0, 1)).Magnitude < 40 do
			table.remove(path, 1)
		end
		return Vector3.new(path[1].X, if #path > 1 then from.Y - 2 else goal.Y, path[1].Z)
	end

	RunService.RenderStepped:Connect(function()
		local rootPart = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local target: Vector3?
		-- a place picked on the map comes first, until you get there
		if rootPart and State.target and ((State.target - rootPart.Position) * Vector3.new(1, 0, 1)).Magnitude < 40 then
			State.target = nil
		end
		if rootPart and not State.viewfinder then
			if State.target then
				target = along(rootPart.Position, State.target)
				beam.Color = ColorSequence.new(Color3.fromRGB(190, 110, 255))
			elseif #State.clips > 0 then
				local newsroom = ReplicatedStorage:GetAttribute("Newsroom")
				target = newsroom and along(rootPart.Position, newsroom)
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

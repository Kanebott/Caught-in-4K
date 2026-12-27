-- Flies the viewfinder camera away from the character, inside the owned drone's range.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local sound = require(script.Parent.Sound)

local Drone = {}
local player = Players.LocalPlayer
local SPEED = 45
local connection: RBXScriptConnection?
local hum: Sound?

function Drone.setFlying(flying: boolean)
	local camera = workspace.CurrentCamera
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local head = character and character:FindFirstChild("Head") :: BasePart?
	if not flying or not head or not humanoid then
		if connection then
			connection:Disconnect()
			connection = nil
			if hum then
				hum:Destroy()
				hum = nil
			end
			local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if root then
				root.Anchored = false
			end
			UserInputService.MouseBehavior = Enum.MouseBehavior.Default
			camera.CameraType = Enum.CameraType.Custom
		end
		return
	end
	if connection then
		return
	end
	local position = head.Position + Vector3.new(0, 8, 0)
	local _, yaw = camera.CFrame:ToOrientation()
	local pitch = -0.2
	camera.CameraType = Enum.CameraType.Scriptable
	hum = sound.loop("Drone", camera)
	connection = RunService.RenderStepped:Connect(function(delta)
		-- look: right mouse drag, right stick or a second finger; move: WASD / thumbstick, E up, C down
		local look = UserInputService:GetMouseDelta()
		if UserInputService:IsMouseButtonPressed(Enum.UserInputType.MouseButton2) then
			UserInputService.MouseBehavior = Enum.MouseBehavior.LockCurrentPosition
			yaw -= look.X * 0.005
			pitch = math.clamp(pitch - look.Y * 0.005, -1.4, 1.4)
		else
			UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		end
		local turn = CFrame.fromOrientation(pitch, yaw, 0)
		local move = humanoid.MoveDirection
		local lift = (if UserInputService:IsKeyDown(Enum.KeyCode.E) then 1 else 0)
			- (if UserInputService:IsKeyDown(Enum.KeyCode.C) then 1 else 0)
		position += (move + Vector3.new(0, lift, 0)) * SPEED * delta
		local range = player:GetAttribute("Drone") or 0
		local offset = position - head.Position
		if offset.Magnitude > range then
			position = head.Position + offset.Unit * range
		end
		position = Vector3.new(position.X, math.max(position.Y, 3), position.Z)
		-- the pilot stays put while the thumbstick flies the drone
		local body = character:FindFirstChild("HumanoidRootPart") :: BasePart
		body.Anchored = true
		camera.CFrame = CFrame.new(position) * turn
	end)
end

return Drone

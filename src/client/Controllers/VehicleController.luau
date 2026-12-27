-- Drives the hover chassis the server spawned for us while we sit in its seat.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer

local VehicleController = {}

function VehicleController.start()
	RunService.Heartbeat:Connect(function(delta)
		local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		local seat = humanoid and humanoid.SeatPart
		if not seat or not seat:IsA("VehicleSeat") then
			return
		end
		local model = seat.Parent :: Model
		local body = model and model.PrimaryPart
		if not body or model:GetAttribute("Driver") ~= player.UserId then
			return
		end
		local speed = model:GetAttribute("Speed") :: number

		local params = RaycastParams.new()
		params.FilterDescendantsInstances = { model, player.Character :: Model }
		params.RespectCanCollide = true
		local hit = workspace:Raycast(body.Position, Vector3.new(0, -12, 0), params)

		local velocity = body.AssemblyLinearVelocity
		local forward = Vector3.new(body.CFrame.LookVector.X, 0, body.CFrame.LookVector.Z)
		forward = if forward.Magnitude > 0.01 then forward.Unit else Vector3.zAxis
		local current = velocity:Dot(forward)
		local target = seat.ThrottleFloat * speed * (if seat.ThrottleFloat < 0 then 0.4 else 1)
		local drive = current + (target - current) * math.min(delta * 3, 1)
		local lift = velocity.Y
		if hit then
			local height = body.Size.Y / 2 + 1.2
			lift = math.clamp((hit.Position.Y + height - body.Position.Y) * 10, -30, 30)
		end
		body.AssemblyLinearVelocity = forward * drive + Vector3.new(0, lift, 0)

		local turn = -seat.SteerFloat * 2 * math.clamp(math.abs(drive) / 15, 0.3, 1) * (if drive < -1 then -1 else 1)
		-- also pulls the body level again after bumps
		local upright = body.CFrame.UpVector:Cross(Vector3.yAxis) * 8
		body.AssemblyAngularVelocity = Vector3.new(upright.X, turn, upright.Z)
	end)
end

return VehicleController

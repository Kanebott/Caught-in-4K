-- Drives the hover chassis the server spawned for us while we sit in its seat.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Career = require(ReplicatedStorage.Shared.Config.Career)
local RunService = game:GetService("RunService")

local sound = require(script.Parent.Sound)

local player = Players.LocalPlayer

local VehicleController = {}

function VehicleController.start()
	local engine: Sound?
	local engineFor: Instance?
	local boost, rest = 0, 0 -- seconds of nitro left, and until it refills
	RunService.Heartbeat:Connect(function(delta)
		local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		local seat = humanoid and humanoid.SeatPart
		if not seat or not seat:IsA("VehicleSeat") then
			if engine then
				engine:Destroy()
				engine, engineFor = nil, nil
			end
			return
		end
		local model = seat.Parent :: Model
		local body = model and model.PrimaryPart
		if not body or model:GetAttribute("Driver") ~= player.UserId then
			return
		end
		local speed = model:GetAttribute("Speed") :: number
		if engineFor ~= body then
			if engine then
				engine:Destroy()
			end
			engine, engineFor = sound.loop("Engine", body), body
		end
		if engine then
			engine.PlaybackSpeed = 0.7 + math.min(body.AssemblyLinearVelocity.Magnitude / speed, 1) * 0.6
		end

		local params = RaycastParams.new()
		params.FilterDescendantsInstances = { model, player.Character :: Model }
		params.RespectCanCollide = true
		local hit = workspace:Raycast(body.Position, Vector3.new(0, -12, 0), params)

		local velocity = body.AssemblyLinearVelocity
		local forward = Vector3.new(body.CFrame.LookVector.X, 0, body.CFrame.LookVector.Z)
		forward = if forward.Magnitude > 0.01 then forward.Unit else Vector3.zAxis
		local current = velocity:Dot(forward)
		-- tuning from the mechanic: nitro on Shift, then turbo, brakes and tyres
		local nitro = model:GetAttribute("Nitro") or 0
		rest = math.max(rest - delta, 0)
		if rest == 0 and boost == 0 then
			boost = nitro
		end
		local boosting = boost > 0 and seat.ThrottleFloat > 0
			and (UserInputService:IsKeyDown(Enum.KeyCode.LeftShift) or UserInputService:IsKeyDown(Enum.KeyCode.ButtonL2))
		if boosting then
			boost = math.max(boost - delta, 0)
			if boost == 0 then
				rest = Career.Tuning.NitroRecharge
			end
		end
		local top = speed * (if boosting then Career.Tuning.NitroBoost else 1)
		local target = seat.ThrottleFloat * top * (if seat.ThrottleFloat < 0 then 0.4 else 1)
		local slowing = math.abs(target) < math.abs(current) or target * current < 0
		local response = if slowing then model:GetAttribute("Brake") or 3 else model:GetAttribute("Accel") or 3
		local drive = current + (target - current) * math.min(delta * response, 1)
		local lift = velocity.Y
		if hit then
			local height = body.Size.Y / 2 + 1.2
			lift = math.clamp((hit.Position.Y + height - body.Position.Y) * 10, -30, 30)
		end
		body.AssemblyLinearVelocity = forward * drive + Vector3.new(0, lift, 0)

		local turn = -seat.SteerFloat * (model:GetAttribute("Turn") or 2) * math.clamp(math.abs(drive) / 15, 0.3, 1) * (if drive < -1 then -1 else 1)
		-- also pulls the body level again after bumps
		local upright = body.CFrame.UpVector:Cross(Vector3.yAxis) * 8
		body.AssemblyAngularVelocity = Vector3.new(upright.X, turn, upright.Z)
	end)
end

return VehicleController

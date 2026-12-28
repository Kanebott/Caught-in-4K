--[[
A vehicle is a hover chassis with a VehicleSeat. The driver's client owns its
physics and drives it (VehicleController). Speed depends only on the vehicle type;
cosmetics never change it. The drone is a flying camera, flagged on the player.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local EconomyMath = require(ReplicatedStorage.Shared.Logic.Economy)

local Data = require(script.Parent.Data)
local Props = require(script.Parent.Props)
local Inventory = require(script.Parent.Inventory)

local Vehicles = {}

local live: { [Player]: Model } = {}

local looks = {
	Skateboard = { size = Vector3.new(2, 0.4, 5), color = Color3.fromRGB(245, 158, 11), seatY = 0.5 },
	Scooter = { size = Vector3.new(2, 1, 5), color = Color3.fromRGB(63, 169, 245), seatY = 1.2 },
	Car = { size = Vector3.new(6.5, 2, 12.8), color = Color3.fromRGB(232, 69, 60), seatY = 1.4 },
	NewsVan = { size = Vector3.new(7.2, 3, 16.4), color = Color3.fromRGB(245, 245, 250), seatY = 2 },
}

function Vehicles.remove(player: Player)
	local model = live[player]
	live[player] = nil
	if model then
		-- stand everyone up first, or the seat weld can leave a character walking oddly
		for _, seat in model:GetDescendants() do
			if (seat:IsA("Seat") or seat:IsA("VehicleSeat")) and seat.Occupant then
				local humanoid = seat.Occupant
				humanoid.Sit = false
				local weld = seat:FindFirstChild("SeatWeld")
				if weld then
					weld:Destroy()
				end
				humanoid:ChangeState(Enum.HumanoidStateType.GettingUp)
			end
		end
		model:Destroy()
	end
	player:SetAttribute("Drone", nil)
	local hovering = player.Character and player.Character:FindFirstChild("DroneModel")
	if hovering then
		hovering:Destroy()
	end
end

local function weldTo(root: BasePart, part: BasePart)
	local weld = Instance.new("WeldConstraint")
	weld.Part0, weld.Part1 = root, part
	weld.Parent = part
	part.Anchored = false
	part.Massless = true
	part.CanCollide = false
end

-- where to sit: the art's invisible seat part (position = top of the cushion, front -Z) if it has one
local function seatAt(art: Model?, name: string, fallback: CFrame): CFrame
	local spot = art and art:FindFirstChild(name, true)
	if spot and spot:IsA("BasePart") then
		spot.Transparency = 1
		return spot.CFrame * CFrame.new(0, -0.3, 0) -- the seat is 0.6 thick
	end
	return fallback
end

local function block(model: Model, root: BasePart, size: Vector3, offset: Vector3, color: Color3, material: Enum.Material?)
	local part = Instance.new("Part")
	part.Size = size
	part.CFrame = root.CFrame * CFrame.new(offset)
	part.Color = color
	part.Material = material or Enum.Material.SmoothPlastic
	part.Parent = model
	weldTo(root, part)
	return part
end

function Vehicles.spawn(player: Player, entry: any): string
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not root or not humanoid then
		return "Not right now."
	end
	Vehicles.remove(player)
	if entry.range then
		player:SetAttribute("Drone", entry.range)
		local drone = Props.weld("Gear_" .. entry.id, root, CFrame.new(2, 3, 1), character :: Model)
			or Props.weld("Vehicle_Drone", root, CFrame.new(2, 3, 1), character :: Model)
		if drone then
			drone.Name = "DroneModel"
		end
		return "🛸 Drone up! Open your camera and fly with WASD."
	end

	-- anything without its own stand-in is a car
	local look = looks[entry.id] or { size = Vector3.new(6.5, 2, 12.8), color = Color3.fromHSV((#entry.title % 10) / 10, 0.7, 0.85), seatY = 1.4 }
	local data = Data.get(player)
	local levels = data and data.tuning[entry.id] or {}
	local prestige = data and data.prestige[entry.id] or 0
	local stats = EconomyMath.vehicle(entry.speed, levels, prestige)
	local model = Instance.new("Model")
	model.Name = "Vehicle_" .. player.Name
	local body = Instance.new("Part")
	body.Name = "Body"
	body.Size = look.size
	body.CFrame = CFrame.new(root.Position + root.CFrame.LookVector * 9 + Vector3.new(0, 2, 0)) * root.CFrame.Rotation
	body.Color = look.color
	body.CustomPhysicalProperties = PhysicalProperties.new(0.7, 0.3, 0)
	body.Parent = model
	model.PrimaryPart = body

	local under = CFrame.new(0, -look.size.Y / 2 - 0.6, 0)
	local art = prestige > 0 and Props.weld("Vehicle_" .. entry.id .. "_Press", body, under, model)
		or Props.weld("Vehicle_" .. entry.id, body, under, model)
	if prestige > 0 and not art then
		body.Color = Color3.fromRGB(20, 20, 24) -- Press Edition: black and gold
		block(model, body, Vector3.new(1.2, 0.2, look.size.Z), Vector3.new(0, look.size.Y / 2 + 0.1, 0), Color3.fromRGB(255, 200, 60), Enum.Material.Metal)
	end
	if art then
		body.Transparency = 1
	else
		local ink = Color3.fromRGB(30, 30, 40)
		for _, x in { -1, 1 } do
			for _, z in { -1, 1 } do
				block(model, body, Vector3.new(0.6, 1.2, 1.2), Vector3.new(x * look.size.X / 2, -look.size.Y / 2, z * look.size.Z / 3), ink)
			end
		end
		if entry.id == "Scooter" then
			block(model, body, Vector3.new(0.4, 3, 0.4), Vector3.new(0, 2, -2), ink)
			block(model, body, Vector3.new(2.4, 0.4, 0.4), Vector3.new(0, 3.5, -2), ink)
		elseif entry.id ~= "NewsVan" and entry.id ~= "Skateboard" then
			block(model, body, Vector3.new(6, 0.4, 5), Vector3.new(0, 4.6, 1), look.color)
			block(model, body, Vector3.new(6, 2, 0.3), Vector3.new(0, 2, -1.6), Color3.fromRGB(180, 225, 250)).Transparency = 0.6
		elseif entry.id == "NewsVan" then
			block(model, body, Vector3.new(8, 5, 8), Vector3.new(0, 4, 2.8), look.color)
			block(model, body, Vector3.new(4, 0.4, 4), Vector3.new(0, 7.4, 3), Color3.fromRGB(200, 205, 215))
		end
	end
	if Inventory.has(player, "NeonPaint") then
		local glow = Instance.new("PointLight")
		glow.Color = Color3.fromRGB(120, 255, 220)
		glow.Range = 14
		glow.Brightness = 3
		glow.Parent = body
	end

	local seat = Instance.new("VehicleSeat")
	seat.Name = "Seat"
	seat.Size = Vector3.new(2, 0.6, 2)
	seat.CFrame = seatAt(art, "DriverSeat", body.CFrame * CFrame.new(0, look.seatY, -1))
	seat.HeadsUpDisplay = false
	seat.MaxSpeed = 0 -- driven by the client controller
	seat.Parent = model
	weldTo(body, seat)

	local seats = entry.seats or (if art and art:FindFirstChild("PassengerSeat1", true) then 2 else 1)
	for i = 1, seats - 1 do
		local passenger = Instance.new("Seat")
		passenger.Size = Vector3.new(2, 0.6, 2)
		passenger.CFrame = seatAt(art, "PassengerSeat" .. i, body.CFrame * CFrame.new(if i == 1 then 2.2 else -2.2, look.seatY, if i == 3 then -1 else 2))
		passenger.Parent = model
		weldTo(body, passenger)
	end

	if Inventory.has(player, "GoldPlate") or Inventory.has(player, "S1Van") then
		block(model, body, Vector3.new(3, 1, 0.2), Vector3.new(0, 0, look.size.Z / 2 + 0.1), Color3.fromRGB(255, 205, 80), Enum.Material.Metal)
	end
	-- numbered limited items show on the plate
	local serials = {}
	for _, item in data and data.items or {} do
		if item.serial then
			table.insert(serials, "#" .. item.serial)
		end
	end
	if #serials > 0 then
		local billboard = Instance.new("BillboardGui")
		billboard.Size = UDim2.fromOffset(90, 22)
		billboard.StudsOffset = Vector3.new(0, 2, 0)
		billboard.MaxDistance = 80
		local label = Instance.new("TextLabel")
		label.Size = UDim2.fromScale(1, 1)
		label.Font = Enum.Font.FredokaOne
		label.TextScaled = true
		label.Text = table.concat(serials, " ", 1, math.min(#serials, 3))
		label.Parent = billboard
		billboard.Parent = body
	end
	model:SetAttribute("Speed", stats.speed)
	model:SetAttribute("Accel", stats.accel)
	model:SetAttribute("Turn", stats.turn)
	model:SetAttribute("Brake", stats.brake)
	model:SetAttribute("Nitro", stats.nitro)
	model:SetAttribute("Driver", player.UserId)
	model.Parent = workspace
	live[player] = model
	body:SetNetworkOwner(player)
	seat:Sit(humanoid)

	seat:GetPropertyChangedSignal("Occupant"):Connect(function()
		if seat.Occupant and seat.Occupant ~= humanoid then
			seat.Occupant.Sit = false
		end
	end)
	return entry.title .. " ready. Jump to get off."
end

return Vehicles

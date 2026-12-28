-- Showing off and world rules: titles over heads, car meets, follower-locked districts.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Config.World)

local Data = require(script.Parent.Data)
local Pages = require(script.Parent.Pages)
local Progress = require(script.Parent.Progress)

local Flex = {}

local lastMeet: { [Player]: number } = {}

local function title(player: Player)
	local data = Data.get(player)
	local head = player.Character and player.Character:FindFirstChild("Head")
	if not data or not head or head:FindFirstChild("Title") then
		return
	end
	local text
	for _, item in data.items do
		if string.match(item.id, "Title$") then
			text = string.gsub(item.title, "^Title: ", "")
		end
	end
	if not text and data.reputation >= 50 then
		text = "Neighborhood Hero"
	end
	if not text then
		return
	end
	local billboard = Instance.new("BillboardGui")
	billboard.Name = "Title"
	billboard.Size = UDim2.fromOffset(160, 24)
	billboard.StudsOffset = Vector3.new(0, 1.8, 0)
	billboard.MaxDistance = 60
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.TextColor3 = if player:GetAttribute("Pass_VIP") then Color3.fromRGB(255, 205, 80) else Color3.new(1, 1, 1)
	label.TextStrokeTransparency = 0
	label.Text = text
	label.Parent = billboard
	billboard.Parent = head
end

local function ground(position: Vector3): Vector2
	return Vector2.new(position.X, position.Z)
end

local function gate(player: Player, root: BasePart)
	local data = Data.get(player)
	if not data then
		return
	end
	local p = root.Position
	for name, district in Layout.Districts do
		local dx, dz = p.X - district.x, p.Z - district.z
		local rebirthOpens = district.rebirths ~= nil and data.rebirths >= district.rebirths
		if not rebirthOpens and data.followers < district.followers and math.abs(dx) < district.w / 2 and math.abs(dz) < district.d / 2 then
			-- back to the side of the district that faces the town square
			local centre = Vector3.new(district.x, 0, district.z)
			local edge = centre - centre.Unit * (math.max(district.w, district.d) * 0.75)
			local character = player.Character :: Model
			local humanoid = character:FindFirstChildOfClass("Humanoid")
			if humanoid then
				humanoid.Sit = false
			end
			task.defer(character.PivotTo, character, CFrame.new(edge + Vector3.new(0, 5, 0)))
			Pages.toast(player, `🔒 {name} unlocks at {district.followers} Clout`)
			return
		end
	end
end

-- three or more drivers close together is a car meet
local function carMeets()
	local drivers = {}
	for _, player in Players:GetPlayers() do
		local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if humanoid and humanoid.SeatPart and humanoid.SeatPart:IsA("VehicleSeat") then
			table.insert(drivers, { player = player, at = ground(humanoid.SeatPart.Position) })
		end
	end
	for _, driver in drivers do
		local near = 0
		for _, other in drivers do
			if (driver.at - other.at).Magnitude < 40 then
				near += 1
			end
		end
		if near >= 3 and os.clock() - (lastMeet[driver.player] or -math.huge) > 600 then
			lastMeet[driver.player] = os.clock()
			Progress.help(driver.player, 5)
			Pages.toast(driver.player, "🚗 Car meet! +5 Clout")
		end
	end
end

function Flex.start()
	task.spawn(function()
		while true do
			task.wait(1)
			for _, player in Players:GetPlayers() do
				local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
				if root then
					gate(player, root)
					title(player)
				end
			end
			carMeets()
		end
	end)
end

function Flex.remove(player: Player)
	lastMeet[player] = nil
end

return Flex

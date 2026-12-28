--[[
Town names high in the sky. They grow as you get nearer and fade out once you are
close to the town, so they guide from far away and never get in the way.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local World = require(ReplicatedStorage.Shared.Config.World)
local Kit = require(script.Parent.Parent.UI.Kit)

local SkyMarkers = {}

local HEIGHT = 230
local FAR = 2600 -- at this distance and beyond the name is at its smallest

-- the art's town list has its own heights and places with no district (the sky island)
local function towns(): { any }
	if World.info and World.info.Towns then
		return World.info.Towns
	end
	local list = {}
	for name, district in World.Districts do
		table.insert(list, { name = name, x = district.x, y = HEIGHT, z = district.z })
	end
	return list
end

-- the two places you come back to get their names over the roof
local function landmarks()
	local function tag(name: string, text: string): (Part, BillboardGui)
		local part = Instance.new("Part")
		part.Name = name
		part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
		part.Transparency = 1
		part.Size = Vector3.one
		local gui = Instance.new("BillboardGui")
		gui.Size = UDim2.fromOffset(190, 34)
		gui.AlwaysOnTop = true
		gui.MaxDistance = 700
		gui.Enabled = false
		gui.Parent = part
		Kit.label(gui, text, { TextSize = 20 })
		part.Parent = workspace
		return part, gui
	end
	local house, houseGui = tag("MyHouseTag", "🏠 Your house")
	local newsroom, newsGui = tag("NewsroomTag", "📰 Newsroom")
	local player = Players.LocalPlayer
	task.spawn(function()
		while true do
			local at = player:GetAttribute("HomeAt")
			if at then
				house.Position, houseGui.Enabled = at + Vector3.new(0, 30, 0), true
			end
			local desk = ReplicatedStorage:GetAttribute("Newsroom")
			if desk then
				newsroom.Position, newsGui.Enabled = desk + Vector3.new(0, 30, 0), true
			end
			task.wait(2)
		end
	end)
end

-- rainbow with bright and dark bands, so it reads as polished metal
local stops = {
	{ 0, 255, 90, 110 }, { 0.1, 255, 225, 225 }, { 0.17, 255, 140, 40 }, { 0.28, 255, 245, 150 }, { 0.34, 235, 190, 20 },
	{ 0.45, 120, 240, 90 }, { 0.51, 235, 255, 230 }, { 0.6, 30, 200, 200 }, { 0.7, 190, 245, 255 }, { 0.77, 50, 130, 255 },
	{ 0.86, 210, 200, 255 }, { 0.92, 150, 70, 245 }, { 1, 255, 120, 220 },
}
local keys = {}
for _, stop in stops do
	table.insert(keys, ColorSequenceKeypoint.new(stop[1], Color3.fromRGB(stop[2], stop[3], stop[4])))
end
local METAL = ColorSequence.new(keys)

local function letters(gui: Instance, text: string, position: UDim2): TextLabel
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 0.93)
	label.Position = position
	label.Font = Enum.Font.FredokaOne
	label.Text = text
	label.TextScaled = true
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = 3
	stroke.Color = Color3.fromRGB(35, 10, 60)
	stroke.Parent = label
	label.Parent = gui
	return label
end

function SkyMarkers.start()
	landmarks()
	local markers = {}
	local shines: { UIGradient } = {}
	game:GetService("RunService").RenderStepped:Connect(function()
		local slide = math.sin(os.clock() * 0.9) * 0.25
		for _, shine in shines do
			shine.Offset = Vector2.new(slide, 0)
		end
	end)
	for _, town in towns() do
		local district = World.Districts[town.name]
		local part = Instance.new("Part")
		part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
		part.Transparency = 1
		part.Size = Vector3.one
		part.Position = Vector3.new(town.x, town.y, town.z)
		part.Parent = workspace
		local gui = Instance.new("BillboardGui")
		gui.AlwaysOnTop = true
		gui.LightInfluence = 0
		gui.Parent = part
		local text = string.upper((string.gsub(town.name, "(%l)(%u)", "%1 %2")))
		-- a dark copy just below gives the letters depth
		local shadow = letters(gui, text, UDim2.fromScale(0, 0.07))
		shadow.TextColor3 = Color3.fromRGB(45, 10, 80)
		local label = letters(gui, text, UDim2.new())
		label.ZIndex = 2
		label.TextColor3 = Color3.new(1, 1, 1)
		local shine = Instance.new("UIGradient")
		shine.Color = METAL
		shine.Rotation = 12
		shine.Parent = label
		table.insert(shines, shine)
		-- hidden inside this range: the town is in front of you
		local near = if district then math.max(district.w, district.d) * 0.6 else 150
		table.insert(markers, { at = Vector3.new(town.x, 0, town.z), near = near, gui = gui, label = label, shadow = shadow })
	end
	task.spawn(function()
		while true do
			local eye = workspace.CurrentCamera.CFrame.Position
			for _, marker in markers do
				local distance = (marker.at - Vector3.new(eye.X, 0, eye.Z)).Magnitude
				local closeness = 1 - math.clamp((distance - marker.near) / (FAR - marker.near), 0, 1)
				local width = 120 + 260 * closeness
				marker.gui.Size = UDim2.fromOffset(width, width * 0.2)
				marker.gui.Enabled = distance > marker.near
				local fade = 1 - math.clamp((distance - marker.near) / 120, 0, 1)
				for _, label in { marker.label, marker.shadow } do
					label.TextTransparency = fade
					local stroke = label:FindFirstChildOfClass("UIStroke")
					if stroke then
						stroke.Transparency = fade
					end
				end
			end
			task.wait(0.2)
		end
	end)
end

return SkyMarkers

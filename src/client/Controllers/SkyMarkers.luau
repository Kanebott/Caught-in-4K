--[[
Town names high in the sky. They grow as you get nearer and fade out once you are
close to the town, so they guide from far away and never get in the way.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local World = require(ReplicatedStorage.Shared.Config.World)
local Kit = require(script.Parent.Parent.UI.Kit)

local SkyMarkers = {}

local HEIGHT = 230
local FAR = 1800 -- at this distance and beyond the name is at its smallest

function SkyMarkers.start()
	local markers = {}
	for name, district in World.Districts do
		local part = Instance.new("Part")
		part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
		part.Transparency = 1
		part.Size = Vector3.one
		part.Position = Vector3.new(district.x, HEIGHT, district.z)
		part.Parent = workspace
		local gui = Instance.new("BillboardGui")
		gui.AlwaysOnTop = true
		gui.LightInfluence = 0
		gui.Parent = part
		local label = Kit.label(gui, string.upper((string.gsub(name, "(%l)(%u)", "%1 %2"))), { TextScaled = true })
		label.TextColor3 = Color3.fromRGB(district.color[1], district.color[2], district.color[3]):Lerp(Color3.new(1, 1, 1), 0.65)
		-- hidden inside this range: the town is in front of you
		table.insert(markers, { at = Vector3.new(district.x, 0, district.z), near = math.max(district.w, district.d) * 0.75, gui = gui, label = label })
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
				marker.label.TextTransparency = fade
				local stroke = marker.label:FindFirstChildOfClass("UIStroke")
				if stroke then
					stroke.Transparency = fade
				end
			end
			task.wait(0.2)
		end
	end)
end

return SkyMarkers

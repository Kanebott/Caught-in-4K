-- The little GPS on screen: what is happening around you, north up. Tap it for the full map.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Kit = require(script.Parent.Parent.UI.Kit)
local State = require(script.Parent.State)
local Hud = require(script.Parent.Hud)
local Map = require(script.Parent.Map)

local Radar = {}
local player = Players.LocalPlayer
local RANGE, SIZE = 600, 140

function Radar.start(open: () -> ())
	local holder = Hud.holder(UDim2.fromOffset(SIZE, SIZE), UDim2.new(1, -12, 0.3, 0), Vector2.new(1, 0.5))
	local dial = Kit.make("TextButton", {
		Size = UDim2.fromScale(1, 1), Text = "", AutoButtonColor = false, BackgroundColor3 = Color3.fromRGB(10, 26, 34), BackgroundTransparency = 0.2,
	}, holder)
	Kit.round(dial, SIZE / 2)
	Kit.outline(dial, 2, Kit.Edge)
	local ring = Kit.make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.5, 0.5), BackgroundTransparency = 1 }, dial)
	Kit.round(ring, SIZE / 4)
	Kit.outline(ring, 1, Kit.Edge).Transparency = 0.7
	Kit.label(dial, "▲", { Size = UDim2.fromOffset(20, 20), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), TextSize = 16, TextColor3 = Kit.Green })
	dial.Activated:Connect(open)

	local pins: { TextLabel } = {}
	local used = 0
	local function pin(here: Vector3, at: Vector3, icon: string)
		used += 1
		local label = pins[used]
		if not label then
			label = Kit.label(dial, "", { Size = UDim2.fromOffset(20, 20), AnchorPoint = Vector2.new(0.5, 0.5), TextSize = 16, ZIndex = 2 })
			pins[used] = label
		end
		local offset = Vector2.new(at.X - here.X, at.Z - here.Z) / RANGE
		if offset.Magnitude > 1 then
			offset = offset.Unit -- out of range: sits on the rim, pointing the way
		end
		label.Position = UDim2.fromScale(0.5 + offset.X * 0.43, 0.5 + offset.Y * 0.43)
		label.Text = icon
		label.Visible = true
	end

	local elapsed = 0
	RunService.Heartbeat:Connect(function(delta)
		elapsed += delta
		if elapsed < 0.15 then
			return
		end
		elapsed = 0
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		used = 0
		if root then
			local here = root.Position
			for _, occasion in Map.occasions() do
				pin(here, occasion.origin.Position, if occasion.live then "🔴" else "⭐")
			end
			for _, spot in Map.places() do
				if not spot.near or (spot.at - here).Magnitude < RANGE then
					pin(here, spot.at, spot.icon)
				end
			end
			for _, other in Players:GetPlayers() do
				local part = other ~= player and other.Character and other.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
				if part and (part.Position - here).Magnitude < RANGE then
					pin(here, part.Position, "•")
				end
			end
			if State.target then
				pin(here, State.target, "📍")
			end
		end
		for i = used + 1, #pins do
			pins[i].Visible = false
		end
		holder.Visible = not State.viewfinder
	end)
end

return Radar

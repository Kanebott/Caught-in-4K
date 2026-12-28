-- Followers, likes and cash, the next big moment, the next-step hint and toasts.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Kit = require(script.Parent.Parent.UI.Kit)
local State = require(script.Parent.State)
local sound = require(script.Parent.Sound)

local Hud = {}
local player = Players.LocalPlayer
local toastLabel: TextLabel
local toastRoot: Frame
local newsLabel: TextLabel
local toastToken = 0

local function screen(name: string, order: number): ScreenGui
	local playerGui = player:WaitForChild("PlayerGui")
	local gui = playerGui:FindFirstChild(name) :: ScreenGui?
	if not gui then
		gui = Kit.make("ScreenGui", { Name = name, ResetOnSpawn = false, DisplayOrder = order, ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, playerGui)
	end
	return gui :: ScreenGui
end

function Hud.gui(): ScreenGui
	return screen("CaughtHud", 1)
end

-- hidden while a window covers the screen; toasts live on their own layer and stay
function Hud.setVisible(visible: boolean)
	Hud.gui().Enabled = visible
end

-- keeps HUD pieces big on desktops and clear of the thumbs on phones
function Hud.scale(object: GuiObject)
	local scale = Kit.make("UIScale", {}, object)
	local function fit()
		local height = workspace.CurrentCamera.ViewportSize.Y
		if height > 10 then
			scale.Scale = math.clamp(height / 640, 0.62, 1.35)
		end
	end
	fit()
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(fit)
end

-- a scaled box for one HUD button (buttons already use their own UIScale for hover)
function Hud.holder(size: UDim2, position: UDim2, anchor: Vector2): Frame
	local frame = Kit.make("Frame", { BackgroundTransparency = 1, Size = size, Position = position, AnchorPoint = anchor }, Hud.gui())
	Hud.scale(frame)
	return frame
end

function Hud.toast(text: string, seconds: number?)
	toastToken += 1
	local token = toastToken
	toastLabel.Text = text
	toastRoot.Visible = true
	task.delay(seconds or 3, function()
		if token == toastToken then
			toastRoot.Visible = false
		end
	end)
end

local function counter(parent: Instance, order: number, icon: string, color: string): TextLabel
	local colors = Kit.Buttons[color]
	local plate = Kit.make("Frame", { Size = UDim2.fromOffset(136, 46), LayoutOrder = order, BackgroundColor3 = Color3.new(1, 1, 1) }, parent)
	Kit.round(plate, 12)
	Kit.outline(plate, 3.5)
	Kit.gradient(plate, colors[1], colors[2])
	Kit.make("TextLabel", {
		BackgroundTransparency = 1, Text = icon, TextScaled = true, Size = UDim2.fromOffset(46, 46), Position = UDim2.fromOffset(-10, -2), Rotation = -10,
	}, plate)
	return Kit.label(plate, "0", { Size = UDim2.new(1, -40, 1, 0), Position = UDim2.fromOffset(36, 0), TextSize = 24 })
end

local function short(n: number): string
	if n >= 1e6 then
		return string.format("%.1fM", n / 1e6)
	elseif n >= 1e4 then
		return string.format("%.1fK", n / 1e3)
	end
	return tostring(n)
end

function Hud.start()
	local gui = Hud.gui()
	local top = screen("CaughtToast", 20)

	local bar = Kit.make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 10), Size = UDim2.fromOffset(440, 46),
		BackgroundTransparency = 1,
	}, gui)
	Kit.make("UIListLayout", {
		FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 16), SortOrder = Enum.SortOrder.LayoutOrder,
		HorizontalAlignment = Enum.HorizontalAlignment.Center,
	}, bar)
	Hud.scale(bar)
	local followers = counter(bar, 1, "👥", "blue")
	local likes = counter(bar, 2, "❤️", "red")
	local cash = counter(bar, 3, "🖱️", "green")

	local trendLabel = Kit.label(gui, "", {
		AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -152), Size = UDim2.fromOffset(260, 26),
		TextSize = 18, TextColor3 = Kit.Gold,
	})

	local hintBody, hintRoot = Kit.panel(gui, {
		AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -96),
		Size = UDim2.fromOffset(440, 52),
	})
	Hud.scale(hintRoot)
	local hintLabel = Kit.label(hintBody, "", { TextSize = 20 })

	local toastBody, root = Kit.panel(top, {
		AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.3, 0),
		Size = UDim2.fromOffset(480, 72), Visible = false,
	})
	Hud.scale(root)
	toastRoot = root
	toastLabel = Kit.label(toastBody, "", { TextSize = 20 })
	newsLabel = Kit.label(top, "", {
		AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 150), Size = UDim2.new(0.8, 0, 0, 32),
		TextSize = 22, TextColor3 = Kit.Gold,
	})

	local function refreshStats()
		local leaderstats = player:FindFirstChild("leaderstats") :: any
		followers.Text = short(leaderstats and leaderstats.Clout.Value or 0)
		likes.Text = short(leaderstats and leaderstats.Likes.Value or 0)
		cash.Text = short(leaderstats and leaderstats.Clicks.Value or 0)
		trendLabel.Text = "🔥 " .. (ReplicatedStorage:GetAttribute("TrendMood") or "?")
	end

	local function refreshHint()
		hintLabel.Text = if State.recording then "🔴 Keep the wild stuff in the frame!"
			elseif #State.clips > 0 then "📰 Upload: Newsroom or home for 4K, 📶 free Wi-Fi for less"
			elseif State.viewfinder then "Aim at anything, then press RECORD (R)"
			else "Film anything wild. Camera is on your 📱 phone"
	end

	State.changed:Connect(refreshHint)
	ReplicatedStorage:GetAttributeChangedSignal("TrendMood"):Connect(refreshStats)
	task.spawn(function()
		local leaderstats = player:WaitForChild("leaderstats")
		for _, value in leaderstats:GetChildren() do
			(value :: IntValue).Changed:Connect(refreshStats)
		end
		refreshStats()
	end)
	refreshStats()
	refreshHint()

	local newsToken = 0
	Net.get("Notice").OnClientEvent:Connect(function(kind, payload)
		if kind == "toast" then
			Hud.toast(payload)
		elseif kind == "news" then
			newsToken += 1
			local token = newsToken
			newsLabel.Text = payload
			task.delay(7, function()
				if token == newsToken then
					newsLabel.Text = ""
				end
			end)
		elseif kind == "uploading" then
			for left = math.ceil(payload), 1, -1 do
				task.delay(payload - left, function()
					Hud.toast(`⬆️ Uploading... {left}s. Stay put!`, 1.1)
				end)
			end
		elseif kind == "clip" then
			sound("RecordStop")
			local extras = (payload.hook and " Hook ✓" or "") .. (payload.payoff and " Payoff ✓" or "")
			Hud.toast(`{payload.rating}  {payload.title}{extras}`, 4)
		end
	end)
end

return Hud

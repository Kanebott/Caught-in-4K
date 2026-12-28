-- Followers, likes and cash, the next big moment, the next-step hint and toasts.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Kit = require(script.Parent.Parent.UI.Kit)
local State = require(script.Parent.State)
local sound = require(script.Parent.Sound)
local Juice = require(script.Parent.Juice)

local Hud = {}
Hud.onAdd = nil :: (() -> ())?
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

local function short(n: number): string
	if n >= 1e9 then
		return string.format("%.1fB", n / 1e9)
	elseif n >= 1e6 then
		return string.format("%.1fM", n / 1e6)
	end
	-- 1,000,000 with separators
	local text = tostring(n)
	while true do
		local changed
		text, changed = string.gsub(text, "^(%d+)(%d%d%d)", "%1,%2")
		if changed == 0 then
			return text
		end
	end
end

-- icon, number and (for the big one) a red plus box, like the top right of the reference
local function counter(parent: Instance, order: number, key: string, icon: string, size: number, add: (() -> ())?): TextLabel
	local row = Kit.make("Frame", { Size = UDim2.fromOffset(300, size), LayoutOrder = order, BackgroundTransparency = 1 }, parent)
	local right = 0
	if add then
		right = size + 8
		Kit.button(row, { text = "+", color = "red", textSize = 34, size = UDim2.fromOffset(size, size), position = UDim2.new(1, -size, 0, 0), onClick = add })
	end
	local label = Kit.label(row, "0", {
		Size = UDim2.new(1, -right, 1, 0), TextSize = math.floor(size * 0.72), TextXAlignment = Enum.TextXAlignment.Right, TextWrapped = false,
	})
	local picture = Kit.icon(row, key, icon, { Size = UDim2.fromOffset(size + 4, size + 4), AnchorPoint = Vector2.new(1, 0.5) })
	local function place()
		picture.Position = UDim2.new(1, -right - label.TextBounds.X - 8, 0.5, 0)
	end
	label:GetPropertyChangedSignal("TextBounds"):Connect(place)
	place()
	return label
end

function Hud.start()
	local gui = Hud.gui()
	local top = screen("CaughtToast", 20)
	pcall(function()
		local StarterGui = game:GetService("StarterGui")
		StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false) -- the currencies live there
		StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Backpack, false)
	end)

	local bar = Kit.make("Frame", {
		AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 8), Size = UDim2.fromOffset(300, 130),
		BackgroundTransparency = 1,
	}, gui)
	Kit.make("UIListLayout", { Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder, HorizontalAlignment = Enum.HorizontalAlignment.Right }, bar)
	Hud.scale(bar)
	local cash = counter(bar, 1, "Clicks", "🖱️", 46, function()
		if Hud.onAdd then
			Hud.onAdd()
		end
	end)
	local followers = counter(bar, 2, "Clout", "👥", 30)
	local likes = counter(bar, 3, "Likes", "❤️", 30)

	local trendLabel = Kit.label(gui, "", {
		AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -190), Size = UDim2.fromOffset(260, 26),
		TextSize = 18, TextColor3 = Kit.Gold,
	})

	local hintBody, hintRoot = Kit.panel(gui, {
		AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -130),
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
		AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 120), Size = UDim2.new(0.6, 0, 0, 32),
		TextSize = 22, TextColor3 = Kit.Gold,
	})

	-- what you gain floats off the counter; big gains throw coins at it
	local previous: { [TextLabel]: number } = {}
	local function count(label: TextLabel, value: number, emoji: string, color: Color3)
		local before = previous[label]
		previous[label] = value
		label.Text = short(value)
		if before and value > before and gui.Enabled then
			local at = label.AbsolutePosition + Vector2.new(label.AbsoluteSize.X - 60, label.AbsoluteSize.Y + 36)
			Juice.pop(label.Parent :: GuiObject, 1.18)
			Juice.float("+" .. short(value - before), at, color)
			if label == cash then
				sound("CoinTick")
				Juice.shower(emoji, at - Vector2.new(0, 30), math.clamp(math.floor(math.log10(value - before + 1)) * 3, 3, 14))
			end
		end
	end
	local function refreshStats()
		local leaderstats = player:FindFirstChild("leaderstats") :: any
		if leaderstats then
			count(followers, leaderstats.Clout.Value, "👥", Color3.fromRGB(120, 200, 255))
			count(likes, leaderstats.Likes.Value, "❤️", Color3.fromRGB(255, 120, 160))
			count(cash, leaderstats.Clicks.Value, "🖱️", Kit.Green)
		end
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

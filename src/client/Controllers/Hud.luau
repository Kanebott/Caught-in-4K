-- Stats bar, trend, next-step hint and toasts.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Studs = require(script.Parent.Parent.UI.Studs)
local State = require(script.Parent.State)
local sound = require(script.Parent.Sound)

local Hud = {}
local player = Players.LocalPlayer
local toastLabel: TextLabel
local toastRoot: Frame
local toastToken = 0

function Hud.gui(): ScreenGui
	local playerGui = player:WaitForChild("PlayerGui")
	local gui = playerGui:FindFirstChild("CaughtHud") :: ScreenGui?
	if not gui then
		gui = Studs.make("ScreenGui", { Name = "CaughtHud", ResetOnSpawn = false }, playerGui)
	end
	return gui :: ScreenGui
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

function Hud.start()
	local gui = Hud.gui()

	local body = Studs.panel(gui, {
		AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 8),
		Size = UDim2.fromOffset(380, 48),
	})
	local statsLabel = Studs.label(body, "", { TextSize = 16 })

	local hintBody = Studs.panel(gui, {
		AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -100),
		Size = UDim2.fromOffset(400, 46),
	})
	local hintLabel = Studs.label(hintBody, "", { TextSize = 16 })

	local toastBody, root = Studs.panel(gui, {
		AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 66),
		Size = UDim2.fromOffset(440, 64), Visible = false, ZIndex = 5,
	})
	toastRoot = root
	toastLabel = Studs.label(toastBody, "", { TextSize = 16 })

	local function refreshStats()
		local leaderstats = player:FindFirstChild("leaderstats") :: any
		local followers = leaderstats and leaderstats.Followers.Value or 0
		local cash = leaderstats and leaderstats.Cash.Value or 0
		local trend = ReplicatedStorage:GetAttribute("TrendMood") or "?"
		statsLabel.Text = `👥 {followers}   💵 {cash}   🔥 {trend}`
	end

	local function refreshHint()
		hintLabel.Text = if State.recording then "🔴 Keep them in the frame!"
			elseif #State.clips > 0 then "📶 Run to the Wi-Fi spot and upload!"
			elseif State.viewfinder then "Aim, then press RECORD (R)"
			else "Find a ❗ and open your camera (Q)"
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

	Net.get("Notice").OnClientEvent:Connect(function(kind, payload)
		if kind == "toast" then
			Hud.toast(payload)
		elseif kind == "clip" then
			sound("RecordStop")
			local extras = (payload.hook and " Hook ✓" or "") .. (payload.payoff and " Payoff ✓" or "")
			Hud.toast(`🎞️ Clip saved! Framing {math.floor(payload.framing * 100)}%.{extras}`, 4)
		end
	end)
end

return Hud

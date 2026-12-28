--[[
CloutFeed as a short-video app: a tall phone screen in the middle, one clip playing
at a time, and you scroll (wheel, arrows, swipe or the buttons) to the next one.
]]
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Net = require(ReplicatedStorage.Shared.Net)
local Kit = require(script.Parent.Parent.UI.Kit)
local Hud = require(script.Parent.Hud)
local Replay = require(script.Parent.Replay)
local sound = require(script.Parent.Sound)
local Vfx = require(script.Parent.Vfx)

local FeedApp = {}
local make = Kit.make

local gui: ScreenGui?
local posts: { any } = {}
local index = 1
local stop: (() -> ())?
local connections: { RBXScriptConnection } = {}
local lastScroll = 0

local show: () -> ()

local function step(direction: number)
	if os.clock() - lastScroll < 0.35 or #posts == 0 then
		return
	end
	lastScroll = os.clock()
	index = (index - 1 + direction) % #posts + 1
	sound("Swipe")
	show()
end

function FeedApp.close()
	if stop then
		stop()
		stop = nil
	end
	for _, connection in connections do
		connection:Disconnect()
	end
	table.clear(connections)
	ContextActionService:UnbindAction("FeedScroll")
	if gui then
		gui:Destroy()
		gui = nil
		Hud.setVisible(true)
	end
end

local function screen(): Frame
	local old = gui
	if old then
		return old:FindFirstChild("Phone") :: Frame
	end
	local new = make("ScreenGui", { Name = "CaughtFeed", ResetOnSpawn = false, DisplayOrder = 12, IgnoreGuiInset = true }, Players.LocalPlayer.PlayerGui)
	gui = new
	Hud.setVisible(false)
	-- black on both sides leaves a tall window onto the clip
	for _, side in { 0, 1 } do
		local bar = make("Frame", {
			Name = "Bar" .. side, AnchorPoint = Vector2.new(side, 0), Position = UDim2.fromScale(side, 0),
			BackgroundColor3 = Color3.fromRGB(8, 8, 14), BorderSizePixel = 0, Active = true,
		}, new)
		local function fit()
			local size = workspace.CurrentCamera.ViewportSize
			local width = math.min(size.Y * 0.62, size.X)
			bar.Size = UDim2.new(0, math.max((size.X - width) / 2, 0), 1, 0)
		end
		fit()
		table.insert(connections, workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(fit))
	end
	local phone = make("Frame", {
		Name = "Phone", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.new(0.62, 0, 1, 0), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1, Active = true,
	}, new)
	ContextActionService:BindActionAtPriority("FeedScroll", function(_, state, input)
		if input.UserInputType == Enum.UserInputType.MouseWheel then
			step(if input.Position.Z > 0 then -1 else 1)
		elseif state == Enum.UserInputState.Begin then
			step(if input.KeyCode == Enum.KeyCode.Up or input.KeyCode == Enum.KeyCode.DPadUp then -1 else 1)
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.ContextActionPriority.High.Value + 1, Enum.UserInputType.MouseWheel, Enum.KeyCode.Up, Enum.KeyCode.Down, Enum.KeyCode.DPadDown)
	local startY: number?
	table.insert(connections, UserInputService.TouchStarted:Connect(function(touch)
		startY = touch.Position.Y
	end))
	table.insert(connections, UserInputService.TouchEnded:Connect(function(touch)
		if startY and math.abs(touch.Position.Y - startY) > 60 then
			step(if touch.Position.Y < startY then 1 else -1)
		end
		startY = nil
	end))
	return phone
end

function show()
	local phone = screen()
	phone:ClearAllChildren()
	if stop then
		stop()
		stop = nil
	end
	Kit.label(phone, "CloutFeed", { Size = UDim2.new(1, 0, 0, 40), Position = UDim2.fromOffset(0, 40), TextSize = 30 })
	Kit.button(phone, { text = "X", color = "red", textSize = 28, size = UDim2.fromOffset(50, 50), position = UDim2.new(1, -60, 0, 36), onClick = FeedApp.close })
	local post = posts[index]
	if not post then
		Kit.label(phone, "Nothing posted yet. Film something and upload it!", { TextSize = 24 })
		return
	end
	stop = Replay.play(post.clip, true)
	local _, heart, heartText = Kit.button(phone, {
		text = "❤️", color = if post.liked then "pink" else "white", textSize = 30, size = UDim2.fromOffset(72, 72),
		position = UDim2.new(1, -82, 0.55, 0), onClick = function()
			if post.liked or post.mine then
				return
			end
			post.liked = true
			post.likes += 1
			sound("LikePop")
			local camera = workspace.CurrentCamera
			Vfx("LikeBurst", (camera.CFrame * CFrame.new(1.5, 0, -7)).Position)
			Net.get("Action"):FireServer("feedLike", post.id)
			show()
		end,
	})
	heart.Name, heartText.TextSize = "Heart", 30
	Kit.label(phone, tostring(post.likes), { Size = UDim2.fromOffset(72, 26), Position = UDim2.new(1, -82, 0.55, 76), TextSize = 20 })
	Kit.button(phone, { text = "▲", color = "white", textSize = 30, size = UDim2.fromOffset(60, 56), position = UDim2.new(1, -76, 0.55, 118), onClick = function()
		step(-1)
	end })
	Kit.button(phone, { text = "▼", color = "white", textSize = 30, size = UDim2.fromOffset(60, 56), position = UDim2.new(1, -76, 0.55, 184), onClick = function()
		step(1)
	end })
	Kit.label(phone, `@{post.author}\n{post.title}\n{post.clicks} Clicks · {post.clip.quality or "4K"} · {index}/{#posts}`, {
		Size = UDim2.new(1, -110, 0, 96), Position = UDim2.new(0, 14, 1, -120), TextSize = 21,
		TextXAlignment = Enum.TextXAlignment.Left,
	})
end

function FeedApp.open()
	Net.get("Action"):FireServer("feedOpen")
end

function FeedApp.start()
	Net.get("Notice").OnClientEvent:Connect(function(kind, payload)
		if kind == "feed" then
			posts, index = payload, 1
			show()
		end
	end)
	Players.LocalPlayer.CharacterRemoving:Connect(FeedApp.close)
end

return FeedApp

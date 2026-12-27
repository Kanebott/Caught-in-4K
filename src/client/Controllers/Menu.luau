-- Left rail, the one menu window (pages come from the server), tools, news and replays.
local ExperienceNotificationService = game:GetService("ExperienceNotificationService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SocialService = game:GetService("SocialService")

local Net = require(ReplicatedStorage.Shared.Net)
local Studs = require(script.Parent.Parent.UI.Studs)
local Hud = require(script.Parent.Hud)
local Replay = require(script.Parent.Replay)
local sound = require(script.Parent.Sound)

local Menu = {}
local player = Players.LocalPlayer

local window: Frame
local titleLabel: TextLabel
local list: ScrollingFrame
local current: string?

local rail = {
	{ "📋", "contracts" }, { "📔", "album" }, { "🏆", "leaderboard" }, { "🎥", "gear" },
	{ "🛹", "vehicles" }, { "🏠", "home" }, { "🌀", "event" }, { "🤝", "trade" }, { "🛍️", "shop" },
}

local function close()
	current = nil
	window.Visible = false
end

local function render(data: any)
	titleLabel.Text = data.title
	for _, child in list:GetChildren() do
		if child:IsA("Frame") then
			child:Destroy()
		end
	end
	for order, row in data.rows do
		local frame = Studs.make("Frame", {
			Size = UDim2.new(1, -12, 0, if row.sub then 58 else 46), LayoutOrder = order,
			BackgroundColor3 = Color3.fromRGB(31, 42, 68),
		}, list)
		Studs.make("UICorner", { CornerRadius = UDim.new(0, 10) }, frame)
		local buttons = row.buttons or {}
		local reserved = #buttons * 96
		Studs.label(frame, row.text .. (if row.sub then "\n" .. row.sub else ""), {
			Size = UDim2.new(1, -reserved - 16, 1, 0), Position = UDim2.fromOffset(8, 0), TextSize = 15,
			TextXAlignment = Enum.TextXAlignment.Left,
		})
		for i, button in buttons do
			Studs.button(frame, {
				text = button.label, color = button.color or "blue", size = UDim2.fromOffset(90, 38),
				anchorPoint = Vector2.new(1, 0.5), position = UDim2.new(1, -4 - (#buttons - i) * 96, 0.5, 0),
				onClick = function()
					Net.get("Action"):FireServer(button.action, button.arg)
					if button.action == "goHome" or button.action == "spawnVehicle" or button.action == "tool" then
						close()
					end
				end,
			})
		end
	end
end

function Menu.open(name: string)
	current = name
	window.Visible = true
	task.spawn(function()
		local data = Net.get("Query"):InvokeServer(name)
		if not data then
			task.wait(0.3)
			data = current == name and Net.get("Query"):InvokeServer(name)
		end
		if data and current == name then
			render(data)
		end
	end)
end

local function buildWindow(gui: ScreenGui)
	local body, root = Studs.panel(gui, {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52),
		Size = UDim2.fromOffset(520, 340), Visible = false, ZIndex = 8,
	})
	window = root
	Studs.make("UIScale", { Scale = math.min(1, workspace.CurrentCamera.ViewportSize.Y / 430) }, root)
	titleLabel = Studs.label(body, "", { Size = UDim2.new(1, -60, 0, 34), TextSize = 22, TextColor3 = Studs.Gold })
	Studs.button(body, {
		text = "✖", color = "red", size = UDim2.fromOffset(42, 36),
		anchorPoint = Vector2.new(1, 0), position = UDim2.fromScale(1, 0), onClick = close,
	})
	list = Studs.make("ScrollingFrame", {
		Position = UDim2.fromOffset(0, 42), Size = UDim2.new(1, 0, 1, -42), BackgroundTransparency = 1,
		BorderSizePixel = 0, ScrollBarThickness = 6, ScrollBarImageColor3 = Studs.Gold,
		CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y,
	}, body)
	Studs.make("UIListLayout", { Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, list)
end

local function smallButton(gui: ScreenGui, icon: string, position: UDim2, anchor: Vector2, run: () -> ())
	Studs.button(gui, { text = icon, color = "navy", size = UDim2.fromOffset(42, 44), position = position, anchorPoint = anchor, onClick = run })
end

function Menu.start()
	local gui = Hud.gui()
	buildWindow(gui)

	-- a compact grid in the top left, clear of the thumbstick on phones
	local function spot(i: number): UDim2
		return UDim2.fromOffset(10 + ((i - 1) % 3) * 46, 62 + math.floor((i - 1) / 3) * 48)
	end
	for i, entry in rail do
		smallButton(gui, entry[1], spot(i), Vector2.zero, function()
			sound("Click")
			if current == entry[2] then
				close()
			else
				Menu.open(entry[2])
			end
		end)
	end
	smallButton(gui, "📨", spot(#rail + 1), Vector2.zero, function()
		pcall(function()
			if SocialService:CanSendGameInviteAsync(player) then
				SocialService:PromptGameInvite(player)
			end
		end)
	end)

	-- chain-reaction tools
	for i, tool in { { "🍌", "banana" }, { "🐦", "pigeons" }, { "📢", "horn" } } do
		smallButton(gui, tool[1], UDim2.new(1, -12 - (i - 1) * 52, 0.5, 46), Vector2.new(1, 0), function()
			if tool[2] == "horn" then
				sound("AirHorn")
			end
			Net.get("Action"):FireServer("tool", tool[2])
		end)
	end

	local newsLabel = Studs.label(gui, "", {
		AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 136), Size = UDim2.new(0.8, 0, 0, 30),
		TextSize = 18, TextColor3 = Studs.Gold,
	})
	local newsToken = 0
	local askedToNotify = false

	Net.get("Notice").OnClientEvent:Connect(function(kind, payload)
		if kind == "page" then
			Menu.open(payload)
		elseif kind == "news" then
			newsToken += 1
			local token = newsToken
			newsLabel.Text = payload
			task.delay(7, function()
				if token == newsToken then
					newsLabel.Text = ""
				end
			end)
		elseif kind == "replay" then
			close()
			Replay.play(payload)
		elseif kind == "uploaded" and not askedToNotify then
			-- after a success, never before
			askedToNotify = true
			task.delay(8, function()
				pcall(function()
					if ExperienceNotificationService:CanPromptOptInAsync() then
						ExperienceNotificationService:PromptOptIn()
					end
				end)
			end)
		end
	end)
end

return Menu

--[[
The HUD buttons (phone, daily, shop) and the windows. Pages come from the server
as rows; this draws them as cards, offer banners, day tiles or a list.
]]
local ExperienceNotificationService = game:GetService("ExperienceNotificationService")
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SocialService = game:GetService("SocialService")
local UserInputService = game:GetService("UserInputService")

local Net = require(ReplicatedStorage.Shared.Net)
local Kit = require(script.Parent.Parent.UI.Kit)
local Window = require(script.Parent.Parent.UI.Window)
local Hud = require(script.Parent.Hud)
local Map = require(script.Parent.Map)
local Replay = require(script.Parent.Replay)
local Phone = require(script.Parent.Phone)
local Radar = require(script.Parent.Radar)
local CameraController = require(script.Parent.CameraController)
local sound = require(script.Parent.Sound)

local Menu = {}
local player = Players.LocalPlayer
local make = Kit.make

local windows = {
	daily = { title = "Daily Rewards", icon = "🎁", color = "blue", tabs = {
		{ "Rewards", "daily", "gold", "days" }, { "Contracts", "contracts", "green", "list" }, { "Event", "event", "purple", "banner" },
	} },
	shop = { title = "Shop", icon = "🛒", color = "pink", tabs = {
		{ "Cameras", "gear", "blue", "grid" }, { "Kit", "kit", "teal", "grid" }, { "Rides", "vehicles", "orange", "grid" }, { "Robux", "shop", "green", "banner" },
		{ "Tools", "tools", "purple", "grid" }, { "Trade", "trade", "teal", "list" },
	} },
	index = { title = "Index", icon = "📘", color = "blue", tabs = {
		{ "Common", "index_Common", "grey", "grid" }, { "Uncommon", "index_Uncommon", "green", "grid" },
		{ "Rare", "index_Rare", "blue", "grid" }, { "Legendary", "index_Legendary", "gold", "grid" },
		{ "Moods", "album", "pink", "grid" }, { "My clips", "clips", "purple", "list" }, { "Ranking", "leaderboard", "red", "list" },
	} },
	home = { title = "My Home", icon = "🏠", color = "orange", tabs = {
		{ "Home", "home", "orange", "banner" }, { "Furniture", "furniture", "purple", "grid" }, { "Property", "property", "blue", "list" },
	} },
}

-- the free chain-reaction tools need no server page
local TOOLS = {
	{ text = "Banana peel", sub = "Key 1. Watch someone slip.", icon = "🍌", buttons = { { label = "Drop", color = "gold", action = "tool", arg = "banana" } } },
	{ text = "Bird seed", sub = "Key 2. Call the pigeons.", icon = "🐦", buttons = { { label = "Throw", color = "blue", action = "tool", arg = "pigeons" } } },
	{ text = "Air horn", sub = "Key 3. Everyone runs.", icon = "📢", buttons = { { label = "Honk", color = "red", action = "tool", arg = "horn" } } },
}

local ICONS = {
	Phone = "📱", Handycam = "📹", Cinema = "🎥", lens = "🔍", Skateboard = "🛹", Scooter = "🛴", Car = "🚗", Van = "🚐",
	Drone = "🛸", Chair = "🪑", Table = "🪵", Sofa = "🛋️", Bed = "🛏️", Plant = "🪴", Lamp = "💡", Ring = "⭕",
	Arcade = "🕹️", Play = "▶️",
}

-- card face colours for unlocked index entries and offer banners
local BANNERS = { "purple", "orange", "blue", "pink", "teal", "green" }

local current: { window: string, tab: number }?

-- an emoji at the start of a row's text becomes its picture
local function split(row: any): (string, string?)
	if row.icon then
		return row.text, row.icon
	end
	local first = utf8.codepoint(row.text, 1)
	if first and first > 0x2000 then
		local space = string.find(row.text, " ", 1, true)
		if space then
			return string.sub(row.text, space + 1), string.sub(row.text, 1, space - 1)
		end
	end
	for word, icon in ICONS do
		if string.find(row.text, word) then
			return row.text, icon
		end
	end
	return row.text, nil
end

local function press(button: any)
	sound("Click")
	if not button.action then
		return
	end
	if button.action == "invite" then
		pcall(function()
			if SocialService:CanSendGameInviteAsync(player) then
				SocialService:PromptGameInvite(player)
			end
		end)
		return
	end
	if button.action == "tool" and button.arg == "horn" then
		sound("AirHorn")
	end
	Net.get("Action"):FireServer(button.action, button.arg)
	if button.action == "goHome" or button.action == "leaveHome" or button.action == "spawnVehicle" or button.action == "tool" then
		Window.close()
	else
		-- show the result of the press (bought, claimed, equipped)
		local shown = current
		task.delay(0.6, function()
			if shown and current == shown then
				Menu.show(shown.window, shown.tab, true)
			end
		end)
	end
end

local function buttonRow(parent: Instance, buttons: { any }, size: UDim2, position: UDim2, anchor: Vector2)
	local row = make("Frame", { BackgroundTransparency = 1, Size = size, Position = position, AnchorPoint = anchor }, parent)
	make("UIListLayout", {
		FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder,
		HorizontalAlignment = Enum.HorizontalAlignment.Right,
	}, row)
	for i, button in buttons do
		Kit.button(row, {
			text = button.label, color = button.color or "blue", textSize = 18, layoutOrder = i,
			size = UDim2.new(1 / #buttons, -8 * (#buttons - 1) / #buttons, 1, 0),
			onClick = function()
				press(button)
			end,
		})
	end
end

local function scroller(body: Frame): ScrollingFrame
	local scroll = make("ScrollingFrame", {
		Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 8,
		ScrollBarImageColor3 = Color3.new(1, 1, 1), CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y,
	}, body)
	make("UIPadding", {
		PaddingTop = UDim.new(0, 6), PaddingBottom = UDim.new(0, 8), PaddingLeft = UDim.new(0, 6), PaddingRight = UDim.new(0, 14),
	}, scroll)
	return scroll
end

local function tile(parent: Instance, order: number, color: string?): Frame
	local card = make("Frame", { LayoutOrder = order, BackgroundColor3 = Color3.new(1, 1, 1) }, parent)
	Kit.round(card, 12)
	Kit.outline(card, 4)
	local colors = color and Kit.Buttons[color]
	Kit.gradient(card, if colors then colors[1] else Color3.fromRGB(74, 78, 92), if colors then colors[2] else Color3.fromRGB(44, 46, 58))
	return card
end

local function burst(parent: Instance, position: UDim2, size: number, transparency: number)
	make("ImageLabel", {
		BackgroundTransparency = 1, Image = Kit.RAYS, AnchorPoint = Vector2.new(0.5, 0.5), Position = position,
		Size = UDim2.fromOffset(size, size), ImageTransparency = transparency,
	}, parent)
end

local function picture(parent: Instance, icon: string, position: UDim2, size: number)
	make("TextLabel", {
		BackgroundTransparency = 1, Text = icon, TextScaled = true, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = position, Size = UDim2.fromOffset(size, size),
	}, parent)
end

local function grid(body: Frame, rows: { any }, default: string)
	local scroll = scroller(body)
	make("UIGridLayout", { CellSize = UDim2.fromOffset(144, 164), CellPadding = UDim2.fromOffset(10, 10), SortOrder = Enum.SortOrder.LayoutOrder }, scroll)
	for order, row in rows do
		local text, icon = split(row)
		local card = tile(scroll, order, nil)
		card.ClipsDescendants = true
		burst(card, UDim2.new(0.5, 0, 0, 56), 150, 0.82)
		local hasButtons = row.buttons and #row.buttons > 0
		picture(card, icon or default, UDim2.new(0.5, 0, 0, 40), 58)
		Kit.label(card, text, { Size = UDim2.new(1, -8, 0, 36), Position = UDim2.fromOffset(4, 72), TextSize = 16 })
		if row.sub then
			Kit.label(card, row.sub, {
				Size = UDim2.new(1, -8, 0, if hasButtons then 18 else 40), Position = UDim2.fromOffset(4, 108),
				TextSize = 13, TextColor3 = Kit.Dim,
			})
		end
		if hasButtons then
			buttonRow(card, row.buttons, UDim2.new(1, -10, 0, 34), UDim2.new(0.5, 0, 1, -4), Vector2.new(0.5, 1))
		end
	end
end

local function banners(body: Frame, rows: { any }, default: string)
	local scroll = scroller(body)
	make("UIListLayout", { Padding = UDim.new(0, 12), SortOrder = Enum.SortOrder.LayoutOrder }, scroll)
	for order, row in rows do
		local text, icon = split(row)
		local card = tile(scroll, order, BANNERS[(order - 1) % #BANNERS + 1])
		card.Size = UDim2.new(1, 0, 0, 104)
		card.ClipsDescendants = true
		burst(card, UDim2.fromOffset(56, 52), 170, 0.6)
		picture(card, icon or default, UDim2.fromOffset(56, 50), 68)
		local buttons = row.buttons or {}
		local wide = #buttons * 118
		Kit.label(card, text, {
			Size = UDim2.new(1, -118 - wide, 0, 44), Position = UDim2.fromOffset(110, 10), TextSize = 24,
			TextXAlignment = Enum.TextXAlignment.Left,
		})
		if row.sub then
			Kit.label(card, row.sub, {
				Size = UDim2.new(1, -118 - wide, 0, 40), Position = UDim2.fromOffset(110, 56), TextSize = 16,
				TextXAlignment = Enum.TextXAlignment.Left,
			})
		end
		if #buttons > 0 then
			buttonRow(card, buttons, UDim2.fromOffset(wide, 52), UDim2.new(1, -10, 0.5, 0), Vector2.new(1, 0.5))
		end
	end
end

local function list(body: Frame, rows: { any })
	local scroll = scroller(body)
	make("UIListLayout", { Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder }, scroll)
	for order, row in rows do
		local frame = tile(scroll, order, if #(row.buttons or {}) == 0 and not row.sub then "navy" else nil)
		frame.Size = UDim2.new(1, 0, 0, if row.sub then 68 else 52)
		local buttons = row.buttons or {}
		local wide = #buttons * 112
		Kit.label(frame, row.text .. (if row.sub then "\n" .. row.sub else ""), {
			Size = UDim2.new(1, -wide - 24, 1, 0), Position = UDim2.fromOffset(12, 0), TextSize = 18,
			TextXAlignment = Enum.TextXAlignment.Left,
		})
		if #buttons > 0 then
			buttonRow(frame, buttons, UDim2.fromOffset(wide, 44), UDim2.new(1, -8, 0.5, 0), Vector2.new(1, 0.5))
		end
	end
end

-- six days in two rows, and the big seventh beside them
local function days(body: Frame, rows: { any })
	for i, row in rows do
		local big = i == 7
		local column, line = (i - 1) % 3, math.floor((i - 1) / 3)
		local card = tile(body, i, if big then "gold" elseif line == 0 then "blue" else "purple")
		card.Size = if big then UDim2.new(0.27, -6, 1, -8) else UDim2.new(0.243, -10, 0.5, -10)
		card.Position = if big then UDim2.new(0.73, 2, 0, 4) else UDim2.new(column * 0.243, 4, line * 0.5, 4)
		card.ClipsDescendants = true
		burst(card, UDim2.fromScale(0.5, 0.45), if big then 340 else 180, 0.65)
		Kit.label(card, row.text, { Size = UDim2.new(1, 0, 0, 30), TextSize = 21 })
		picture(card, row.icon or "🪙", UDim2.fromScale(0.5, 0.42), if big then 100 else 56)
		Kit.label(card, row.sub or "", { Size = UDim2.new(1, 0, 0, 22), Position = UDim2.new(0, 0, 1, -66), TextSize = 18 })
		if row.buttons then
			buttonRow(card, row.buttons, UDim2.new(1, -14, 0, 38), UDim2.new(0.5, 0, 1, -4), Vector2.new(0.5, 1))
		end
	end
end

local function render(window: any, tab: any, data: any)
	local body = Window.clear()
	local layout = tab[4]
	if layout == "grid" then
		grid(body, data.rows, window.icon)
	elseif layout == "banner" then
		banners(body, data.rows, window.icon)
	elseif layout == "days" then
		days(body, data.rows)
	else
		list(body, data.rows)
	end
end

function Menu.show(name: string, index: number, refresh: boolean?)
	local window = windows[name]
	local tab = window.tabs[index]
	local shown = { window = name, tab = index }
	current = shown
	local tabs = {}
	for i, entry in window.tabs do
		table.insert(tabs, {
			label = entry[1], color = entry[3],
			run = function()
				sound("Click")
				Menu.show(name, i)
			end,
		})
	end
	Window.open(window.title, window.icon, window.color, tabs, index)
	Hud.setVisible(false)
	if not refresh then
		Window.clear()
	end
	task.spawn(function()
		local data
		if tab[2] == "tools" then
			data = { rows = TOOLS }
		else
			data = Net.get("Query"):InvokeServer(tab[2])
			if not data then
				task.wait(0.3)
				data = current == shown and Net.get("Query"):InvokeServer(tab[2])
			end
		end
		if data and current == shown then
			render(window, tab, data)
		end
	end)
end

-- shows a server page: on the phone if it is up or nothing else has it, else in its window
function Menu.open(page: string)
	if Phone.isOpen() and Phone.has(page) then
		Phone.openPage(page)
		return
	end
	for name, window in windows do
		for i, tab in window.tabs do
			if tab[2] == page then
				Menu.show(name, i)
				return
			end
		end
	end
	Phone.openPage(page)
end

function Menu.openMap()
	current = nil
	Phone.close()
	Hud.setVisible(false)
	Map.open()
end

local function apps()
	Phone.register({ title = "Camera", icon = "📷", color = "gold", run = function()
		CameraController.setViewfinder(true)
	end })
	Phone.register({ title = "CloutFeed", icon = "📱", color = "pink", tabs = { { "Feed", "feed" }, { "My clips", "clips" } } })
	Phone.register({ title = "GPS", icon = "🗺️", color = "purple", run = Menu.openMap })
	Phone.register({ title = "Garage", icon = "🚗", color = "orange", tabs = { { "Rides", "vehicles" }, { "Tuning", "tuning" } } })
	Phone.register({ title = "Property", icon = "🏠", color = "teal", tabs = { { "Property", "property" }, { "Home", "home" }, { "Decor", "furniture" } } })
	Phone.register({ title = "Index", icon = "📘", color = "blue", run = function()
		Menu.show("index", 1)
	end })
end

local function tileButton(parent: Instance, icon: string, caption: string, color: string, size: UDim2, position: UDim2, run: () -> ()): Frame
	local _, root = Kit.button(parent, {
		text = "", color = color, size = size, position = position,
		onClick = function()
			sound("Click")
			run()
		end,
	})
	local face = root:FindFirstChild("Face") :: Instance
	local wide = size.X.Offset > 120
	make("TextLabel", {
		BackgroundTransparency = 1, Text = icon, TextScaled = true, ZIndex = 2,
		Size = if wide then UDim2.fromOffset(52, 52) else UDim2.new(1, 0, 0.66, 0),
		Position = if wide then UDim2.fromOffset(8, 4) else UDim2.fromOffset(0, 2),
	}, face)
	Kit.label(face, caption, {
		Size = if wide then UDim2.new(1, -66, 1, 0) else UDim2.new(1, 0, 0.36, 0),
		Position = if wide then UDim2.fromOffset(62, 0) else UDim2.fromScale(0, 0.64),
		TextSize = if wide then 22 else 19, ZIndex = 3,
	})
	return root
end

function Menu.start()
	local gui = Hud.gui()

	apps()
	local column = make("Frame", {
		AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 14, 0.46, 0), Size = UDim2.fromOffset(180, 248),
		BackgroundTransparency = 1,
	}, gui)
	Hud.scale(column)
	tileButton(column, "📱", "Phone", "purple", UDim2.fromOffset(180, 82), UDim2.new(), function()
		Window.close()
		Phone.toggle()
	end)
	local daily = tileButton(column, "🎁", "Daily", "green", UDim2.fromOffset(86, 82), UDim2.fromOffset(0, 92), function()
		Phone.close()
		Menu.show("daily", 1)
	end)
	local dot = make("Frame", {
		Size = UDim2.fromOffset(22, 22), Position = UDim2.new(1, -14, 0, -8), BackgroundColor3 = Color3.fromRGB(255, 40, 60), ZIndex = 4,
	}, daily)
	Kit.round(dot, 11)
	Kit.outline(dot, 2)
	tileButton(column, "🛒", "Shop", "red", UDim2.fromOffset(86, 82), UDim2.fromOffset(94, 92), function()
		Phone.close()
		Menu.show("shop", 1)
	end)

	Window.onClose = function()
		current = nil
		Hud.setVisible(true)
		-- the dot goes once today's reward has been looked at
		dot.Visible = dot.Visible and not player:GetAttribute("SawDaily")
	end
	daily:FindFirstChild("Face").Activated:Connect(function()
		player:SetAttribute("SawDaily", true)
	end)
	Map.onOpen = function()
		current = nil
	end
	Map.start(Menu.openMap)
	Radar.start(Menu.openMap)
	ContextActionService:BindAction("TogglePhone", function(_, inputState)
		if inputState == Enum.UserInputState.Begin then
			Window.close()
			Phone.toggle()
		end
	end, false, Enum.KeyCode.ButtonY)

	UserInputService.InputBegan:Connect(function(input, handled)
		if handled then
			return
		end
		local tool = if input.KeyCode == Enum.KeyCode.One then TOOLS[1] elseif input.KeyCode == Enum.KeyCode.Two then TOOLS[2]
			elseif input.KeyCode == Enum.KeyCode.Three then TOOLS[3] else nil
		if tool then
			press(tool.buttons[1])
		elseif input.KeyCode == Enum.KeyCode.M then
			if Window.isOpen() then
				Window.close()
			else
				Menu.openMap()
			end
		end
	end)

	local askedToNotify = false
	Net.get("Notice").OnClientEvent:Connect(function(kind, payload)
		if kind == "page" then
			Menu.open(payload)
		elseif kind == "replay" then
			Window.close()
			Phone.close()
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

--[[
The HUD (Home, the left buttons, friend luck, progress bar, hotbar) and the windows. Pages come from the server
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
local PetData = require(script.Parent.PetData)
local FeedApp = require(script.Parent.FeedApp)
local PetsWindow = require(script.Parent.PetsWindow)
local sound = require(script.Parent.Sound)

local Menu = {}
local player = Players.LocalPlayer
local make = Kit.make

local windows = {
	daily = { title = "Quests", icon = "📜", color = "blue", tabs = {
		{ "Rewards", "daily", "gold", "days" }, { "Contracts", "contracts", "green", "list" }, { "Event", "event", "purple", "banner" },
	} },
	shop = { title = "Shop", icon = "🧺", color = "pink", tabs = {
		{ "Gamepasses", "passes", "pink", "list" }, { "Cameras", "gear", "blue", "grid" }, { "Kit", "kit", "teal", "grid" },
		{ "Rides", "vehicles", "orange", "grid" }, { "Style", "shop", "green", "banner" }, { "Tools", "tools", "purple", "grid" },
	} },
	bag = { title = "Inventory", icon = "🎒", color = "orange", tabs = {
		{ "Vouchers", "passes", "gold", "list" }, { "My clips", "clips", "purple", "list" }, { "Moods", "album", "pink", "grid" },
		{ "Common", "index_Common", "grey", "grid" }, { "Uncommon", "index_Uncommon", "green", "grid" },
		{ "Rare", "index_Rare", "blue", "grid" }, { "Legendary", "index_Legendary", "gold", "grid" },
		{ "Ranking", "leaderboard", "red", "list" },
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
	Kit.gradient(card, if colors then colors[1] else Color3.fromRGB(150, 130, 230), if colors then colors[2] else Color3.fromRGB(105, 85, 190))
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
	make("UIGridLayout", { CellSize = UDim2.fromOffset(145, 164), CellPadding = UDim2.fromOffset(10, 10), SortOrder = Enum.SortOrder.LayoutOrder }, scroll)
	for order, row in rows do
		local text, icon = split(row)
		local card = tile(scroll, order, BANNERS[(order - 1) % #BANNERS + 1])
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
	Map.open(nil)
end

local function apps()
	Phone.register({ title = "Camera", icon = "📷", color = "gold", run = function()
		CameraController.setViewfinder(true)
	end })
	Phone.register({ title = "CloutFeed", icon = "📱", color = "pink", run = function()
		Phone.close()
		Window.close()
		FeedApp.open()
	end })
	Phone.register({ title = "GPS", icon = "🗺️", color = "purple", run = Menu.openMap })
	Phone.register({ title = "Garage", icon = "🚗", color = "orange", tabs = { { "Rides", "vehicles" }, { "Tuning", "tuning" } } })
	Phone.register({ title = "Property", icon = "🏠", color = "teal", tabs = { { "Property", "property" }, { "Home", "home" }, { "Decor", "furniture" } } })
	Phone.register({ title = "Index", icon = "📘", color = "blue", run = function()
		Phone.close()
		PetsWindow.open("Index")
	end })
end

-- a white slanted label with its icon hanging over the right end, like the reference
local function sideButton(parent: Instance, order: number, key: string, emoji: string, caption: string, run: () -> ()): Frame
	local holder = make("Frame", { BackgroundTransparency = 1, Size = UDim2.fromOffset(190, 62), LayoutOrder = order }, parent)
	local _, root, text = Kit.button(holder, {
		text = caption, color = "white", textSize = 25, size = UDim2.fromOffset(158, 52), position = UDim2.fromOffset(0, 5),
		onClick = function()
			sound("Click")
			run()
		end,
	})
	root.Rotation = -3
	text.Position, text.Size = UDim2.fromOffset(6, 0), UDim2.new(1, -40, 1, 0)
	Kit.icon(holder, key, emoji, { Size = UDim2.fromOffset(60, 60), Position = UDim2.fromOffset(122, -2), Rotation = 6, ZIndex = 5 })
	return holder
end

local function openCamera()
	Window.close()
	CameraController.toggle()
end

local function hotbar(gui: ScreenGui)
	local slots = {
		{ "Banana", "🍌", function() press(TOOLS[1].buttons[1]) end }, { "Seed", "🐦", function() press(TOOLS[2].buttons[1]) end },
		{ "Horn", "📢", function() press(TOOLS[3].buttons[1]) end }, { "Camera", "📷", openCamera },
		{ "Phone", "📱", function()
			Window.close()
			Phone.toggle()
		end }, { "Map", "🗺️", function() Menu.openMap() end },
		{ "Eggs", "🥚", function()
			Phone.close()
			PetsWindow.open("Eggs")
		end },
		{ "Trade", "🤝", function()
			Phone.close()
			PetsWindow.open("Trade")
		end },
	}
	local bar = make("Frame", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -8), Size = UDim2.fromOffset(526, 60), BackgroundTransparency = 1 }, gui)
	Hud.scale(bar)
	make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, bar)
	for i, slot in slots do
		local button = make("TextButton", { LayoutOrder = i, Size = UDim2.fromOffset(60, 60), BackgroundColor3 = Color3.new(1, 1, 1), Text = "", AutoButtonColor = true }, bar)
		Kit.round(button, 10)
		Kit.outline(button, 3.5)
		Kit.icon(button, slot[1], slot[2], { Size = UDim2.fromOffset(38, 38), Position = UDim2.fromOffset(11, 14) })
		Kit.label(button, i .. ".", { Size = UDim2.fromOffset(22, 18), Position = UDim2.fromOffset(3, 1), TextSize = 16, TextXAlignment = Enum.TextXAlignment.Left })
		button.Activated:Connect(function()
			sound("Click")
			slot[3]()
		end)
	end
	local KEYS = { Enum.KeyCode.One, Enum.KeyCode.Two, Enum.KeyCode.Three, Enum.KeyCode.Four, Enum.KeyCode.Five, Enum.KeyCode.Six, Enum.KeyCode.Seven, Enum.KeyCode.Eight }
	UserInputService.InputBegan:Connect(function(input, handled)
		local index = not handled and table.find(KEYS, input.KeyCode)
		if index then
			slots[index][3]()
		end
	end)
end

-- "AURA 80%": how close the next rebirth is
local function aura(gui: ScreenGui)
	local track = make("TextButton", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -80), Size = UDim2.fromOffset(420, 32), BackgroundColor3 = Color3.new(1, 1, 1), Text = "", AutoButtonColor = false }, gui)
	Kit.round(track, 16)
	Kit.outline(track, 3.5)
	Hud.scale(track)
	local fill = make("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = Color3.new(1, 1, 1) }, track)
	Kit.round(fill, 16)
	Kit.gradient(fill, Color3.fromRGB(225, 255, 60), Color3.fromRGB(110, 215, 30))
	local label = Kit.label(track, "AURA 0%", { TextSize = 21, ZIndex = 3 })
	local function refresh()
		local leaderstats = player:FindFirstChild("leaderstats") :: any
		local data = PetData.data
		if not leaderstats or not data then
			return
		end
		local share = math.clamp(leaderstats.Clicks.Value / data.rebirthCost, 0, 1)
		fill.Visible = share > 0.03
		fill.Size = UDim2.fromScale(share, 1)
		label.Text = if share >= 1 then "AURA 100% · REBIRTH!" else `AURA {math.floor(share * 100)}%`
	end
	PetData.changed:Connect(refresh)
	task.spawn(function()
		player:WaitForChild("leaderstats"):WaitForChild("Clicks").Changed:Connect(refresh)
		refresh()
	end)
	track.Activated:Connect(function()
		sound("Click")
		Phone.close()
		PetsWindow.open("Rebirth")
	end)
end

local function friendLuck(gui: ScreenGui)
	local holder = make("Frame", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 12, 1, -10), Size = UDim2.fromOffset(250, 46), BackgroundTransparency = 1 }, gui)
	Hud.scale(holder)
	Kit.icon(holder, "Luck", "🍀", { Size = UDim2.fromOffset(44, 44) })
	local label = Kit.label(holder, "", { Size = UDim2.new(1, -50, 1, 0), Position = UDim2.fromOffset(50, 0), TextSize = 22, TextXAlignment = Enum.TextXAlignment.Left })
	local function refresh()
		label.Text = `+{player:GetAttribute("FriendLuck") or 0}% Friend Luck`
	end
	player:GetAttributeChangedSignal("FriendLuck"):Connect(refresh)
	refresh()
end

function Menu.start()
	local gui = Hud.gui()

	apps()
	local column = make("Frame", {
		AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 14, 0.46, 0), Size = UDim2.fromOffset(190, 280),
		BackgroundTransparency = 1,
	}, gui)
	Hud.scale(column)
	make("UIListLayout", { Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder }, column)
	local function window(name: string)
		Phone.close()
		Menu.show(name, 1)
	end
	sideButton(column, 1, "Inventory", "🎒", "Inventory", function()
		window("bag")
	end)
	sideButton(column, 2, "Shop", "🧺", "Shop", function()
		window("shop")
	end)
	local daily = sideButton(column, 3, "Quest", "📜", "Quest", function()
		window("daily")
		player:SetAttribute("SawDaily", true)
	end)
	sideButton(column, 4, "Pets", "🐶", "Pets", function()
		Phone.close()
		PetsWindow.open("Pets")
	end)
	local dot = make("Frame", {
		Size = UDim2.fromOffset(22, 22), Position = UDim2.fromOffset(0, -4), BackgroundColor3 = Color3.fromRGB(255, 40, 60), ZIndex = 6,
	}, daily)
	Kit.round(dot, 11)
	Kit.outline(dot, 2)

	local top = Hud.holder(UDim2.fromOffset(170, 52), UDim2.new(0.5, 0, 0, 10), Vector2.new(0.5, 0))
	Kit.button(top, { text = "🏠 Home", color = "green", textSize = 30, size = UDim2.fromScale(1, 1), onClick = function()
		sound("Click")
		Window.close()
		Net.get("Action"):FireServer("goHome")
	end })
	hotbar(gui)
	aura(gui)
	friendLuck(gui)
	Hud.onAdd = function()
		window("shop")
	end
	PetsWindow.onShow = function()
		current = nil
		Hud.setVisible(false)
	end
	PetsWindow.start()
	FeedApp.start()

	Window.onClose = function()
		current = nil
		Hud.setVisible(true)
		-- the dot goes once today's reward has been looked at
		dot.Visible = dot.Visible and not player:GetAttribute("SawDaily")
	end
	Map.onOpen = function()
		current = nil
		Phone.close()
		Hud.setVisible(false)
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
		if input.KeyCode == Enum.KeyCode.M then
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

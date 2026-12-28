--[[
The in-game smartphone. Each app is an entry in APPS: either `run` (camera, map,
index) or `tabs` of server pages drawn on the phone screen.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Net = require(ReplicatedStorage.Shared.Net)
local Kit = require(script.Parent.Parent.UI.Kit)
local sound = require(script.Parent.Sound)

local Phone = {}
local player = Players.LocalPlayer
local make = Kit.make

export type App = { title: string, icon: string, color: string, run: (() -> ())?, tabs: { { string } }? }

local APPS: { App } = {}
local gui: ScreenGui
local body: Frame
local header: TextLabel
local backRoot: Frame
local clockLabel: TextLabel
local popScale: UIScale
local shown: { app: App, tab: number }?

-- actions that take you somewhere else, so the phone goes away
local LEAVES = { spawnVehicle = true, goProperty = true, goHome = true, leaveHome = true, route = true, watch = true, feedWatch = true }

function Phone.register(app: App)
	table.insert(APPS, app)
end

local function find(page: string): (App?, number)
	for _, app in APPS do
		for i, tab in app.tabs or {} do
			if tab[2] == page then
				return app, i
			end
		end
	end
	return nil, 0
end

function Phone.has(page: string): boolean
	return find(page) ~= nil
end

function Phone.isOpen(): boolean
	return gui ~= nil and gui.Enabled
end

function Phone.close()
	if Phone.isOpen() then
		gui.Enabled = false
		shown = nil
	end
end

local function scroller(top: number): ScrollingFrame
	local scroll = make("ScrollingFrame", {
		Position = UDim2.fromOffset(0, top), Size = UDim2.new(1, 0, 1, -top), BackgroundTransparency = 1, BorderSizePixel = 0,
		ScrollBarThickness = 4, CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y,
	}, body)
	make("UIListLayout", { Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, scroll)
	make("UIPadding", { PaddingLeft = UDim.new(0, 4), PaddingRight = UDim.new(0, 8), PaddingTop = UDim.new(0, 2) }, scroll)
	return scroll
end

local showApp: (App, number, boolean?) -> ()

local function press(button: any)
	sound("Click")
	if not button.action then
		return
	end
	Net.get("Action"):FireServer(button.action, button.arg)
	if LEAVES[button.action] then
		Phone.close()
		return
	end
	local at = shown
	task.delay(0.6, function()
		if at and shown == at then
			showApp(at.app, at.tab, true)
		end
	end)
end

local function card(parent: Instance, order: number, row: any)
	local buttons = row.buttons or {}
	local height = 14 + 24 + (if row.sub then 34 else 0) + (if #buttons > 0 then 44 else 0)
	local frame = make("Frame", { LayoutOrder = order, Size = UDim2.new(1, 0, 0, height), BackgroundColor3 = Color3.fromRGB(34, 38, 54) }, parent)
	Kit.round(frame, 14)
	Kit.outline(frame, 1, Kit.Edge).Transparency = 0.7
	Kit.label(frame, row.text, { Size = UDim2.new(1, -20, 0, 24), Position = UDim2.fromOffset(10, 8), TextSize = 17, TextXAlignment = Enum.TextXAlignment.Left })
	if row.sub then
		Kit.label(frame, row.sub, {
			Size = UDim2.new(1, -20, 0, 34), Position = UDim2.fromOffset(10, 32), TextSize = 13, TextColor3 = Kit.Dim,
			TextXAlignment = Enum.TextXAlignment.Left,
		})
	end
	for i, button in buttons do
		Kit.button(frame, {
			text = button.label, color = button.color or "blue", textSize = 15,
			size = UDim2.new(1 / #buttons, -12, 0, 36), position = UDim2.new((i - 1) / #buttons, 8, 1, -44),
			onClick = function()
				press(button)
			end,
		})
	end
end

local function home()
	shown = nil
	body:ClearAllChildren()
	header.Text = ""
	backRoot.Visible = false
	local grid = make("Frame", { Size = UDim2.new(1, 0, 1, 0), BackgroundTransparency = 1 }, body)
	make("UIGridLayout", {
		CellSize = UDim2.fromOffset(86, 104), CellPadding = UDim2.fromOffset(10, 10), SortOrder = Enum.SortOrder.LayoutOrder,
		HorizontalAlignment = Enum.HorizontalAlignment.Center,
	}, grid)
	for order, app in APPS do
		local cell = make("Frame", { LayoutOrder = order, BackgroundTransparency = 1 }, grid)
		local _, _, label = Kit.button(cell, {
			text = app.icon, color = app.color, textSize = 38, size = UDim2.fromOffset(76, 78), position = UDim2.fromOffset(5, 0),
			onClick = function()
				sound("Click")
				if app.run then
					Phone.close()
					app.run()
				else
					showApp(app, 1)
				end
			end,
		})
		label.TextSize = 38
		Kit.label(cell, app.title, { Size = UDim2.new(1, 0, 0, 20), Position = UDim2.fromOffset(0, 82), TextSize = 13 })
	end
end

showApp = function(app: App, index: number, refresh: boolean?)
	local at = { app = app, tab = index }
	shown = at
	local tabs = app.tabs :: { { string } }
	if not refresh then
		body:ClearAllChildren()
	end
	header.Text = app.title
	backRoot.Visible = true
	task.spawn(function()
		local data = Net.get("Query"):InvokeServer(tabs[index][2])
		if not data then
			task.wait(0.3)
			data = shown == at and Net.get("Query"):InvokeServer(tabs[index][2])
		end
		if not data or shown ~= at then
			return
		end
		body:ClearAllChildren()
		local top = 0
		if #tabs > 1 then
			top = 44
			for i, tab in tabs do
				Kit.button(body, {
					text = tab[1], color = if i == index then app.color else "navy", textSize = 14,
					size = UDim2.new(1 / #tabs, -6, 0, 34), position = UDim2.new((i - 1) / #tabs, 3, 0, 0),
					onClick = function()
						sound("Click")
						showApp(app, i)
					end,
				})
			end
		end
		local scroll = scroller(top)
		for order, row in data.rows do
			card(scroll, order, row)
		end
	end)
end

local function build()
	gui = make("ScreenGui", {
		Name = "CaughtPhone", ResetOnSpawn = false, DisplayOrder = 9, Enabled = false, ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	}, player:WaitForChild("PlayerGui"))
	local holder = make("Frame", {
		AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -16, 0.5, 0), Size = UDim2.fromOffset(330, 620), BackgroundTransparency = 1,
	}, gui)
	local fit = make("UIScale", {}, holder)
	local function resize()
		local height = workspace.CurrentCamera.ViewportSize.Y
		if height > 10 then
			fit.Scale = math.min((height - 60) / 620, 1.3)
		end
	end
	resize()
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(resize)
	local pop = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, holder)
	popScale = make("UIScale", {}, pop)
	-- brushed metal shell around a dark screen
	local shell = make("TextButton", { Size = UDim2.fromScale(1, 1), Text = "", AutoButtonColor = false, Modal = true, BackgroundColor3 = Color3.new(1, 1, 1) }, pop)
	Kit.round(shell, 46)
	Kit.outline(shell, 2, Kit.Edge)
	Kit.gradient(shell, Color3.fromRGB(120, 128, 146), Color3.fromRGB(38, 42, 54), 65)
	local screen = make("Frame", { Position = UDim2.fromOffset(8, 8), Size = UDim2.new(1, -16, 1, -16), BackgroundColor3 = Color3.new(1, 1, 1) }, shell)
	Kit.round(screen, 40)
	Kit.gradient(screen, Color3.fromRGB(28, 30, 58), Color3.fromRGB(8, 10, 18))
	local island = make("Frame", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 10), Size = UDim2.fromOffset(94, 24), BackgroundColor3 = Color3.new() }, screen)
	Kit.round(island, 12)
	clockLabel = Kit.label(screen, "", { Size = UDim2.fromOffset(60, 20), Position = UDim2.fromOffset(28, 12), TextSize = 14 })
	Kit.label(screen, "4K 📶", { Size = UDim2.fromOffset(60, 20), Position = UDim2.new(1, -88, 0, 12), TextSize = 13 })
	header = Kit.label(screen, "", { Size = UDim2.new(1, -120, 0, 34), Position = UDim2.fromOffset(60, 44), TextSize = 22 })
	local _, back = Kit.button(screen, {
		text = "‹", color = "navy", textSize = 26, size = UDim2.fromOffset(40, 34), position = UDim2.fromOffset(14, 44), onClick = home,
	})
	backRoot = back
	Kit.button(screen, {
		text = "✖", color = "red", textSize = 16, size = UDim2.fromOffset(40, 34), position = UDim2.new(1, -54, 0, 44), onClick = Phone.close,
	})
	body = make("Frame", { Position = UDim2.fromOffset(12, 92), Size = UDim2.new(1, -24, 1, -130), BackgroundTransparency = 1 }, screen)
	local bar = make("TextButton", {
		AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -10), Size = UDim2.fromOffset(120, 8), Text = "",
		BackgroundColor3 = Color3.new(1, 1, 1),
	}, screen)
	Kit.round(bar, 4)
	bar.Activated:Connect(home)
end

local function raise()
	if not gui then
		build()
	end
	clockLabel.Text = os.date("%H:%M") :: string
	if not gui.Enabled then
		gui.Enabled = true
		popScale.Scale = 0.8
		TweenService:Create(popScale, TweenInfo.new(0.2, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	end
end

function Phone.open()
	raise()
	home()
end

function Phone.openPage(page: string)
	local app, tab = find(page)
	if app then
		raise()
		showApp(app, tab)
	end
end

function Phone.toggle()
	if Phone.isOpen() then
		Phone.close()
	else
		Phone.open()
	end
end

return Phone

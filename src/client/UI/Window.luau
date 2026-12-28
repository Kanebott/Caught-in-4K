--[[
The one big window every menu uses: white sheet, magenta title bar with sparkles, a big
red X tilted over the top-right corner and tabs down the outside of the right edge.
The game behind it is blurred.
]]
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local Kit = require(script.Parent.Kit)
local make = Kit.make

local Window = {}
Window.onClose = nil :: (() -> ())?
Window.body = nil :: Frame?

local WIDTH, HEIGHT, HEADER = 660, 450, 68
Window.token = 0 -- goes up on every open, so content can tell it was replaced

local gui: ScreenGui
local backdrop: TextButton
local blur: BlurEffect
local holder: Frame
local popScale: UIScale
local fitScale: UIScale
local header: Frame
local titleLabel: TextLabel
local iconLabel: TextLabel
local tabColumn: Frame
local width, height = WIDTH, HEIGHT

local function fit()
	local size = workspace.CurrentCamera.ViewportSize
	if size.X < 10 then
		return
	end
	-- room for the tabs on the right and the icon over the top-left corner
	fitScale.Scale = math.min((size.X - 40) / (width + 190), (size.Y - 40) / (height + 80), 1.5)
end

local function build()
	gui = make("ScreenGui", {
		Name = "CaughtWindow", ResetOnSpawn = false, DisplayOrder = 10, IgnoreGuiInset = true, Enabled = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	}, Players.LocalPlayer:WaitForChild("PlayerGui"))

	backdrop = make("TextButton", {
		Size = UDim2.fromScale(1, 1), Text = "", AutoButtonColor = false, BackgroundColor3 = Color3.fromRGB(20, 16, 40),
		Modal = true, -- frees the mouse while the viewfinder has it locked
		BackgroundTransparency = 0.75,
	}, gui)
	blur = make("BlurEffect", { Name = "CaughtWindowBlur", Size = 14, Enabled = false }, Lighting)
	holder = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, -40, 0.5, 14),
		Size = UDim2.fromOffset(WIDTH, HEIGHT), BackgroundTransparency = 1,
	}, gui)
	fitScale = make("UIScale", {}, holder)

	-- the pop-in has its own frame so it never fights the screen fit
	local pop = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1,
	}, holder)
	popScale = make("UIScale", {}, pop)

	local frame = make("TextButton", { -- swallows clicks so they do not reach the backdrop
		Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), Text = "", AutoButtonColor = false,
	}, pop)
	Kit.round(frame, 16)
	Kit.outline(frame, 5)
	Kit.sheet(frame, 16)

	header = make("Frame", { Size = UDim2.new(1, 0, 0, HEADER), BackgroundColor3 = Color3.new(1, 1, 1) }, frame)
	Kit.round(header, 16)
	Kit.outline(header, 4)
	Kit.gradient(header, Color3.fromRGB(255, 90, 190), Color3.fromRGB(215, 25, 135))
	titleLabel = Kit.label(header, "", { Size = UDim2.new(1, -40, 1, 0), Position = UDim2.fromOffset(20, 0), TextSize = 42, ZIndex = 2 })
	for i, spot in { { 0.14, 0.3, 26 }, { 0.2, 0.7, 16 }, { 0.8, 0.68, 24 }, { 0.85, 0.28, 15 } } do
		make("TextLabel", {
			Name = "Sparkle" .. i, BackgroundTransparency = 1, Text = "✦", TextColor3 = Color3.new(1, 1, 1), TextScaled = true,
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(spot[1], spot[2]), Size = UDim2.fromOffset(spot[3], spot[3]), ZIndex = 2,
		}, header)
	end
	iconLabel = make("TextLabel", {
		BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(28, 14),
		Size = UDim2.fromOffset(80, 80), TextScaled = true, Rotation = -14, ZIndex = 3,
	}, pop)
	local _, cross = Kit.button(pop, {
		text = "X", color = "red", textSize = 46, size = UDim2.fromOffset(76, 72),
		anchorPoint = Vector2.new(0.5, 0.5), position = UDim2.new(1, -10, 0, 8),
		onClick = function()
			Window.close()
		end,
	})
	cross.Rotation = 10
	cross.ZIndex = 5

	Window.body = make("Frame", {
		Position = UDim2.fromOffset(12, HEADER + 10), Size = UDim2.new(1, -24, 1, -HEADER - 22),
		BackgroundTransparency = 1,
	}, frame)
	tabColumn = make("Frame", {
		Position = UDim2.new(1, 12, 0, HEADER), Size = UDim2.new(0, 140, 1, -HEADER), BackgroundTransparency = 1,
	}, pop)
	make("UIListLayout", { Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, tabColumn)

	backdrop.Activated:Connect(function()
		Window.close()
	end)
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(fit)
end

function Window.isOpen(): boolean
	return gui ~= nil and gui.Enabled
end

function Window.close()
	if not Window.isOpen() then
		return
	end
	gui.Enabled = false
	blur.Enabled = false
	if Window.onClose then
		Window.onClose()
	end
end

-- tabs: { { label, color, run } }, `selected` is the index of the lit one
function Window.open(title: string, icon: string, _color: string, tabs: { any }?, selected: number?, size: Vector2?): number
	if not gui then
		build()
	end
	Window.token += 1
	width, height = if size then size.X else WIDTH, if size then size.Y else HEIGHT
	holder.Size = UDim2.fromOffset(width, height)
	fit()
	titleLabel.Text = title
	iconLabel.Text = icon

	for _, child in tabColumn:GetChildren() do
		if child:IsA("Frame") then
			child:Destroy()
		end
	end
	for i, tab in tabs or {} do
		local lit = i == selected
		Kit.button(tabColumn, {
			text = tab.label, color = tab.color, size = UDim2.fromOffset(if lit then 138 else 124, 42),
			layoutOrder = i, textSize = if lit then 20 else 17, onClick = tab.run,
		})
	end

	if not gui.Enabled then
		gui.Enabled = true
		fit()
		popScale.Scale = 0.7
		TweenService:Create(popScale, TweenInfo.new(0.25, Enum.EasingStyle.Back), { Scale = 1 }):Play()
		blur.Enabled = true
	end
	return Window.token
end

-- empties the body, ready for new content
function Window.clear(): Frame
	local body = Window.body :: Frame
	body:ClearAllChildren()
	return body
end

return Window

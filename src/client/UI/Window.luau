--[[
The one big window every menu uses: tinted full-screen backdrop with turning
rays and drifting confetti, a coloured header with a tilted icon hanging over
the corner and a red X, and tabs stacked down the outside of the right edge.
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Studs = require(script.Parent.Studs)
local make = Studs.make

local Window = {}
Window.onClose = nil :: (() -> ())?
Window.body = nil :: Frame?

local WIDTH, HEIGHT, HEADER = 660, 450, 68

local gui: ScreenGui
local backdrop: TextButton
local rays: ImageLabel
local holder: Frame
local popScale: UIScale
local fitScale: UIScale
local header: Frame
local headerGradient: UIGradient
local titleLabel: TextLabel
local iconLabel: TextLabel
local tabColumn: Frame
local confetti: { { object: GuiObject, speed: number, spin: number, x: number } } = {}
local spin: RBXScriptConnection?

local function fit()
	local size = workspace.CurrentCamera.ViewportSize
	if size.X < 10 then
		return
	end
	-- room for the tabs on the right and the icon over the top-left corner
	fitScale.Scale = math.min((size.X - 40) / (WIDTH + 190), (size.Y - 40) / (HEIGHT + 60), 1.5)
end

local function build()
	gui = make("ScreenGui", {
		Name = "CaughtWindow", ResetOnSpawn = false, DisplayOrder = 10, IgnoreGuiInset = true, Enabled = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	}, Players.LocalPlayer:WaitForChild("PlayerGui"))

	backdrop = make("TextButton", {
		Size = UDim2.fromScale(1, 1), Text = "", AutoButtonColor = false, BackgroundColor3 = Color3.new(1, 1, 1),
		Modal = true, -- frees the mouse while the viewfinder has it locked
		BackgroundTransparency = 0.2, ClipsDescendants = true,
	}, gui)
	make("UIGradient", { Name = "Tint", Rotation = 90 }, backdrop)
	rays = make("ImageLabel", {
		BackgroundTransparency = 1, Image = Studs.RAYS, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1.8, 1.8), SizeConstraint = Enum.SizeConstraint.RelativeXX,
		ImageTransparency = 0.6,
	}, backdrop)
	local random = Random.new(4)
	local shapes = { "⭐", "🪙", "💎", "💵", "❤️", "" }
	for i = 1, 22 do
		local shape = shapes[i % #shapes + 1]
		local x, y = random:NextNumber(), random:NextNumber()
		local piece: GuiObject
		if shape == "" then
			piece = make("Frame", {
				Size = UDim2.fromOffset(16, 16), BackgroundColor3 = Color3.fromHSV(random:NextNumber(), 0.8, 1),
			}, backdrop)
			Studs.outline(piece, 2)
		else
			piece = make("TextLabel", {
				Size = UDim2.fromOffset(34, 34), BackgroundTransparency = 1, Text = shape, TextScaled = true,
			}, backdrop)
		end
		piece.Position = UDim2.fromScale(x, y)
		piece.Rotation = random:NextNumber(-40, 40)
		table.insert(confetti, { object = piece, speed = random:NextNumber(0.01, 0.035), spin = random:NextNumber(-30, 30), x = x })
	end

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
		Size = UDim2.fromScale(1, 1), BackgroundColor3 = Studs.Dark, Text = "", AutoButtonColor = false,
	}, pop)
	Studs.round(frame, 16)
	Studs.outline(frame, 6)

	header = make("Frame", { Size = UDim2.new(1, 0, 0, HEADER), BackgroundColor3 = Color3.new(1, 1, 1) }, frame)
	Studs.round(header, 16)
	Studs.outline(header, 3)
	headerGradient = make("UIGradient", { Rotation = 90 }, header)
	Studs.studs(header, 0.7, 16)
	titleLabel = Studs.label(header, "", {
		Position = UDim2.fromOffset(98, 0), Size = UDim2.new(1, -180, 1, 0), TextSize = 40,
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2,
	})
	iconLabel = make("TextLabel", {
		BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(42, 22),
		Size = UDim2.fromOffset(92, 92), TextScaled = true, Rotation = -14, ZIndex = 3,
	}, pop)
	Studs.button(header, {
		text = "X", color = "red", textSize = 30, size = UDim2.fromOffset(54, 52),
		anchorPoint = Vector2.new(1, 0.5), position = UDim2.new(1, -10, 0.5, 2),
		onClick = function()
			Window.close()
		end,
	})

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

local function animate(delta: number)
	rays.Rotation = (rays.Rotation + delta * 7) % 360
	for _, piece in confetti do
		local y = piece.object.Position.Y.Scale + piece.speed * delta
		if y > 1.05 then
			y = -0.05
		end
		piece.object.Position = UDim2.fromScale(piece.x, y)
		piece.object.Rotation += piece.spin * delta
	end
end

function Window.isOpen(): boolean
	return gui ~= nil and gui.Enabled
end

function Window.close()
	if not Window.isOpen() then
		return
	end
	gui.Enabled = false
	if spin then
		spin:Disconnect()
		spin = nil
	end
	if Window.onClose then
		Window.onClose()
	end
end

-- tabs: { { label, color, run } }, `selected` is the index of the lit one
function Window.open(title: string, icon: string, color: string, tabs: { any }?, selected: number?)
	if not gui then
		build()
	end
	local colors = Studs.Buttons[color]
	headerGradient.Color = ColorSequence.new(colors[1], colors[2])
	local tint = backdrop:FindFirstChild("Tint") :: UIGradient
	tint.Color = ColorSequence.new(colors[1], colors[2]:Lerp(Color3.new(), 0.25))
	rays.ImageColor3 = colors[1]:Lerp(Color3.new(1, 1, 1), 0.5)
	titleLabel.Text = title
	iconLabel.Text = icon

	for _, child in tabColumn:GetChildren() do
		if child:IsA("Frame") then
			child:Destroy()
		end
	end
	for i, tab in tabs or {} do
		local lit = i == selected
		Studs.button(tabColumn, {
			text = tab.label, color = tab.color, size = UDim2.fromOffset(if lit then 138 else 124, 42),
			layoutOrder = i, textSize = if lit then 20 else 17, onClick = tab.run,
		})
	end

	if not gui.Enabled then
		gui.Enabled = true
		fit()
		popScale.Scale = 0.7
		TweenService:Create(popScale, TweenInfo.new(0.25, Enum.EasingStyle.Back), { Scale = 1 }):Play()
		spin = RunService.RenderStepped:Connect(animate)
	end
end

-- empties the body, ready for new content
function Window.clear(): Frame
	local body = Window.body :: Frame
	body:ClearAllChildren()
	return body
end

return Window

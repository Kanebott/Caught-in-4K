-- Small stud-style UI kit (navy panels, gold trim, lipped buttons). Code only, no images.
local TweenService = game:GetService("TweenService")

local Studs = {}

local INK = Color3.fromRGB(20, 26, 42)
Studs.Gold = Color3.fromRGB(255, 205, 80)
Studs.Green = Color3.fromRGB(124, 255, 91)
Studs.Dim = Color3.fromRGB(201, 210, 223)

Studs.Buttons = {
	navy = { Color3.fromRGB(58, 65, 78), Color3.fromRGB(32, 37, 48), Color3.fromRGB(120, 130, 150) },
	gold = { Color3.fromRGB(255, 205, 80), Color3.fromRGB(214, 148, 22), Color3.fromRGB(255, 243, 168) },
	green = { Color3.fromRGB(110, 209, 58), Color3.fromRGB(62, 154, 27), Color3.fromRGB(184, 242, 122) },
	red = { Color3.fromRGB(232, 69, 60), Color3.fromRGB(169, 42, 36), Color3.fromRGB(255, 138, 128) },
	blue = { Color3.fromRGB(63, 169, 245), Color3.fromRGB(31, 111, 191), Color3.fromRGB(158, 216, 255) },
	purple = { Color3.fromRGB(155, 93, 229), Color3.fromRGB(94, 47, 166), Color3.fromRGB(215, 183, 255) },
	grey = { Color3.fromRGB(140, 150, 163), Color3.fromRGB(90, 98, 112), Color3.fromRGB(210, 216, 224) },
}

local function make(className: string, props: { [string]: any }, parent: Instance?): any
	local object = Instance.new(className)
	for key, value in props do
		(object :: any)[key] = value
	end
	object.Parent = parent
	return object
end
Studs.make = make

local function round(object: Instance, radius: number)
	make("UICorner", { CornerRadius = UDim.new(0, radius) }, object)
end

local function outline(object: Instance, thickness: number, color: Color3?)
	make("UIStroke", { Thickness = thickness, Color = color or INK, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, object)
end

function Studs.label(parent: Instance, text: string, props: { [string]: any }?): TextLabel
	local label = make("TextLabel", {
		BackgroundTransparency = 1,
		Size = UDim2.fromScale(1, 1),
		Font = Enum.Font.FredokaOne,
		Text = text,
		TextColor3 = Color3.new(1, 1, 1),
		TextSize = 18,
		TextWrapped = true,
	}, parent)
	for key, value in props or {} do
		(label :: any)[key] = value
	end
	make("UIStroke", { Thickness = 2, Color = INK, ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual }, label)
	return label
end

-- returns (body, root). Position/size the root, put content in the body.
function Studs.panel(parent: Instance, props: { [string]: any }): (Frame, Frame)
	local root = make("Frame", { BackgroundTransparency = 1 }, nil)
	for key, value in props do
		root[key] = value
	end
	local shadow = make("Frame", {
		Size = UDim2.fromScale(1, 1), Position = UDim2.fromOffset(0, 6),
		BackgroundColor3 = Color3.new(), BackgroundTransparency = 0.5,
	}, root)
	round(shadow, 14)
	local back = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1) }, root)
	round(back, 14)
	outline(back, 3.5)
	make("UIGradient", {
		Rotation = 90,
		Color = ColorSequence.new(Color3.fromRGB(38, 46, 72), Color3.fromRGB(24, 30, 50)),
	}, back)
	local trim = make("Frame", {
		Size = UDim2.new(1, -10, 1, -10), Position = UDim2.fromOffset(5, 5), BackgroundTransparency = 1,
	}, back)
	round(trim, 10)
	outline(trim, 2, Studs.Gold)
	local body = make("Frame", {
		Size = UDim2.new(1, -24, 1, -20), Position = UDim2.fromOffset(12, 10), BackgroundTransparency = 1,
	}, root)
	root.Parent = parent
	return body, root
end

-- returns (face, root, textLabel)
function Studs.button(parent: Instance, props: { text: string, color: string?, size: UDim2, position: UDim2?, anchorPoint: Vector2?, layoutOrder: number?, onClick: (() -> ())? }): (TextButton, Frame, TextLabel)
	local colors = Studs.Buttons[props.color or "green"]
	local root = make("Frame", {
		BackgroundTransparency = 1, Size = props.size,
		Position = props.position or UDim2.new(), AnchorPoint = props.anchorPoint or Vector2.zero,
		LayoutOrder = props.layoutOrder or 0,
	}, parent)
	local lip = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = colors[2] }, root)
	round(lip, 10)
	outline(lip, 3)
	local face = make("TextButton", {
		Size = UDim2.new(1, 0, 1, -5), BackgroundColor3 = colors[1], Text = "", AutoButtonColor = false,
	}, root)
	round(face, 10)
	outline(face, 3)
	local shine = make("Frame", {
		Size = UDim2.new(1, -8, 0.3, 0), Position = UDim2.fromOffset(4, 3),
		BackgroundColor3 = colors[3], BackgroundTransparency = 0.5,
	}, face)
	round(shine, 6)
	local text = Studs.label(face, props.text, { Font = Enum.Font.GothamBlack, ZIndex = 2 })
	local function press(down: boolean)
		TweenService:Create(face, TweenInfo.new(0.06), { Position = UDim2.fromOffset(0, down and 4 or 0) }):Play()
	end
	face.MouseButton1Down:Connect(function()
		press(true)
	end)
	face.MouseButton1Up:Connect(function()
		press(false)
	end)
	face.MouseLeave:Connect(function()
		press(false)
	end)
	if props.onClick then
		face.Activated:Connect(props.onClick)
	end
	return face, root, text
end

function Studs.recolor(face: TextButton, color: string)
	local colors = Studs.Buttons[color]
	face.BackgroundColor3 = colors[1]
	local lip = face.Parent:FindFirstChild("Frame") :: Frame
	lip.BackgroundColor3 = colors[2]
end

return Studs

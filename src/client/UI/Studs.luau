--[[
The UI kit: thick black outlines, burning colours, studded faces and chunky
lipped buttons, after the reference video. Code only; the two images are the
stud texture and the light rays.
]]
local TweenService = game:GetService("TweenService")

local Studs = {}

Studs.STUD = "rbxassetid://3014551673"
Studs.RAYS = "rbxassetid://101267161684975"
Studs.INK = Color3.fromRGB(12, 12, 16)
Studs.Gold = Color3.fromRGB(255, 214, 46)
Studs.Green = Color3.fromRGB(120, 255, 60)
Studs.Dim = Color3.fromRGB(214, 222, 236)
Studs.Dark = Color3.fromRGB(34, 36, 46)

-- top, bottom, lip
Studs.Buttons = {
	navy = { Color3.fromRGB(74, 80, 104), Color3.fromRGB(52, 56, 76), Color3.fromRGB(30, 32, 44) },
	gold = { Color3.fromRGB(255, 232, 40), Color3.fromRGB(255, 170, 0), Color3.fromRGB(184, 108, 0) },
	orange = { Color3.fromRGB(255, 178, 30), Color3.fromRGB(255, 112, 0), Color3.fromRGB(176, 66, 0) },
	green = { Color3.fromRGB(150, 255, 40), Color3.fromRGB(40, 205, 20), Color3.fromRGB(20, 122, 10) },
	red = { Color3.fromRGB(255, 80, 100), Color3.fromRGB(235, 10, 55), Color3.fromRGB(148, 0, 34) },
	pink = { Color3.fromRGB(255, 90, 180), Color3.fromRGB(240, 20, 130), Color3.fromRGB(150, 0, 80) },
	blue = { Color3.fromRGB(60, 200, 255), Color3.fromRGB(0, 125, 255), Color3.fromRGB(0, 70, 170) },
	purple = { Color3.fromRGB(190, 110, 255), Color3.fromRGB(135, 35, 240), Color3.fromRGB(80, 10, 150) },
	teal = { Color3.fromRGB(40, 240, 220), Color3.fromRGB(0, 170, 170), Color3.fromRGB(0, 100, 110) },
	grey = { Color3.fromRGB(160, 166, 180), Color3.fromRGB(110, 116, 132), Color3.fromRGB(70, 74, 88) },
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

function Studs.round(object: Instance, radius: number)
	make("UICorner", { CornerRadius = UDim.new(0, radius) }, object)
end

function Studs.outline(object: Instance, thickness: number, color: Color3?): UIStroke
	return make("UIStroke", {
		Thickness = thickness, Color = color or Studs.INK, ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		LineJoinMode = Enum.LineJoinMode.Round,
	}, object)
end

function Studs.gradient(object: Instance, top: Color3, bottom: Color3, rotation: number?): UIGradient
	return make("UIGradient", { Rotation = rotation or 90, Color = ColorSequence.new(top, bottom) }, object)
end

function Studs.studs(parent: GuiObject, transparency: number?, radius: number?): ImageLabel
	local image = make("ImageLabel", {
		Name = "Studs", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Image = Studs.STUD,
		ScaleType = Enum.ScaleType.Tile, TileSize = UDim2.fromOffset(48, 48), ImageTransparency = transparency or 0.65,
		ZIndex = parent.ZIndex,
	}, parent)
	Studs.round(image, radius or 10)
	return image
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
	make("UIStroke", {
		Thickness = if label.TextSize >= 26 then 3.5 else 2.5, Color = Studs.INK,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual, LineJoinMode = Enum.LineJoinMode.Bevel,
	}, label)
	return label
end

-- a dark HUD plate; returns (body, root). Position/size the root, put content in the body.
function Studs.panel(parent: Instance, props: { [string]: any }): (Frame, Frame)
	local root = make("Frame", { BackgroundTransparency = 1 }, nil)
	for key, value in props do
		root[key] = value
	end
	local back = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1) }, root)
	Studs.round(back, 14)
	Studs.outline(back, 4)
	Studs.gradient(back, Color3.fromRGB(52, 56, 76), Color3.fromRGB(28, 30, 42))
	Studs.studs(back, 0.9, 14)
	local body = make("Frame", {
		Size = UDim2.new(1, -20, 1, -12), Position = UDim2.fromOffset(10, 6), BackgroundTransparency = 1,
	}, root)
	root.Parent = parent
	return body, root
end

export type ButtonProps = {
	text: string, color: string?, size: UDim2, position: UDim2?, anchorPoint: Vector2?, layoutOrder: number?,
	textSize: number?, onClick: (() -> ())?,
}

-- returns (face, root, textLabel)
function Studs.button(parent: Instance, props: ButtonProps): (TextButton, Frame, TextLabel)
	local colors = Studs.Buttons[props.color or "green"]
	local root = make("Frame", {
		BackgroundTransparency = 1, Size = props.size,
		Position = props.position or UDim2.new(), AnchorPoint = props.anchorPoint or Vector2.zero,
		LayoutOrder = props.layoutOrder or 0,
	}, parent)
	local scale = make("UIScale", {}, root)
	local lip = make("Frame", { Name = "Lip", Size = UDim2.fromScale(1, 1), BackgroundColor3 = colors[3] }, root)
	Studs.round(lip, 10)
	Studs.outline(lip, 3.5)
	local face = make("TextButton", {
		Name = "Face", Size = UDim2.new(1, 0, 1, -5), BackgroundColor3 = Color3.new(1, 1, 1), Text = "", AutoButtonColor = false,
	}, root)
	Studs.round(face, 10)
	Studs.outline(face, 3)
	Studs.gradient(face, colors[1], colors[2])
	Studs.studs(face, 0.7)
	local text = Studs.label(face, props.text, { TextSize = props.textSize or 20, ZIndex = 2 })
	local function tween(object: Instance, goal: { [string]: any })
		TweenService:Create(object, TweenInfo.new(0.08), goal):Play()
	end
	face.MouseEnter:Connect(function()
		tween(scale, { Scale = 1.05 })
	end)
	face.MouseLeave:Connect(function()
		tween(scale, { Scale = 1 })
		tween(face, { Position = UDim2.new() })
	end)
	face.MouseButton1Down:Connect(function()
		tween(face, { Position = UDim2.fromOffset(0, 4) })
	end)
	face.MouseButton1Up:Connect(function()
		tween(face, { Position = UDim2.new() })
	end)
	if props.onClick then
		face.Activated:Connect(props.onClick)
	end
	return face, root, text
end

function Studs.recolor(face: TextButton, color: string)
	local colors = Studs.Buttons[color]
	local gradient = face:FindFirstChildOfClass("UIGradient") :: UIGradient
	gradient.Color = ColorSequence.new(colors[1], colors[2])
	local lip = (face.Parent :: Instance):FindFirstChild("Lip") :: Frame
	lip.BackgroundColor3 = colors[3]
end

return Studs

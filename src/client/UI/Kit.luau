--[[
The UI kit: dark camera-glass panels, thin bright edges, soft gradients and
rounded tactile buttons. Code only; the one image is the light rays.
]]
local TweenService = game:GetService("TweenService")

local Kit = {}

Kit.RAYS = "rbxassetid://101267161684975"
Kit.INK = Color3.fromRGB(8, 9, 14)
Kit.Edge = Color3.fromRGB(150, 170, 205)
Kit.Gold = Color3.fromRGB(255, 214, 90)
Kit.Green = Color3.fromRGB(120, 255, 60)
Kit.Dim = Color3.fromRGB(214, 222, 236)
Kit.Dark = Color3.fromRGB(16, 18, 26)

-- top, bottom, lip
local function tone(r: number, g: number, b: number): { Color3 }
	local base = Color3.fromRGB(r, g, b)
	return { base:Lerp(Color3.new(1, 1, 1), 0.16), base:Lerp(Color3.new(), 0.22), base:Lerp(Color3.new(), 0.6) }
end
Kit.Buttons = {
	navy = tone(48, 54, 76), gold = tone(230, 170, 30), orange = tone(235, 115, 35), green = tone(35, 180, 100),
	red = tone(225, 50, 75), pink = tone(215, 55, 140), blue = tone(40, 130, 235), purple = tone(130, 80, 225),
	teal = tone(20, 165, 170), grey = tone(105, 112, 132),
}

local function make(className: string, props: { [string]: any }, parent: Instance?): any
	local object = Instance.new(className)
	for key, value in props do
		(object :: any)[key] = value
	end
	object.Parent = parent
	return object
end
Kit.make = make

function Kit.round(object: Instance, radius: number)
	make("UICorner", { CornerRadius = UDim.new(0, radius) }, object)
end

function Kit.outline(object: Instance, thickness: number, color: Color3?): UIStroke
	return make("UIStroke", {
		Thickness = thickness, Color = color or Kit.INK, ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		LineJoinMode = Enum.LineJoinMode.Round,
	}, object)
end

function Kit.gradient(object: Instance, top: Color3, bottom: Color3, rotation: number?): UIGradient
	return make("UIGradient", { Rotation = rotation or 90, Color = ColorSequence.new(top, bottom) }, object)
end

-- a soft diagonal sheen, like light on glass
function Kit.sheen(parent: GuiObject, radius: number?): Frame
	local sheen = make("Frame", {
		Name = "Sheen", BackgroundColor3 = Color3.new(1, 1, 1), Size = UDim2.fromScale(1, 1), ZIndex = parent.ZIndex,
	}, parent)
	Kit.round(sheen, radius or 10)
	make("UIGradient", {
		Rotation = 65,
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.82), NumberSequenceKeypoint.new(0.45, 0.93),
			NumberSequenceKeypoint.new(0.46, 1), NumberSequenceKeypoint.new(1, 1),
		}),
	}, sheen)
	return sheen
end

function Kit.label(parent: Instance, text: string, props: { [string]: any }?): TextLabel
	local label = make("TextLabel", {
		BackgroundTransparency = 1,
		Size = UDim2.fromScale(1, 1),
		Font = Enum.Font.GothamBold,
		Text = text,
		TextColor3 = Color3.new(1, 1, 1),
		TextSize = 18,
		TextWrapped = true,
	}, parent)
	for key, value in props or {} do
		(label :: any)[key] = value
	end
	make("UIStroke", {
		Thickness = if label.TextSize >= 26 then 1.6 else 1, Color = Kit.INK, Transparency = 0.35,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual, LineJoinMode = Enum.LineJoinMode.Bevel,
	}, label)
	return label
end

-- a dark HUD plate; returns (body, root). Position/size the root, put content in the body.
function Kit.panel(parent: Instance, props: { [string]: any }): (Frame, Frame)
	local root = make("Frame", { BackgroundTransparency = 1 }, nil)
	for key, value in props do
		root[key] = value
	end
	local back = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1) }, root)
	back.BackgroundTransparency = 0.18
	Kit.round(back, 16)
	Kit.outline(back, 1.5, Kit.Edge).Transparency = 0.55
	Kit.gradient(back, Color3.fromRGB(38, 44, 64), Color3.fromRGB(12, 14, 22))
	Kit.sheen(back, 16)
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
function Kit.button(parent: Instance, props: ButtonProps): (TextButton, Frame, TextLabel)
	local colors = Kit.Buttons[props.color or "green"]
	local root = make("Frame", {
		BackgroundTransparency = 1, Size = props.size,
		Position = props.position or UDim2.new(), AnchorPoint = props.anchorPoint or Vector2.zero,
		LayoutOrder = props.layoutOrder or 0,
	}, parent)
	local scale = make("UIScale", {}, root)
	local lip = make("Frame", { Name = "Lip", Size = UDim2.fromScale(1, 1), BackgroundColor3 = colors[3] }, root)
	Kit.round(lip, 10)
	Kit.outline(lip, 1.5)
	local face = make("TextButton", {
		Name = "Face", Size = UDim2.new(1, 0, 1, -3), BackgroundColor3 = Color3.new(1, 1, 1), Text = "", AutoButtonColor = false,
	}, root)
	Kit.round(face, 10)
	Kit.outline(face, 1.5, colors[1]:Lerp(Color3.new(1, 1, 1), 0.3))
	Kit.gradient(face, colors[1], colors[2])
	local text = Kit.label(face, props.text, { TextSize = props.textSize or 20, ZIndex = 2 })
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

function Kit.recolor(face: TextButton, color: string)
	local colors = Kit.Buttons[color]
	local gradient = face:FindFirstChildOfClass("UIGradient") :: UIGradient
	gradient.Color = ColorSequence.new(colors[1], colors[2])
	local lip = (face.Parent :: Instance):FindFirstChild("Lip") :: Frame
	lip.BackgroundColor3 = colors[3]
end

return Kit

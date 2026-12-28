--[[
The UI kit: the bright simulator look. White sheets and buttons, thick black outlines,
white text with a black edge and saturated colours. Images come from Assets.UiIcons
when the art has delivered them; emoji stand in until then.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Kit = {}

Kit.RAYS = "rbxassetid://101267161684975"
Kit.INK = Color3.fromRGB(14, 12, 20)
Kit.Edge = Color3.fromRGB(14, 12, 20)
Kit.Gold = Color3.fromRGB(255, 214, 40)
Kit.Green = Color3.fromRGB(110, 245, 40)
Kit.Dim = Color3.fromRGB(240, 242, 250)
Kit.Dark = Color3.fromRGB(70, 60, 110)
Kit.Magenta = Color3.fromRGB(240, 45, 160)

-- top, bottom, lip
local function tone(r: number, g: number, b: number): { Color3 }
	local base = Color3.fromRGB(r, g, b)
	return { base:Lerp(Color3.new(1, 1, 1), 0.12), base:Lerp(Color3.new(), 0.1), base:Lerp(Color3.new(), 0.45) }
end
Kit.Buttons = {
	navy = tone(88, 96, 150), gold = tone(255, 195, 20), orange = tone(255, 130, 30), green = tone(70, 215, 45),
	red = tone(240, 40, 60), pink = tone(245, 50, 160), blue = tone(30, 150, 255), purple = tone(150, 70, 240),
	teal = tone(0, 200, 205), grey = tone(150, 155, 172),
	white = { Color3.new(1, 1, 1), Color3.fromRGB(234, 236, 244), Color3.fromRGB(170, 174, 190) },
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
		Thickness = if label.TextSize >= 26 then 3 elseif label.TextSize >= 17 then 2.2 else 1.6, Color = Kit.INK,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual, LineJoinMode = Enum.LineJoinMode.Bevel,
	}, label)
	return label
end

local icons: any
local function iconId(key: string): any
	if icons == nil then
		local assets = ReplicatedStorage:FindFirstChild("Assets")
		local module = assets and assets:FindFirstChild("UiIcons")
		icons = false
		if module then
			local ok, result = pcall(require, module)
			icons = if ok then result else false
		end
	end
	local id = icons and icons[key]
	if type(id) == "number" then
		return if id > 0 then "rbxassetid://" .. id else nil
	end
	return if type(id) == "string" and id ~= "" then id else nil
end

-- the art's picture for `key`, or the emoji until it exists
function Kit.icon(parent: Instance, key: string, emoji: string, props: { [string]: any }?): GuiObject
	local image = iconId(key)
	local object = if image
		then make("ImageLabel", { BackgroundTransparency = 1, Image = image, ScaleType = Enum.ScaleType.Fit }, parent)
		else make("TextLabel", { BackgroundTransparency = 1, Text = emoji, TextScaled = true }, parent)
	for name, value in props or {} do
		(object :: any)[name] = value
	end
	return object
end

-- a white sheet with a thick outline; the art's stud pattern shows faintly if it exists
function Kit.sheet(parent: Instance, radius: number)
	local image = iconId("Studs")
	if image then
		local studs = make("ImageLabel", {
			Name = "Studs", BackgroundTransparency = 1, Image = image, Size = UDim2.fromScale(1, 1), ImageTransparency = 0.85,
			ScaleType = Enum.ScaleType.Tile, TileSize = UDim2.fromOffset(48, 48), ZIndex = 0,
		}, parent)
		Kit.round(studs, radius)
	end
end

-- a white HUD plate; returns (body, root). Position/size the root, put content in the body.
function Kit.panel(parent: Instance, props: { [string]: any }): (Frame, Frame)
	local root = make("Frame", { BackgroundTransparency = 1 }, nil)
	for key, value in props do
		root[key] = value
	end
	local back = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1) }, root)
	Kit.round(back, 14)
	Kit.outline(back, 3)
	Kit.gradient(back, Color3.new(1, 1, 1), Color3.fromRGB(226, 228, 240))
	Kit.sheet(back, 14)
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
	Kit.outline(lip, 3)
	local face = make("TextButton", {
		Name = "Face", Size = UDim2.new(1, 0, 1, -3), BackgroundColor3 = Color3.new(1, 1, 1), Text = "", AutoButtonColor = false,
	}, root)
	Kit.round(face, 10)
	Kit.outline(face, 2.5)
	Kit.gradient(face, colors[1], colors[2])
	local text = Kit.label(face, props.text, { TextSize = props.textSize or 20, ZIndex = 2 })
	local function tween(object: Instance, goal: { [string]: any })
		TweenService:Create(object, TweenInfo.new(0.08), goal):Play()
	end
	face.MouseEnter:Connect(function()
		tween(scale, { Scale = 1.07 })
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

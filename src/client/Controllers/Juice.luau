--[[
The feedback that makes pressing things feel good: numbers that pop and fly, coin
showers, flashes, confetti and the egg that shakes before it bursts.
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Kit = require(script.Parent.Parent.UI.Kit)
local sound = require(script.Parent.Sound)

local Juice = {}
local make = Kit.make
local random = Random.new()

local layer: ScreenGui

local function gui(): ScreenGui
	if not layer then
		layer = make("ScreenGui", { Name = "CaughtJuice", ResetOnSpawn = false, DisplayOrder = 30, IgnoreGuiInset = true }, Players.LocalPlayer:WaitForChild("PlayerGui"))
	end
	return layer
end

local function tween(object: Instance, seconds: number, goal: { [string]: any }, style: Enum.EasingStyle?, direction: Enum.EasingDirection?): Tween
	local t = TweenService:Create(object, TweenInfo.new(seconds, style or Enum.EasingStyle.Quad, direction or Enum.EasingDirection.Out), goal)
	t:Play()
	return t
end

-- a quick swell, for a number that just changed
function Juice.pop(object: GuiObject, size: number?)
	local scale = object:FindFirstChild("Pop") :: UIScale?
	if not scale then
		scale = make("UIScale", { Name = "Pop" }, object) :: UIScale
	end
	(scale :: UIScale).Scale = size or 1.3
	tween(scale :: UIScale, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
end

-- icons that burst out of the middle and fly to `target` (a point in screen pixels)
function Juice.shower(emoji: string, target: Vector2, count: number)
	local view = workspace.CurrentCamera.ViewportSize
	for i = 1, count do
		local coin = make("TextLabel", {
			BackgroundTransparency = 1, Text = emoji, TextScaled = true, Size = UDim2.fromOffset(34, 34), AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromOffset(view.X / 2, view.Y / 2),
		}, gui())
		tween(coin, 0.25, { Position = UDim2.fromOffset(view.X / 2 + random:NextNumber(-190, 190), view.Y / 2 + random:NextNumber(-150, 110)), Rotation = random:NextNumber(-180, 180) })
		task.delay(0.27 + i * 0.03, function()
			local fly = tween(coin, 0.45, { Position = UDim2.fromOffset(target.X, target.Y), Size = UDim2.fromOffset(20, 20) }, Enum.EasingStyle.Back, Enum.EasingDirection.In)
			fly.Completed:Wait()
			coin:Destroy()
		end)
	end
end

-- "+1,250" floating up from a corner of the screen
function Juice.float(text: string, at: Vector2, color: Color3)
	local label = Kit.label(gui(), text, {
		Size = UDim2.fromOffset(220, 34), AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(at.X + random:NextNumber(-30, 30), at.Y), TextSize = 30, TextColor3 = color,
	})
	Juice.pop(label, 1.7)
	tween(label, 0.9, { Position = label.Position + UDim2.fromOffset(0, 46), TextTransparency = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	local stroke = label:FindFirstChildOfClass("UIStroke")
	if stroke then
		tween(stroke, 0.9, { Transparency = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	end
	task.delay(0.95, label.Destroy, label)
end

function Juice.flash(color: Color3, strength: number?)
	local flash = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = color, BackgroundTransparency = 1 - (strength or 0.8), BorderSizePixel = 0, ZIndex = 20 }, gui())
	tween(flash, 0.4, { BackgroundTransparency = 1 })
	task.delay(0.45, flash.Destroy, flash)
end

function Juice.confetti(count: number)
	local view = workspace.CurrentCamera.ViewportSize
	for _ = 1, count do
		local x = random:NextNumber(0, view.X)
		local piece = make("Frame", {
			Size = UDim2.fromOffset(random:NextInteger(8, 15), random:NextInteger(12, 22)), Position = UDim2.fromOffset(x, -30),
			BackgroundColor3 = Color3.fromHSV(random:NextNumber(), 0.8, 1), BorderSizePixel = 0, Rotation = random:NextNumber(0, 360), ZIndex = 15,
		}, gui())
		local seconds = random:NextNumber(1.1, 2.2)
		tween(piece, seconds, { Position = UDim2.fromOffset(x + random:NextNumber(-120, 120), view.Y + 30), Rotation = piece.Rotation + random:NextNumber(-540, 540) }, Enum.EasingStyle.Sine, Enum.EasingDirection.In)
		task.delay(seconds, piece.Destroy, piece)
	end
end

-- turning light rays behind something worth looking at; destroy the image to stop
function Juice.rays(parent: Instance, color: Color3, size: number, position: UDim2): ImageLabel
	local image = make("ImageLabel", {
		BackgroundTransparency = 1, Image = Kit.RAYS, ImageColor3 = color, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = position, Size = UDim2.fromOffset(size, size), ZIndex = 0,
	}, parent)
	local connection: RBXScriptConnection
	connection = RunService.RenderStepped:Connect(function(delta)
		if not image.Parent then
			connection:Disconnect()
			return
		end
		image.Rotation += delta * 50
	end)
	return image
end

--[[ The egg wobbles harder and harder, then flashes. Calls `burst` when it cracks.
Yields for `seconds`. ]]
function Juice.egg(picture: (Instance) -> GuiObject, seconds: number)
	local veil = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(20, 8, 40), BackgroundTransparency = 1 }, gui())
	tween(veil, 0.2, { BackgroundTransparency = 0.4 })
	local rays = Juice.rays(veil, Color3.fromRGB(255, 230, 140), 620, UDim2.fromScale(0.5, 0.45))
	rays.ImageTransparency = 1
	tween(rays, seconds, { ImageTransparency = 0.25, Size = UDim2.fromOffset(900, 900) })
	local egg = picture(veil)
	egg.AnchorPoint = Vector2.new(0.5, 0.8)
	egg.Position = UDim2.new(0.5, 0, 0.45, 72)
	egg.Size = UDim2.fromOffset(240, 240)
	Juice.pop(egg, 0.2)
	local started = os.clock()
	local beat = 0
	while os.clock() - started < seconds do
		local share = (os.clock() - started) / seconds
		egg.Rotation = math.sin(os.clock() * (14 + share * 34)) * (6 + share * share * 28)
		if os.clock() - beat > 0.42 - share * 0.3 then
			beat = os.clock()
			sound("EggShake")
			Juice.pop(egg, 1.06 + share * 0.2)
		end
		RunService.RenderStepped:Wait()
	end
	veil:Destroy()
	Juice.flash(Color3.new(1, 1, 1), 0.95)
	sound("EggCrack")
end

return Juice

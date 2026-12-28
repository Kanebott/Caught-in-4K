--[[
The city map. Big moments show as stars with their countdown (or LIVE), next to
a list with a "Show me" button that points the guide beam there. The same list
feeds the banner under the counters.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Layout = require(ReplicatedStorage.Shared.Config.World)
local Net = require(ReplicatedStorage.Shared.Net)
local Route = require(ReplicatedStorage.Shared.Route)
local Vfx = require(script.Parent.Vfx)
local Kit = require(script.Parent.Parent.UI.Kit)
local Window = require(script.Parent.Parent.UI.Window)
local State = require(script.Parent.State)
local Hud = require(script.Parent.Hud)
local sound = require(script.Parent.Sound)

local Map = {}
Map.onOpen = nil :: (() -> ())?
Map.refresh = nil :: (() -> ())?

local player = Players.LocalPlayer
local make = Kit.make

-- pictures the art drew from above, once Kane has uploaded them (assets/MapArt.luau)
local art: any = nil
do
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local module = assets and assets:FindFirstChild("MapArt")
	if module and module:IsA("ModuleScript") then
		art = require(module)
	end
end

-- the world rectangle the map shows
local bounds = (art and art.World) or (Layout.info and Layout.info.Bounds)
local MIN_X, MAX_X, MIN_Z, MAX_Z = -1050, 1050, -900, 1200
if bounds then
	MIN_X, MAX_X, MIN_Z, MAX_Z = bounds.x0, bounds.x1, bounds.z0, bounds.z1
end
local SPAN_X, SPAN_Z = MAX_X - MIN_X, MAX_Z - MIN_Z
local roads = Layout.info and Layout.info.Roads

-- moments the radar scanner heard about before the rest of the server
local early: { [string]: { origin: CFrame, startsAt: number } } = {}

export type Occasion = { momentId: string, origin: CFrame, live: boolean, seconds: number, distance: number }

local function rootPosition(): Vector3?
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	return root and root.Position
end

local function flat(a: Vector3, b: Vector3): number
	return math.floor(Vector3.new(a.X - b.X, 0, a.Z - b.Z).Magnitude)
end

-- announced and running big moments, soonest first
function Map.occasions(): { Occasion }
	local found = {}
	local now = workspace:GetServerTimeNow()
	local here = rootPosition()
	local upcoming = ReplicatedStorage:FindFirstChild("UpcomingMoments")
	for id, heard in early do
		if heard.startsAt <= now or (upcoming and upcoming:FindFirstChild(id)) then
			early[id] = nil
		else
			table.insert(found, {
				momentId = id, origin = heard.origin, live = false, seconds = math.ceil(heard.startsAt - now),
				distance = if here then flat(here, heard.origin.Position) else 0,
			})
		end
	end
	for _, node in upcoming and upcoming:GetChildren() or {} do
		local origin = node:GetAttribute("Origin")
		if Moments[node.Name] and origin then
			table.insert(found, {
				momentId = node.Name, origin = origin, live = false,
				seconds = math.max(math.ceil((node:GetAttribute("StartsAt") or now) - now), 0),
				distance = if here then flat(here, origin.Position) else 0,
			})
		end
	end
	local active = ReplicatedStorage:FindFirstChild("ActiveMoments")
	for _, node in active and active:GetChildren() or {} do
		local moment = Moments[node:GetAttribute("MomentId")]
		if moment and moment.wild then
			local origin = node:GetAttribute("Origin")
			table.insert(found, {
				momentId = node:GetAttribute("MomentId"), origin = origin, live = true,
				seconds = math.max(math.ceil(node:GetAttribute("Start") + moment.duration - now), 0),
				distance = if here then flat(here, origin.Position) else 0,
			})
		end
	end
	table.sort(found, function(a, b)
		if a.live ~= b.live then
			return a.live
		end
		return a.seconds < b.seconds
	end)
	return found
end

local function clock(seconds: number): string
	return string.format("%d:%02d", math.floor(seconds / 60), seconds % 60)
end

local function toMap(position: Vector3): UDim2
	return UDim2.fromScale(math.clamp((position.X - MIN_X) / SPAN_X, 0, 1), math.clamp((position.Z - MIN_Z) / SPAN_Z, 0, 1))
end

local function pin(canvas: Instance, position: Vector3, icon: string, size: number): TextLabel
	return make("TextLabel", {
		BackgroundTransparency = 1, Text = icon, TextScaled = true, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = toMap(position), Size = UDim2.fromOffset(size, size), ZIndex = 4,
	}, canvas)
end

local function guide(occasion: Occasion)
	sound("Click")
	State.target = occasion.origin.Position
	Window.close()
	Hud.toast("Follow the beam to " .. Moments[occasion.momentId].title .. "!")
end

local connection: RBXScriptConnection?

-- fixed places worth a pin: the newsroom, mechanic, your house, free Wi-Fi and your properties
function Map.places(): { { at: Vector3, icon: string, near: boolean? } }
	local found = {}
	for attribute, icon in { Newsroom = "📰", Mechanic = "🔧", HomeAt = "🏠" } do
		local at = if attribute == "HomeAt" then player:GetAttribute(attribute) else ReplicatedStorage:GetAttribute(attribute)
		if at then
			table.insert(found, { at = at, icon = icon })
		end
	end
	local wifi = ReplicatedStorage:FindFirstChild("WifiSpots")
	for _, spot in wifi and wifi:GetChildren() or {} do
		table.insert(found, { at = (spot :: Vector3Value).Value, icon = "📶", near = true })
	end
	local spots = ReplicatedStorage:FindFirstChild("PropertySpots")
	for _, spot in spots and spots:GetChildren() or {} do
		if player:GetAttribute("Owns_" .. spot.Name) then
			table.insert(found, { at = (spot :: Vector3Value).Value, icon = "🔑" })
		end
	end
	return found
end

-- a straight piece of road or route on the map
local function segment(canvas: Instance, a: Vector3, b: Vector3, thickness: number, colour: Color3, z: number): Frame
	local from, to = toMap(a), toMap(b)
	local dx, dz = to.X.Scale - from.X.Scale, to.Y.Scale - from.Y.Scale
	return make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5), BorderSizePixel = 0, BackgroundColor3 = colour, ZIndex = z,
		Position = UDim2.fromScale(from.X.Scale + dx / 2, from.Y.Scale + dz / 2),
		Size = UDim2.new(math.sqrt(dx * dx + dz * dz), thickness, 0, thickness),
		Rotation = math.deg(math.atan2(dz, dx)),
	}, canvas)
end

local function node(entry: any): Vector3
	return Vector3.new(entry[1] or entry.x, 0, entry[2] or entry.z)
end

-- with a picture underneath, districts are just their names; without one they are drawn
local function districts(layer: Instance, drawn: boolean)
	local leaderstats = player:FindFirstChild("leaderstats") :: any
	for name, district in Layout.Districts do
		local colour = Color3.fromRGB(district.color[1], district.color[2], district.color[3])
		local rect = make("Frame", {
			Position = toMap(Vector3.new(district.x - district.w / 2, 0, district.z - district.d / 2)),
			Size = UDim2.fromScale(district.w / SPAN_X, district.d / SPAN_Z), BackgroundColor3 = colour,
			BackgroundTransparency = if drawn then 0.15 else 1, ZIndex = 2, BorderSizePixel = 0,
		}, layer)
		if drawn then
			Kit.round(rect, 6)
		end
		local rebirths = game:GetService("Players").LocalPlayer:GetAttribute("Rebirths") or 0
		local locked = district.followers > (leaderstats and leaderstats.Clout.Value or 0)
			and not (district.rebirths and rebirths >= district.rebirths)
		local title = string.gsub(name, "(%l)(%u)", "%1 %2")
		Kit.label(rect, if locked then `🔒 {title}\n{district.followers}` else title, { TextSize = 13, ZIndex = 5 })
	end
end

local raster: any -- the server's painted picture, asked for once
local rasterImage: any
local rasterAsked = false

local function picture(layer: Instance, z: number): ImageLabel
	return make("ImageLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = z }, layer)
end

-- the best background there is; returns false if it has to be drawn from districts and roads
local function background(layer: Instance): boolean
	local tiles = art and art.Tiles
	if tiles and tiles[1] and tiles[1] ~= 0 then
		for i, id in tiles do -- north-west, north-east, south-west, south-east
			local tile = picture(layer, 1)
			tile.Size = UDim2.fromScale(0.5, 0.5)
			tile.Position = UDim2.fromScale((i - 1) % 2 * 0.5, math.floor((i - 1) / 2) * 0.5)
			tile.Image = "rbxassetid://" .. id
		end
		return true
	end
	if rasterImage then
		local label = picture(layer, 1);
		(label :: any).ImageContent = (Content :: any).fromObject(rasterImage)
		return true
	end
	return false
end

local function askForRaster()
	if rasterAsked or (art and art.Tiles and art.Tiles[1] ~= 0) then
		return
	end
	rasterAsked = true
	task.spawn(function()
		raster = Net.get("MapImage"):InvokeServer()
		if not raster then
			return
		end
		-- not every client may make images; the drawn map stays then
		local pixels = buffer.create(raster.w * raster.h * 4)
		local at = 0
		for i = 0, buffer.len(raster.runs) - 5, 5 do
			local r, g, b = buffer.readu8(raster.runs, i + 2), buffer.readu8(raster.runs, i + 3), buffer.readu8(raster.runs, i + 4)
			for _ = 1, buffer.readu16(raster.runs, i) do
				buffer.writeu8(pixels, at, r)
				buffer.writeu8(pixels, at + 1, g)
				buffer.writeu8(pixels, at + 2, b)
				buffer.writeu8(pixels, at + 3, 255)
				at += 4
			end
		end
		local ok, image = pcall(function()
			local AssetService = game:GetService("AssetService") :: any
			local editable = AssetService:CreateEditableImage({ Size = Vector2.new(raster.w, raster.h) })
			editable:WritePixelsBuffer(Vector2.zero, Vector2.new(raster.w, raster.h), pixels)
			return editable
		end)
		if ok and image then
			rasterImage = image
			MIN_X, MAX_X, MIN_Z, MAX_Z = raster.x0, raster.x1, raster.z0, raster.z1
			SPAN_X, SPAN_Z = MAX_X - MIN_X, MAX_Z - MIN_Z
			if Map.refresh then
				Map.refresh()
			end
		end
	end)
end

-- a moment's picture card from the art's sheets, or a large symbol
local function thumbnail(parent: Instance, momentId: string, live: boolean)
	local cell = art and art.Cards and art.Cards[momentId]
	local box = make("Frame", { Size = UDim2.fromOffset(66, 66), Position = UDim2.fromOffset(6, 6), BackgroundColor3 = Kit.Dark }, parent)
	Kit.round(box, 10)
	if cell and cell.sheet ~= 0 then
		local image = make("ImageLabel", {
			Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = "rbxassetid://" .. cell.sheet,
			ImageRectOffset = Vector2.new(cell.x, cell.y), ImageRectSize = Vector2.new(cell.w, cell.h),
		}, box)
		Kit.round(image, 10)
	else
		Kit.label(box, if live then "🔴" else "🎬", { TextSize = 34 })
	end
end

local ZOOM_MIN, ZOOM_MAX = 1, 8
local zoom, centre = 2.4, nil :: Vector2? -- centre is in map scale, 0..1
local gestures: { RBXScriptConnection } = {}

-- the zoomable, draggable window onto the map; returns (viewport, layer)
local function viewport(body: Instance): (TextButton, Frame)
	local view = make("TextButton", {
		Size = UDim2.fromOffset(412, 356), Position = UDim2.fromOffset(2, 1), BackgroundColor3 = Color3.fromRGB(22, 52, 60),
		ClipsDescendants = true, Text = "", AutoButtonColor = false,
	}, body)
	Kit.round(view, 10)
	Kit.outline(view, 2, Kit.Edge)
	local layer = make("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.zero }, view)

	local function place()
		-- at zoom 1 the whole world fits the window
		local fit = math.min(412 / SPAN_X, 356 / SPAN_Z)
		local width, height = SPAN_X * fit * zoom, SPAN_Z * fit * zoom
		local at = centre :: Vector2
		local halfX, halfY = math.min(206 / width, 0.5), math.min(178 / height, 0.5)
		at = Vector2.new(math.clamp(at.X, halfX, 1 - halfX), math.clamp(at.Y, halfY, 1 - halfY))
		centre = at
		layer.Size = UDim2.fromOffset(width, height)
		layer.Position = UDim2.fromOffset(206 - at.X * width, 178 - at.Y * height)
	end
	local here = rootPosition()
	if not centre then
		local start = here and toMap(here)
		centre = if start then Vector2.new(start.X.Scale, start.Y.Scale) else Vector2.new(0.5, 0.5)
	end
	place()

	local function scaleBy(factor: number)
		zoom = math.clamp(zoom * factor, ZOOM_MIN, ZOOM_MAX)
		place()
	end
	-- press, drag to pan; a press that does not move sets a waypoint
	local from: Vector2?, last: Vector2?, dragged = nil, nil, false
	view.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			from = Vector2.new(input.Position.X, input.Position.Y)
			last, dragged = from, false
		end
	end)
	table.insert(gestures, UserInputService.InputChanged:Connect(function(input)
		if not view.Parent or not Window.isOpen() then
			return
		end
		local position = Vector2.new(input.Position.X, input.Position.Y)
		if input.UserInputType == Enum.UserInputType.MouseWheel then
			local inside = position - view.AbsolutePosition
			if inside.X >= 0 and inside.Y >= 0 and inside.X <= view.AbsoluteSize.X and inside.Y <= view.AbsoluteSize.Y then
				scaleBy(if input.Position.Z > 0 then 1.25 else 0.8)
			end
		elseif from and last and (input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch) then
			dragged = dragged or (position - from).Magnitude > 8
			if dragged then
				local delta = (position - last) * (412 / view.AbsoluteSize.X)
				centre = (centre :: Vector2) - Vector2.new(delta.X / layer.Size.X.Offset, delta.Y / layer.Size.Y.Offset)
				place()
			end
			last = position
		end
	end))
	table.insert(gestures, UserInputService.InputEnded:Connect(function(input)
		if input.UserInputType ~= Enum.UserInputType.MouseButton1 and input.UserInputType ~= Enum.UserInputType.Touch then
			return
		end
		if from and not dragged and view.Parent then
			local x = (input.Position.X - layer.AbsolutePosition.X) / layer.AbsoluteSize.X
			local z = (input.Position.Y - layer.AbsolutePosition.Y) / layer.AbsoluteSize.Y
			if x >= 0 and x <= 1 and z >= 0 and z <= 1 then
				State.target = Vector3.new(MIN_X + x * SPAN_X, 0, MIN_Z + z * SPAN_Z)
				sound("Click")
				Hud.toast("Waypoint set. Follow the beam.")
			end
		end
		from = nil
	end))
	local pinched = 1
	table.insert(gestures, UserInputService.TouchPinch:Connect(function(_, scale, _, state)
		if state == Enum.UserInputState.Begin then
			pinched = 1
		end
		if view.Parent then
			from = nil
			scaleBy(scale / pinched)
			pinched = scale
		end
	end))

	for i, button in {
		{ "+", function() scaleBy(1.5) end },
		{ "−", function() scaleBy(1 / 1.5) end },
		{ "◎", function()
			local at = rootPosition()
			if at then
				local spot = toMap(at)
				centre = Vector2.new(spot.X.Scale, spot.Y.Scale)
				place()
			end
		end },
	} :: { any } do
		local _, root = Kit.button(view, {
			text = button[1], color = "navy", textSize = 22, size = UDim2.fromOffset(38, 36),
			position = UDim2.new(1, -44, 0, 8 + (i - 1) * 42), onClick = button[2],
		})
		root.ZIndex = 10
	end
	return view, layer
end

local mapView: TextButton?

-- `stations` turns the map into the subway picker
function Map.open(stations: { any }?)
	if Map.onOpen then
		Map.onOpen()
	end
	Window.open(if stations then "Subway" else "City Map", if stations then "🚇" else "🗺️", "purple")
	local body = Window.clear()

	for _, gesture in gestures do
		gesture:Disconnect()
	end
	table.clear(gestures)
	askForRaster()
	Map.refresh = function()
		if Window.isOpen() and mapView and mapView.Parent then
			Map.open(stations)
		end
	end
	local view, canvas = viewport(body)
	mapView = view
	local drawn = not background(canvas)
	districts(canvas, drawn)
	if drawn then
		-- the sea south of the harbour, then the streets with their centre lines
		make("Frame", {
			Position = toMap(Vector3.new(MIN_X, 0, 1010)), Size = UDim2.fromScale(1, 1), BorderSizePixel = 0,
			BackgroundColor3 = Color3.fromRGB(46, 120, 170), ZIndex = 1,
		}, canvas)
		for _, link in roads and roads.links or {} do
			local a, b = node(roads.nodes[link[1]]), node(roads.nodes[link[2]])
			segment(canvas, a, b, 7, Color3.fromRGB(70, 74, 88), 3)
			segment(canvas, a, b, 1, Color3.fromRGB(250, 215, 90), 4)
		end
	end
	for _, spot in Map.places() do
		pin(canvas, spot.at, spot.icon, 22).ZIndex = 6
	end
	if stations then
		local list = make("ScrollingFrame", {
			Position = UDim2.fromOffset(422, 0), Size = UDim2.new(1, -422, 1, 0), BackgroundTransparency = 1, BorderSizePixel = 0,
			ScrollBarThickness = 6, CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y,
		}, body)
		make("UIListLayout", { Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, list)
		make("UIPadding", { PaddingTop = UDim.new(0, 4), PaddingLeft = UDim.new(0, 4), PaddingRight = UDim.new(0, 10) }, list)
		for order, station in stations do
			local function ride()
				if not station.here and not station.locked then
					sound("Whoosh")
					Net.get("Action"):FireServer("ride", station.id)
					Window.close()
				end
			end
			local text = if station.here then "📍 " .. station.title
				elseif station.locked then `🔒 {station.title} ({station.followers})`
				else "🚇 " .. station.title
			Kit.button(list, {
				text = text, color = if station.here then "gold" elseif station.locked then "grey" else "blue", textSize = 18,
				size = UDim2.new(1, 0, 0, 48), layoutOrder = order, onClick = ride,
			})
			local dot = make("TextButton", {
				Text = "🚇", TextScaled = true, BackgroundColor3 = Color3.new(1, 1, 1), AnchorPoint = Vector2.new(0.5, 0.5),
				Position = toMap(station.at), Size = UDim2.fromOffset(28, 28), ZIndex = 8,
			}, canvas)
			Kit.round(dot, 14)
			Kit.outline(dot, 3)
			dot.Activated:Connect(ride)
		end
		return
	end
	local routeLines: { Frame } = {}
	local routeAt = 0

	local listFrame = make("ScrollingFrame", {
		Position = UDim2.fromOffset(422, 0), Size = UDim2.new(1, -422, 1, 0), BackgroundTransparency = 1, BorderSizePixel = 0,
		ScrollBarThickness = 6, CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y,
	}, body)
	make("UIListLayout", { Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder }, listFrame)
	make("UIPadding", { PaddingTop = UDim.new(0, 4), PaddingLeft = UDim.new(0, 4), PaddingRight = UDim.new(0, 10) }, listFrame)

	local cards: { [string]: any } = {}
	local empty = Kit.label(listFrame, "No big moment right now.\nThe next one is announced soon!", {
		Size = UDim2.new(1, 0, 0, 80), TextSize = 18,
	})
	local me = pin(canvas, Vector3.zero, "🔺", 20)
	local others: { [Player]: Frame } = {}
	local signature = ""

	local function rebuild(occasions: { Occasion })
		for _, card in cards do
			card.frame:Destroy()
			card.pin:Destroy()
		end
		table.clear(cards)
		for order, occasion in occasions do
			local moment = Moments[occasion.momentId]
			local colors = Kit.Buttons[if occasion.live then "red" elseif moment.rarity == "Legendary" then "gold" else "blue"]
			local frame = make("Frame", { Size = UDim2.new(1, 0, 0, 120), LayoutOrder = order, BackgroundColor3 = Color3.new(1, 1, 1) }, listFrame)
			Kit.round(frame, 12)
			Kit.outline(frame, 3.5)
			Kit.gradient(frame, colors[1], colors[2])
			thumbnail(frame, occasion.momentId, occasion.live)
			Kit.label(frame, moment.title, { Size = UDim2.new(1, -80, 0, 36), Position = UDim2.fromOffset(76, 4), TextSize = 14 })
			local info = Kit.label(frame, "", { Size = UDim2.new(1, -80, 0, 34), Position = UDim2.fromOffset(76, 40), TextSize = 12 })
			Kit.button(frame, {
				text = "Show me", color = "green", size = UDim2.new(1, -16, 0, 40), position = UDim2.fromOffset(8, 76),
				onClick = function()
					guide(occasion)
				end,
			})
			local star = pin(canvas, occasion.origin.Position, "⭐", 34)
			local timer = Kit.label(star, "", {
				Size = UDim2.fromOffset(70, 20), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.9),
				TextSize = 15, ZIndex = 5,
			})
			cards[occasion.momentId] = { frame = frame, info = info, pin = star, timer = timer }
		end
		empty.Visible = #occasions == 0
	end
	rebuild({})

	if connection then
		connection:Disconnect()
	end
	connection = RunService.Heartbeat:Connect(function()
		if not canvas.Parent or not Window.isOpen() then
			(connection :: RBXScriptConnection):Disconnect()
			return
		end
		local occasions = Map.occasions()
		local keys = {}
		for _, occasion in occasions do
			table.insert(keys, occasion.momentId .. tostring(occasion.live))
		end
		local now = table.concat(keys)
		if now ~= signature then
			signature = now
			rebuild(occasions)
		end
		for _, occasion in occasions do
			local card = cards[occasion.momentId]
			local status = if occasion.live then "LIVE NOW" else "starts in " .. clock(occasion.seconds)
			card.info.Text = `{status}\n{occasion.distance} studs`
			card.timer.Text = if occasion.live then "LIVE" else clock(occasion.seconds)
		end
		local here = rootPosition()
		if here then
			me.Position = toMap(here)
		end
		if os.clock() - routeAt > 0.5 then
			routeAt = os.clock()
			for _, line in routeLines do
				line:Destroy()
			end
			table.clear(routeLines)
			if State.target and here then
				local last = here
				for _, point in Route.find(roads, here, State.target) do
					table.insert(routeLines, segment(canvas, last, point, 4, Color3.fromRGB(190, 110, 255), 4))
					last = point
				end
			end
		end
		for _, other in Players:GetPlayers() do
			local root = other ~= player and other.Character and other.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			local dot = others[other]
			if root then
				if not dot then
					dot = make("Frame", {
						AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(9, 9), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 4,
					}, canvas) :: Frame
					Kit.round(dot, 5)
					Kit.outline(dot, 2)
					others[other] = dot
				end
				dot.Position = toMap(root.Position)
			end
		end
	end)
end

-- the next big moment, always on screen; tap it for the map
function Map.start(open: () -> ())
	local holder = Hud.holder(UDim2.fromOffset(460, 48), UDim2.new(0.5, 0, 0, 92), Vector2.new(0.5, 0))
	local face, root, label = Kit.button(holder, {
		text = "", color = "purple", textSize = 19, size = UDim2.fromScale(1, 1), onClick = open,
	})
	root.Visible = false

	Net.get("Notice").OnClientEvent:Connect(function(kind, payload)
		if kind == "subway" then
			Map.open(payload)
		elseif kind == "rode" then
			sound("SubwayTravel")
			task.delay(0.3, function()
				local root = rootPosition()
				if root then
					Vfx("SubwayTravel", root)
				end
			end)
			Hud.toast("🚇 " .. payload)
		elseif kind == "radar" then
			early[payload.momentId] = { origin = payload.origin, startsAt = payload.startsAt }
			Hud.toast(`📡 Scanner: {Moments[payload.momentId].title} is coming. You heard it first!`, 5)
		elseif kind == "waypoint" then
			State.target = payload
			Hud.toast("Waypoint set. Follow the beam.")
		end
	end)

	-- world markers so the spot can be seen from far off, before anything starts
	local markers: { [string]: { part: BasePart, label: TextLabel } } = {}
	local elapsed = 0
	RunService.Heartbeat:Connect(function(delta)
		elapsed += delta
		if elapsed < 0.2 then
			return
		end
		elapsed = 0
		local occasions = Map.occasions()
		local first = occasions[1]
		root.Visible = first ~= nil
		if first then
			local status = if first.live then "LIVE" else clock(first.seconds)
			label.Text = `⭐ {status} · {Moments[first.momentId].title} · {first.distance} studs`
			Kit.recolor(face, if first.live then "red" else "purple")
		end
		local wanted = {}
		for _, occasion in occasions do
			if occasion.live then
				continue -- the running moment draws its own marker
			end
			wanted[occasion.momentId] = true
			local marker = markers[occasion.momentId]
			if not marker then
				-- just the floating name and countdown: no beam in the sky
				local part = make("Part", {
					Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1,
					Size = Vector3.one, CFrame = CFrame.new(occasion.origin.Position + Vector3.new(0, 18, 0)),
				}, workspace)
				local billboard = make("BillboardGui", { Size = UDim2.fromOffset(240, 60), AlwaysOnTop = true, MaxDistance = 2500 }, part)
				marker = { part = part, label = Kit.label(billboard, "", { TextSize = 20, TextColor3 = Kit.Gold }) }
				markers[occasion.momentId] = marker
			end
			marker.label.Text = `⭐ {Moments[occasion.momentId].title}\n{clock(occasion.seconds)}`
		end
		for id, marker in markers do
			if not wanted[id] then
				marker.part:Destroy()
				markers[id] = nil
			end
		end
	end)
end

return Map

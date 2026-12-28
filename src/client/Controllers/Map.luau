--[[
The city map. Big moments show as stars with their countdown (or LIVE), next to
a list with a "Show me" button that points the guide beam there. The same list
feeds the banner under the counters.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config.Game)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Layout = require(ReplicatedStorage.Shared.Config.World)
local Net = require(ReplicatedStorage.Shared.Net)
local Route = require(ReplicatedStorage.Shared.Route)
local Kit = require(script.Parent.Parent.UI.Kit)
local Window = require(script.Parent.Parent.UI.Window)
local State = require(script.Parent.State)
local Hud = require(script.Parent.Hud)
local sound = require(script.Parent.Sound)

local Map = {}
Map.onOpen = nil :: (() -> ())?

local player = Players.LocalPlayer
local make = Kit.make

-- world square the map shows: whatever holds every district
local MIN_X, MIN_Z, MAX_X, MAX_Z = math.huge, math.huge, -math.huge, -math.huge
for _, district in Layout.Districts do
	MIN_X, MAX_X = math.min(MIN_X, district.x - district.w / 2), math.max(MAX_X, district.x + district.w / 2)
	MIN_Z, MAX_Z = math.min(MIN_Z, district.z - district.d / 2), math.max(MAX_Z, district.z + district.d / 2)
end
local SPAN = math.max(MAX_X - MIN_X, MAX_Z - MIN_Z) + 100
MIN_X, MIN_Z = (MIN_X + MAX_X - SPAN) / 2, (MIN_Z + MAX_Z - SPAN) / 2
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
		if moment and Config.Occasions.Rarities[moment.rarity] then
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
	return UDim2.fromScale(math.clamp((position.X - MIN_X) / SPAN, 0, 1), math.clamp((position.Z - MIN_Z) / SPAN, 0, 1))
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

-- fixed places worth a pin: the newsroom, the mechanic, your house and your properties
function Map.places(): { { at: Vector3, icon: string } }
	local found = {}
	for attribute, icon in { Newsroom = "📰", Mechanic = "🔧", HomeDoorPosition = "🏠" } do
		local at = ReplicatedStorage:GetAttribute(attribute)
		if at then
			table.insert(found, { at = at, icon = icon })
		end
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

local function districts(canvas: Frame)
	for name, district in Layout.Districts do
		local colour = Color3.fromRGB(district.color[1], district.color[2], district.color[3])
		local rect = make("Frame", {
			Position = toMap(Vector3.new(district.x - district.w / 2, 0, district.z - district.d / 2)),
			Size = UDim2.fromScale(district.w / SPAN, district.d / SPAN), BackgroundColor3 = colour, ZIndex = 2,
		}, canvas)
		Kit.round(rect, 6)
		Kit.outline(rect, 2)
		local leaderstats = player:FindFirstChild("leaderstats") :: any
		local locked = district.followers > (leaderstats and leaderstats.Clout.Value or 0)
		local title = string.gsub(name, "(%l)(%u)", "%1 %2")
		Kit.label(rect, if locked then `🔒 {title}\n{district.followers}` else title, { TextSize = 12, ZIndex = 3 })
	end
end

function Map.open()
	if Map.onOpen then
		Map.onOpen()
	end
	Window.open("City Map", "🗺️", "purple")
	local body = Window.clear()

	local canvas = make("TextButton", {
		Size = UDim2.fromOffset(356, 356), Position = UDim2.fromOffset(2, 1), BackgroundColor3 = Color3.fromRGB(22, 52, 60),
		ClipsDescendants = true, Text = "", AutoButtonColor = false,
	}, body)
	canvas.Activated:Connect(function(input)
		if not input then
			return
		end
		local x = (input.Position.X - canvas.AbsolutePosition.X) / canvas.AbsoluteSize.X
		local z = (input.Position.Y - canvas.AbsolutePosition.Y) / canvas.AbsoluteSize.Y
		State.target = Vector3.new(MIN_X + x * SPAN, 0, MIN_Z + z * SPAN)
		sound("Click")
		Hud.toast("Waypoint set. Follow the beam.")
	end)
	Kit.round(canvas, 10)
	Kit.outline(canvas, 4)
	districts(canvas)
	for _, link in roads and roads.links or {} do
		segment(canvas, node(roads.nodes[link[1]]), node(roads.nodes[link[2]]), 3, Color3.fromRGB(200, 210, 225), 3)
	end
	for _, spot in Map.places() do
		pin(canvas, spot.at, spot.icon, 20)
	end
	local routeLines: { Frame } = {}
	local routeAt = 0

	local listFrame = make("ScrollingFrame", {
		Position = UDim2.fromOffset(368, 0), Size = UDim2.new(1, -368, 1, 0), BackgroundTransparency = 1, BorderSizePixel = 0,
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
			local frame = make("Frame", { Size = UDim2.new(1, 0, 0, 116), LayoutOrder = order, BackgroundColor3 = Color3.new(1, 1, 1) }, listFrame)
			Kit.round(frame, 12)
			Kit.outline(frame, 3.5)
			Kit.gradient(frame, colors[1], colors[2])
			Kit.label(frame, "⭐ " .. moment.title, { Size = UDim2.new(1, -8, 0, 26), Position = UDim2.fromOffset(4, 4), TextSize = 18 })
			local info = Kit.label(frame, "", { Size = UDim2.new(1, -8, 0, 38), Position = UDim2.fromOffset(4, 30), TextSize = 16 })
			Kit.button(frame, {
				text = "Show me", color = "green", size = UDim2.new(1, -16, 0, 40), position = UDim2.fromOffset(8, 70),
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
			local moment = Moments[occasion.momentId]
			local status = if occasion.live then "LIVE NOW" else "starts in " .. clock(occasion.seconds)
			card.info.Text = `{status}\n{moment.district} · {occasion.distance} studs`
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
		if kind == "radar" then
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
				local part = make("Part", {
					Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 0.6,
					Material = Enum.Material.Neon, Color = Kit.Gold, Shape = Enum.PartType.Cylinder,
					Size = Vector3.new(120, 3, 3), CFrame = CFrame.new(occasion.origin.Position + Vector3.new(0, 70, 0)) * CFrame.Angles(0, 0, math.pi / 2),
				}, workspace)
				local billboard = make("BillboardGui", { Size = UDim2.fromOffset(240, 60), AlwaysOnTop = true, MaxDistance = 2500, StudsOffsetWorldSpace = Vector3.new(0, -52, 0) }, part)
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

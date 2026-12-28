--[[
Global Top 100 boards (OrderedDataStore) and time played. A board is a part named
Board_Clicks, Board_Rebirths or Board_Time in the city (a model's "Screen" part also
works); without one a plain board is put up beside the spawn.
]]
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Data = require(script.Parent.Data)
local World = require(script.Parent.World)

local Boards = {}

local WRITE, READ, TOP = 90, 120, 100

local BOARDS = {
	{ id = "Clicks", title = "🖱️ Most Clicks earned", value = function(data)
		return data.earned
	end },
	{ id = "Rebirths", title = "🔄 Most Rebirths", value = function(data)
		return data.rebirths
	end },
	{ id = "Time", title = "⏱️ Most Time played", value = function(data)
		return data.playSeconds
	end, show = function(seconds)
		return `{seconds // 3600}h {seconds % 3600 // 60}m`
	end },
}

local lists: { [string]: ScrollingFrame } = {}
local names: { [number]: string } = {}

local function store(id: string): OrderedDataStore?
	local ok, result = pcall(DataStoreService.GetOrderedDataStore, DataStoreService, "Top_" .. id)
	return if ok then result else nil
end

local function nameOf(userId: number): string
	if not names[userId] then
		local ok, result = pcall(Players.GetNameFromUserIdAsync, Players, userId)
		names[userId] = if ok then result else "Player " .. userId
	end
	return names[userId]
end

local function save(player: Player)
	local data = Data.get(player)
	if not data or player.UserId <= 0 then
		return
	end
	for _, board in BOARDS do
		local value = math.floor(board.value(data))
		local target = store(board.id)
		if value > 0 and target then
			pcall(target.SetAsync, target, tostring(player.UserId), value)
		end
	end
end

local function row(parent: GuiObject, rank: number, name: string, value: string)
	local label = Instance.new("TextLabel")
	label.Size = UDim2.new(1, -16, 0, 34)
	label.LayoutOrder = rank
	label.BackgroundColor3 = if rank % 2 == 0 then Color3.fromRGB(236, 238, 246) else Color3.new(1, 1, 1)
	label.BorderSizePixel = 0
	label.Font = Enum.Font.FredokaOne
	label.TextSize = 24
	label.TextColor3 = if rank <= 3 then Color3.fromRGB(214, 130, 0) else Color3.fromRGB(30, 30, 45)
	label.Text = `  #{rank}   {name}   ·   {value}`
	label.TextXAlignment = Enum.TextXAlignment.Left
	label.TextTruncate = Enum.TextTruncate.AtEnd
	label.Parent = parent
end

local function refresh(board: any)
	local list, target = lists[board.id], store(board.id)
	if not list or not target then
		return
	end
	local ok, entries = pcall(function()
		return target:GetSortedAsync(false, TOP):GetCurrentPage()
	end)
	if not ok then
		return
	end
	for _, child in list:GetChildren() do
		if child:IsA("TextLabel") then
			child:Destroy()
		end
	end
	for rank, entry in entries do
		local value = if board.show then board.show(entry.value) else tostring(entry.value)
		row(list, rank, nameOf(tonumber(entry.key) or 0), value)
	end
end

local function screenFor(board: any, index: number): BasePart
	local at = World.stands["Board_" .. board.id]
	if not at then
		-- a row of three across from the spawn, facing it
		local spot = (World.spawn * CFrame.new((index - 2) * 15, 0, -34)).Position
		at = CFrame.lookAt(spot, Vector3.new(World.spawn.X, spot.Y, World.spawn.Z))
	end
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local models = assets and assets:FindFirstChild("Models")
	local template = models and models:FindFirstChild("LeaderBoard")
	if template and template:IsA("Model") then
		local model = template:Clone()
		model:PivotTo(at)
		model.Parent = workspace
		local screen = model:FindFirstChild("Screen", true)
		if screen and screen:IsA("BasePart") then
			return screen
		end
	end
	local part = Instance.new("Part")
	part.Name = "LeaderboardScreen"
	part.Anchored = true
	part.Size = Vector3.new(12, 18, 0.6)
	part.Color = Color3.fromRGB(230, 40, 150)
	part.Material = Enum.Material.SmoothPlastic
	part.CFrame = at * CFrame.new(0, 10, 0)
	part.Parent = workspace
	return part
end

local function build(board: any, index: number)
	local screen = screenFor(board, index)
	screen.Transparency = 0
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 40
	gui.LightInfluence = 0
	gui.MaxDistance = 250
	local title = Instance.new("TextLabel")
	title.Size = UDim2.new(1, 0, 0, 70)
	title.BackgroundColor3 = Color3.fromRGB(230, 40, 150)
	title.Font = Enum.Font.FredokaOne
	title.TextSize = 34
	title.TextColor3 = Color3.new(1, 1, 1)
	title.TextStrokeTransparency = 0
	title.Text = board.title
	title.Parent = gui
	local list = Instance.new("ScrollingFrame")
	list.Position = UDim2.fromOffset(0, 70)
	list.Size = UDim2.new(1, 0, 1, -70)
	list.CanvasSize = UDim2.new()
	list.AutomaticCanvasSize = Enum.AutomaticSize.Y
	list.BackgroundColor3 = Color3.new(1, 1, 1)
	list.Parent = gui
	local layout = Instance.new("UIListLayout")
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.Parent = list
	gui.Parent = screen
	lists[board.id] = list
end

function Boards.start()
	for index, board in BOARDS do
		build(board, index)
	end
	task.spawn(function()
		while true do
			for _, board in BOARDS do
				refresh(board)
			end
			task.wait(READ)
		end
	end)
	task.spawn(function()
		local since = 0
		while true do
			task.wait(5)
			since += 5
			for _, player in Players:GetPlayers() do
				local data = Data.get(player)
				if data then
					data.playSeconds += 5
				end
				if since >= WRITE then
					task.spawn(save, player)
				end
			end
			if since >= WRITE then
				since = 0
			end
		end
	end)
end

function Boards.remove(player: Player)
	task.spawn(save, player)
end

return Boards

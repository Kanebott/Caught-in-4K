-- Competition: server and weekly leaderboards, the leader's crown, one-on-one film-offs.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Stats = require(script.Parent.Stats)
local Pages = require(script.Parent.Pages)
local Props = require(script.Parent.Props)

local Rivals = {}

local FILMOFF_SECONDS = 90

local session: { [Player]: number } = {}
local invites: { [Player]: Player } = {} -- invited -> challenger
local duels: { [Player]: any } = {}
local weeklyPending: { [number]: number } = {}
local weeklyTop: { any } = {}

local function weeklyStore(): OrderedDataStore
	return DataStoreService:GetOrderedDataStore("Clicks_week_" .. math.floor(os.time() / 604800))
end

local function standings(): { any }
	local list = {}
	for player, clicks in session do
		if player.Parent then
			table.insert(list, { player = player, clicks = clicks })
		end
	end
	table.sort(list, function(a, b)
		return a.clicks > b.clicks
	end)
	return list
end

local function crown(player: Player?)
	for _, other in Players:GetPlayers() do
		local head = other.Character and other.Character:FindFirstChild("Head")
		local existing = head and head:FindFirstChild("Crown")
		if existing and other ~= player then
			existing:Destroy()
		elseif head and other == player and not existing then
			local art = Props.weld("Crown", head :: BasePart, CFrame.new(0, (head :: BasePart).Size.Y / 2, 0), head)
			if art then
				art.Name = "Crown"
				continue
			end
			local billboard = Instance.new("BillboardGui")
			billboard.Name = "Crown"
			billboard.Size = UDim2.fromOffset(40, 40)
			billboard.StudsOffset = Vector3.new(0, 3, 0)
			billboard.AlwaysOnTop = false
			local label = Instance.new("TextLabel")
			label.Size = UDim2.fromScale(1, 1)
			label.BackgroundTransparency = 1
			label.Text = "👑"
			label.TextScaled = true
			label.Parent = billboard
			billboard.Parent = head
		end
	end
end

local function updateCrown()
	local top = standings()[1]
	crown(top and top.clicks > 0 and top.player or nil)
end

function Rivals.uploaded(player: Player, clicks: number)
	session[player] = (session[player] or 0) + clicks
	weeklyPending[player.UserId] = (weeklyPending[player.UserId] or 0) + clicks
	local duel = duels[player]
	if duel then
		duel.best[player] = math.max(duel.best[player] or 0, clicks)
	end
	updateCrown()
end

local function finishDuel(duel: any)
	local a, b = duel.a, duel.b
	if duels[a] ~= duel then
		return
	end
	duels[a], duels[b] = nil, nil
	local sa, sb = duel.best[a] or 0, duel.best[b] or 0
	local winner = if sa > sb then a elseif sb > sa then b else nil
	for _, player in { a, b } do
		if player.Parent then
			Net.get("Notice"):FireClient(player, "toast",
				if winner == nil then "Film-off: draw!" elseif winner == player then "🏆 You won the film-off! +25 followers" else "Film-off lost. Rematch?")
		end
	end
	if winner and winner.Parent then
		Stats.add(winner, "followers", 25, "filmoff")
	end
end

local function leaderboardPage(player: Player)
	local rows = { { text = "THIS SERVER" } }
	for i, entry in standings() do
		table.insert(rows, {
			text = `{i}. {entry.player.DisplayName}`,
			sub = entry.clicks .. " clicks",
			buttons = if entry.player ~= player then { { label = "Film-off", color = "red", action = "filmOff", arg = entry.player.UserId } } else nil,
		})
	end
	for _, other in Players:GetPlayers() do
		if other ~= player and not session[other] then
			table.insert(rows, { text = other.DisplayName, sub = "no uploads yet", buttons = { { label = "Film-off", color = "red", action = "filmOff", arg = other.UserId } } })
		end
	end
	if invites[player] then
		table.insert(rows, 1, { text = invites[player].DisplayName .. " challenges you!", buttons = { { label = "Accept", color = "green", action = "acceptFilmOff" } } })
	end
	table.insert(rows, { text = "TOP CREATORS THIS WEEK" })
	for i, entry in weeklyTop do
		table.insert(rows, { text = `{i}. {entry.name}`, sub = entry.clicks .. " clicks" })
	end
	return "Leaderboard", rows
end

local function syncWeekly()
	local ok, err = pcall(function()
		local store = weeklyStore()
		for userId, clicks in weeklyPending do
			store:IncrementAsync(tostring(userId), clicks)
			weeklyPending[userId] = nil
		end
		local top = {}
		for _, entry in store:GetSortedAsync(false, 10):GetCurrentPage() do
			local found, name = pcall(Players.GetNameFromUserIdAsync, Players, tonumber(entry.key))
			table.insert(top, { name = found and name or "creator", clicks = entry.value })
		end
		weeklyTop = top
	end)
	if not ok then
		warn("Weekly board: " .. tostring(err))
	end
end

function Rivals.start()
	Pages.page("leaderboard", leaderboardPage)
	Pages.action("filmOff", function(player, userId)
		local target = type(userId) == "number" and Players:GetPlayerByUserId(userId)
		if not target or target == player or duels[player] or duels[target] then
			return "Not available for a film-off."
		end
		invites[target] = player
		Pages.toast(target, player.DisplayName .. " challenges you to a film-off! Open Ranks.")
		return "Challenge sent."
	end)
	Pages.action("acceptFilmOff", function(player)
		local challenger = invites[player]
		invites[player] = nil
		if not challenger or not challenger.Parent or duels[challenger] or duels[player] then
			return "That challenge is gone."
		end
		local duel = { a = challenger, b = player, best = {} }
		duels[challenger], duels[player] = duel, duel
		for _, p in { challenger, player } do
			Pages.toast(p, `🎬 Film-off! Best single upload in {FILMOFF_SECONDS} seconds wins.`)
		end
		task.delay(FILMOFF_SECONDS, finishDuel, duel)
		return nil
	end)
	Players.PlayerAdded:Connect(function(player)
		player.CharacterAdded:Connect(function()
			task.wait(1)
			updateCrown()
		end)
	end)
	task.spawn(function()
		while true do
			syncWeekly()
			task.wait(90)
		end
	end)
end

function Rivals.remove(player: Player)
	session[player] = nil
	invites[player] = nil
	for invited, challenger in invites do
		if challenger == player then
			invites[invited] = nil
		end
	end
	if duels[player] then
		finishDuel(duels[player])
	end
	updateCrown()
end

return Rivals

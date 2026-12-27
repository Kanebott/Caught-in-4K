--[[
Trade dock. Both sides confirm twice; any change unconfirms and locks for a few
seconds. A committed trade is one record in a journal store, so a crash between
the two saves cannot duplicate or lose items: each profile applies the record
exactly once, at the latest the next time it loads.
]]
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local PolicyService = game:GetService("PolicyService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Game).Trading
local Rules = require(ReplicatedStorage.Shared.Logic.Trade)
local Profile = require(ReplicatedStorage.Shared.Logic.Profile)

local Data = require(script.Parent.Data)
local Pages = require(script.Parent.Pages)
local World = require(script.Parent.World)

local Trading = {}

local requests: { [Player]: Player } = {} -- invited -> inviter
local sessions: { [Player]: any } = {}

local function journal(): DataStore
	return DataStoreService:GetDataStore("Trades_v1")
end

local function eligible(player: Player): boolean
	local ok, info = pcall(PolicyService.GetPolicyInfoForPlayerAsync, PolicyService, player)
	return ok and info.IsPaidItemTradingAllowed == true
end

local function atDock(player: Player): boolean
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	return root ~= nil and (root.Position - World.tradeDock.Position).Magnitude < 60
end

local function other(session: any, player: Player): Player
	return if session.a == player then session.b else session.a
end

local function changed(session: any)
	session.stage = { [session.a] = 0, [session.b] = 0 }
	session.lockedUntil = os.clock() + Config.LockSeconds
end

local function close(session: any, message: string)
	for _, player in { session.a, session.b } do
		if sessions[player] == session then
			sessions[player] = nil
			if player.Parent then
				Pages.toast(player, message)
				Pages.open(player, "trade")
			end
		end
	end
end

local function settle(player: Player, tradeId: string)
	local data = Data.get(player)
	if not data then
		return
	end
	local ok, record = pcall(function()
		return journal():GetAsync(tradeId)
	end)
	if not ok then
		return -- try again next time
	end
	local side = record and record.sides[tostring(player.UserId)]
	if side then
		Rules.apply(data, tradeId, side.give, side.receive, side.partner, record.at, Config.HoldSeconds)
	else
		data.openTrades[tradeId] = nil
	end
end

local function execute(session: any)
	local a, b = session.a, session.b
	local da, db = Data.get(a), Data.get(b)
	local now = os.time()
	if not da or not db then
		return close(session, "Trade cancelled.")
	end
	local problem = Rules.check(da, session.offers[a], now, Config.MaxItemsPerSide)
		or Rules.check(db, session.offers[b], now, Config.MaxItemsPerSide)
	if problem then
		return close(session, problem)
	end
	session.executing = true

	local function take(data, uids)
		local items = {}
		for _, uid in uids do
			items[uid] = data.items[uid]
		end
		return items
	end
	local tradeId = HttpService:GenerateGUID(false)
	-- 1. both profiles remember the trade  2. commit once  3. each applies it
	da.openTrades[tradeId], db.openTrades[tradeId] = true, true
	if not (Data.save(a) and Data.save(b)) then
		da.openTrades[tradeId], db.openTrades[tradeId] = nil, nil
		return close(session, "Saving failed. Nothing was traded.")
	end
	-- both may have changed while saving
	if Data.get(a) ~= da or Data.get(b) ~= db then
		return close(session, "Trade cancelled.")
	end
	problem = Rules.check(da, session.offers[a], now, Config.MaxItemsPerSide) or Rules.check(db, session.offers[b], now, Config.MaxItemsPerSide)
	if problem then
		return close(session, problem)
	end
	local record = {
		at = now,
		sides = {
			[tostring(a.UserId)] = { give = session.offers[a], receive = take(db, session.offers[b]), partner = b.UserId },
			[tostring(b.UserId)] = { give = session.offers[b], receive = take(da, session.offers[a]), partner = a.UserId },
		},
	}
	local ok = pcall(function()
		journal():SetAsync(tradeId, record)
	end)
	if not ok then
		-- unknown whether the write landed: settle() on both reads the journal and decides
		settle(a, tradeId)
		settle(b, tradeId)
		return close(session, "Trade could not be confirmed. Check your items.")
	end
	for player, data in { [a] = da, [b] = db } do
		local side = record.sides[tostring(player.UserId)]
		Rules.apply(data, tradeId, side.give, side.receive, side.partner, now, Config.HoldSeconds)
		task.spawn(Data.save, player)
	end
	close(session, "✅ Trade complete! New items are held for 3 days.")
end

local function page(player: Player)
	local rows = {}
	local data = Data.get(player)
	if not Config.Enabled then
		return "Trade dock", { { text = "Trading opens soon.", sub = "It launches after saving has passed the duplication tests." } }
	end
	if not data then
		return "Trade dock", rows
	end
	local session = sessions[player]
	if session then
		local partner = other(session, player)
		local partnerData = Data.get(partner)
		table.insert(rows, {
			text = "Trading with " .. partner.DisplayName,
			sub = `You confirmed {session.stage[player]}/2, they confirmed {session.stage[partner]}/2`,
			buttons = {
				{ label = "Confirm", color = "green", action = "tradeConfirm" },
				{ label = "Cancel", color = "red", action = "tradeCancel" },
			},
		})
		local function line(owner, ownerData, uid)
			local item = ownerData and ownerData.items[uid]
			if not item then
				return "?"
			end
			return item.title .. (if item.serial then " #" .. item.serial else "") .. ` · {#item.history} owners before`
		end
		for _, uid in session.offers[partner] do
			table.insert(rows, { text = "They give: " .. line(partner, partnerData, uid) })
		end
		for uid, item in data.items do
			if not item.bound then
				local offered = table.find(session.offers[player], uid) ~= nil
				table.insert(rows, {
					text = (if offered then "➡️ " else "") .. line(player, data, uid),
					sub = if item.holdUntil > os.time() then "On 3-day hold" else nil,
					buttons = { { label = if offered then "Remove" else "Offer", color = if offered then "red" else "blue", action = "tradeOffer", arg = uid } },
				})
			end
		end
		table.insert(rows, { text = "Refresh", buttons = { { label = "↻", color = "grey", action = "tradeRefresh" } } })
	else
		table.insert(rows, { text = `Trader rank: {Profile.countKeys(data.tradePartners)} different partners` })
		if requests[player] then
			table.insert(rows, { text = requests[player].DisplayName .. " wants to trade", buttons = { { label = "Accept", color = "green", action = "tradeAccept" } } })
		end
		for _, candidate in Players:GetPlayers() do
			if candidate ~= player then
				table.insert(rows, { text = candidate.DisplayName, buttons = { { label = "Ask", color = "blue", action = "tradeAsk", arg = candidate.UserId } } })
			end
		end
	end
	return "Trade dock", rows
end

function Trading.start()
	Pages.page("trade", page)
	game:GetService("ProximityPromptService").PromptTriggered:Connect(function(prompt, player)
		if prompt.Name == "TradePrompt" then
			Pages.open(player, "trade")
		end
	end)
	if not Config.Enabled then
		return
	end
	Data.loaded:Connect(function(player, data)
		for tradeId in data.openTrades do
			settle(player, tradeId)
		end
	end)
	Pages.action("tradeAsk", function(player, userId)
		local target = type(userId) == "number" and Players:GetPlayerByUserId(userId)
		if not target or target == player or sessions[player] or sessions[target] then
			return "Not available."
		end
		if not atDock(player) then
			return "Go to the Trade Dock first."
		end
		if not eligible(player) or not eligible(target) then
			return "Trading is not available for one of you."
		end
		requests[target] = player
		Pages.toast(target, player.DisplayName .. " wants to trade. Open Trade.")
		return "Request sent."
	end)
	Pages.action("tradeAccept", function(player)
		local inviter = requests[player]
		requests[player] = nil
		if not inviter or not inviter.Parent or sessions[inviter] or sessions[player] or not atDock(player) then
			return "Meet at the Trade Dock."
		end
		local session = { a = inviter, b = player, offers = { [inviter] = {}, [player] = {} } }
		changed(session)
		sessions[inviter], sessions[player] = session, session
		Pages.open(inviter, "trade")
		return nil, "trade"
	end)
	Pages.action("tradeOffer", function(player, uid)
		local session = sessions[player]
		local data = Data.get(player)
		if not session or session.executing or not data or type(uid) ~= "string" then
			return nil
		end
		local offer = session.offers[player]
		local index = table.find(offer, uid)
		if index then
			table.remove(offer, index)
		else
			table.insert(offer, uid)
			local problem = Rules.check(data, offer, os.time(), Config.MaxItemsPerSide)
			if problem then
				table.remove(offer)
				return problem
			end
		end
		changed(session)
		Pages.open(other(session, player), "trade")
		return nil, "trade"
	end)
	Pages.action("tradeConfirm", function(player)
		local session = sessions[player]
		if not session or session.executing then
			return nil
		end
		if os.clock() < session.lockedUntil then
			return "Offer just changed. Check it, then confirm."
		end
		local partner = other(session, player)
		local stage = session.stage
		-- second confirmation only after the partner has confirmed once
		if stage[player] == 0 then
			stage[player] = 1
		elseif stage[player] == 1 and stage[partner] >= 1 then
			stage[player] = 2
		end
		if stage[player] == 2 and stage[partner] == 2 then
			execute(session)
			return nil
		end
		Pages.open(partner, "trade")
		return nil, "trade"
	end)
	Pages.action("tradeCancel", function(player)
		local session = sessions[player]
		if session and not session.executing then
			close(session, "Trade cancelled.")
		end
		return nil
	end)
	Pages.action("tradeRefresh", function()
		return nil, "trade"
	end)
end

function Trading.remove(player: Player)
	requests[player] = nil
	for invited, inviter in requests do
		if inviter == player then
			requests[invited] = nil
		end
	end
	local session = sessions[player]
	if session and not session.executing then
		close(session, "Trade partner left.")
	end
end

return Trading

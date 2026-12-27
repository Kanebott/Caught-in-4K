-- Robux purchases. Idempotent receipts, saved before they are confirmed.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Store = require(ReplicatedStorage.Shared.Config.Store)

local Data = require(script.Parent.Data)
local Stats = require(script.Parent.Stats)
local Pages = require(script.Parent.Pages)
local Inventory = require(script.Parent.Inventory)

local Shop = {}

-- buyer -> the friend the next purchase is for
local gifts: { [Player]: Player } = {}

local function productByKey(key: any)
	for _, product in Store.Products do
		if product.key == key and product.id ~= 0 then
			return product
		end
	end
	return nil
end

local function productById(id: number)
	for _, product in Store.Products do
		if product.id == id then
			return product
		end
	end
	return nil
end

local function processReceipt(info): Enum.ProductPurchaseDecision
	local retry = Enum.ProductPurchaseDecision.NotProcessedYet
	local player = Players:GetPlayerByUserId(info.PlayerId)
	local data = player and Data.get(player)
	local product = productById(info.ProductId)
	if not player or not data or not product then
		return retry
	end
	if not data.receipts[info.PurchaseId] then
		local friend = gifts[player]
		local friendData = friend and friend.Parent and Data.get(friend)
		local target = friendData or data -- the friend left: the buyer keeps it
		for _, id in product.items do
			-- anything bought with Robux is bound to whoever receives it
			Inventory.grant(target, id, product.title, { bound = true })
		end
		if friendData then
			if not Data.save(friend) then
				return retry
			end
			Pages.toast(friend, `🎁 {player.DisplayName} sent you {product.title}!`)
		end
		gifts[player] = nil
		data.receipts[info.PurchaseId] = true
		table.insert(data.receiptOrder, info.PurchaseId)
		while #data.receiptOrder > 100 do
			data.receipts[table.remove(data.receiptOrder, 1)] = nil
		end
		data.stats.robuxSpent += info.CurrencySpent
	end
	if not Data.save(player) then
		return retry
	end
	Stats.event(player, "Purchase_" .. product.key, info.CurrencySpent)
	Pages.toast(player, "💜 Thank you! " .. product.title)
	return Enum.ProductPurchaseDecision.PurchaseGranted
end

local function checkPasses(player: Player)
	for _, pass in Store.Passes do
		if pass.id ~= 0 then
			local ok, owns = pcall(MarketplaceService.UserOwnsGamePassAsync, MarketplaceService, player.UserId, pass.id)
			if ok and owns then
				player:SetAttribute("Pass_" .. pass.key, true)
			end
		end
	end
end

local function page(player: Player)
	local rows = {}
	for _, product in Store.Products do
		if product.id ~= 0 and not (product.once and Inventory.has(player, product.items[1])) then
			table.insert(rows, { text = product.title, buttons = { { label = "Buy", color = "green", action = "robux", arg = product.key } } })
			for _, friend in Players:GetPlayers() do
				if friend ~= player and not Inventory.has(friend, product.items[1]) then
					table.insert(rows, { text = `🎁 {product.title} for {friend.DisplayName}`, buttons = { { label = "Gift", color = "purple", action = "gift", arg = product.key .. ":" .. friend.UserId } } })
				end
			end
		end
	end
	for _, pass in Store.Passes do
		if pass.id ~= 0 and not player:GetAttribute("Pass_" .. pass.key) then
			table.insert(rows, { text = pass.title, buttons = { { label = "Buy", color = "green", action = "pass", arg = pass.key } } })
		end
	end
	if #rows == 0 then
		table.insert(rows, { text = "Nothing for sale yet.", sub = "Products appear once their ids are set." })
	end
	return "Style shop (looks only)", rows
end

function Shop.start()
	MarketplaceService.ProcessReceipt = processReceipt
	Pages.page("shop", page)
	Pages.action("robux", function(player, key)
		local product = productByKey(key)
		gifts[player] = nil
		if product then
			MarketplaceService:PromptProductPurchase(player, product.id)
		end
		return nil
	end)
	Pages.action("gift", function(player, arg)
		local key, userId = string.match(tostring(arg), "^(%w+):(%d+)$")
		local product = productByKey(key)
		local friend = userId and Players:GetPlayerByUserId(tonumber(userId) :: number)
		if product and friend and friend ~= player and not Inventory.has(friend, product.items[1]) then
			gifts[player] = friend
			MarketplaceService:PromptProductPurchase(player, product.id)
		end
		return nil
	end)
	Players.PlayerRemoving:Connect(function(player)
		gifts[player] = nil
	end)
	Pages.action("pass", function(player, key)
		for _, pass in Store.Passes do
			if pass.key == key and pass.id ~= 0 then
				MarketplaceService:PromptGamePassPurchase(player, pass.id)
			end
		end
		return nil
	end)
	MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player, _, bought)
		if bought then
			checkPasses(player)
		end
	end)
	Data.loaded:Connect(function(player)
		checkPasses(player)
	end)
end

return Shop

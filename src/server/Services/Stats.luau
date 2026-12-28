-- The one place currencies change. Also leaderstats, titles and analytics.
local AnalyticsService = game:GetService("AnalyticsService")
local Players = game:GetService("Players")

local Data = require(script.Parent.Data)

local Stats = {}

local funnelSteps = { "Joined", "StartedRecording", "CaughtMoment", "Uploaded", "UploadedAgain" }
local reached: { [Player]: number } = {}

local mirrored = { "followers", "likes", "cash", "reputation" }
local names = { followers = "Clout", likes = "Likes", cash = "Clicks", reputation = "Reputation" }

function Stats.funnel(player: Player, step: number)
	if (reached[player] or 0) >= step then
		return
	end
	reached[player] = step
	pcall(function()
		AnalyticsService:LogOnboardingFunnelStepEvent(player, step, funnelSteps[step])
	end)
end

function Stats.event(player: Player, name: string, value: number?)
	pcall(function()
		AnalyticsService:LogCustomEvent(player, name, value or 1)
	end)
end

function Stats.refresh(player: Player)
	local data = Data.get(player)
	local leaderstats = player:FindFirstChild("leaderstats") :: any
	if not data or not leaderstats then
		return
	end
	for _, field in mirrored do
		leaderstats[names[field]].Value = data[field]
	end
end

-- currency: "cash" | "followers" | "likes" | "clicks" | "reputation". Returns false if it would go negative.
function Stats.add(player: Player, currency: string, amount: number, reason: string): boolean
	local data = Data.get(player)
	if not data or data[currency] + amount < 0 then
		return false
	end
	data[currency] += amount
	if currency == "cash" and amount > 0 then
		data.earned += amount
	end
	Stats.refresh(player)
	if currency == "cash" and amount ~= 0 then
		pcall(function()
			AnalyticsService:LogEconomyEvent(player,
				if amount > 0 then Enum.AnalyticsEconomyFlowType.Source else Enum.AnalyticsEconomyFlowType.Sink,
				"Clicks", math.abs(amount), data.cash,
				if amount > 0 then Enum.AnalyticsEconomyTransactionType.Gameplay.Name else Enum.AnalyticsEconomyTransactionType.Shop.Name,
				reason)
		end)
	end
	return true
end

function Stats.friendBonus(player: Player, perFriend: number, cap: number): number
	local bonus = 0
	for _, other in Players:GetPlayers() do
		if other ~= player then
			local ok, friends = pcall(player.IsFriendsWithAsync, player, other.UserId)
			if ok and friends then
				bonus += perFriend
			end
		end
	end
	return math.min(bonus, cap)
end

function Stats.setup(player: Player)
	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"
	for _, field in mirrored do
		local value = Instance.new("IntValue")
		value.Name = names[field]
		value.Parent = leaderstats
	end
	leaderstats.Parent = player
	Stats.refresh(player)
	Stats.funnel(player, 1)
end

function Stats.remove(player: Player)
	reached[player] = nil
end

return Stats

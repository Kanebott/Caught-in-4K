-- Session-only numbers (saving is stage 3) and the onboarding funnel.
local AnalyticsService = game:GetService("AnalyticsService")

local Stats = {}

local funnelSteps = { "Joined", "StartedRecording", "CaughtMoment", "Uploaded", "UploadedAgain" }
local reached: { [Player]: number } = {}

function Stats.funnel(player: Player, step: number)
	if (reached[player] or 0) >= step then
		return
	end
	reached[player] = step
	pcall(function()
		AnalyticsService:LogOnboardingFunnelStepEvent(player, step, funnelSteps[step])
	end)
end

function Stats.start() end

function Stats.add(player: Player)
	if player:FindFirstChild("leaderstats") then
		return
	end
	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"
	for _, name in { "Followers", "Clicks", "Cash" } do
		local value = Instance.new("IntValue")
		value.Name = name
		value.Parent = leaderstats
	end
	leaderstats.Parent = player
	Stats.funnel(player, 1)
end

function Stats.reward(player: Player, clicks: number, cash: number, followers: number)
	local leaderstats = player:FindFirstChild("leaderstats") :: any
	if not leaderstats then
		return
	end
	leaderstats.Clicks.Value += clicks
	leaderstats.Cash.Value += cash
	leaderstats.Followers.Value += followers
	pcall(function()
		if cash > 0 then
			AnalyticsService:LogEconomyEvent(player, Enum.AnalyticsEconomyFlowType.Source, "Cash", cash,
				leaderstats.Cash.Value, Enum.AnalyticsEconomyTransactionType.Gameplay.Name)
		end
	end)
end

function Stats.remove(player: Player)
	reached[player] = nil
end

return Stats

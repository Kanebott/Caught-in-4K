-- Daily reward with a forgiving streak, and 3 contracts a day that stack for up to 3 days.
local Daily = {}

Daily.KINDS = {
	{ kind = "upload", target = 3, text = "Upload 3 clips", cash = 1500 },
	{ kind = "hook", target = 2, text = "Catch the hook twice", cash = 1800 },
	{ kind = "payoff", target = 2, text = "Catch 2 payoffs", cash = 1800 },
	{ kind = "moods", target = 2, text = "Upload 2 trending clips", cash = 2200 },
	{ kind = "rare", target = 1, text = "Upload a Rare or better moment", cash = 2500 },
	{ kind = "help", target = 2, text = "Help 2 people", cash = 1200 },
}

function Daily.dayOf(now: number): number
	return math.floor(now / 86400)
end

-- adds 3 contracts per missed day, keeping at most 9
function Daily.refresh(contracts: any, today: number)
	if contracts.day >= today then
		return
	end
	local missed = if contracts.day == 0 then 1 else math.min(today - contracts.day, 3)
	for offset = missed - 1, 0, -1 do
		local day = today - offset
		for i = 1, 3 do
			local template = Daily.KINDS[(day * 3 + i) % #Daily.KINDS + 1]
			table.insert(contracts.list, {
				kind = template.kind, target = template.target, text = template.text, cash = template.cash,
				progress = 0, day = day,
			})
		end
	end
	while #contracts.list > 9 do
		table.remove(contracts.list, 1)
	end
	contracts.day = today
end

-- returns the cash of contracts finished by this event; finished ones are removed
function Daily.progress(contracts: any, kind: string): number
	local earned = 0
	for i = #contracts.list, 1, -1 do
		local contract = contracts.list[i]
		if contract.kind == kind then
			contract.progress += 1
			if contract.progress >= contract.target then
				earned += contract.cash
				table.remove(contracts.list, i)
			end
			break
		end
	end
	return earned
end

-- one missed day keeps the streak; longer gaps restart it
function Daily.claim(daily: any, today: number, rewards: { number }): number?
	if daily.lastClaimDay >= today then
		return nil
	end
	if today - daily.lastClaimDay <= 2 then
		daily.streak = daily.streak % #rewards + 1
	else
		daily.streak = 1
	end
	daily.lastClaimDay = today
	return rewards[daily.streak]
end

return Daily

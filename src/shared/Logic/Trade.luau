-- Rules of a trade, on plain profile tables.
local Trade = {}

-- nil when allowed, otherwise the reason
function Trade.check(profile: any, uids: { string }, now: number, maxItems: number): string?
	if #uids > maxItems then
		return "Too many items"
	end
	local seen = {}
	for _, uid in uids do
		local item = profile.items[uid]
		if not item or seen[uid] then
			return "Item not available"
		end
		if item.bound then
			return item.title .. " cannot be traded"
		end
		if profile.equipped and table.find(profile.equipped, uid) then
			return "Unequip " .. item.title .. " first"
		end
		if (item.holdUntil or 0) > now then
			return item.title .. " is still on its 3-day hold"
		end
		seen[uid] = true
	end
	return nil
end

-- Applies one side of a committed trade. Safe to call twice with the same trade id.
function Trade.apply(profile: any, tradeId: string, give: { string }, receive: { [string]: any }, partnerId: number, now: number, holdSeconds: number): boolean
	if profile.appliedTrades[tradeId] then
		return false
	end
	for _, uid in give do
		profile.items[uid] = nil
	end
	for uid, item in receive do
		local copy = table.clone(item)
		copy.holdUntil = now + holdSeconds
		copy.history = table.clone(item.history or {})
		table.insert(copy.history, { at = now, to = profile.userId or 0, from = partnerId })
		while #copy.history > 20 do
			table.remove(copy.history, 1)
		end
		profile.items[uid] = copy
	end
	profile.tradePartners[tostring(partnerId)] = true
	profile.appliedTrades[tradeId] = now
	profile.openTrades[tradeId] = nil
	return true
end

return Trade

-- The money formulas, kept pure so they can be tested.
local Career = require(script.Parent.Parent.Config.Career)

local Economy = {}

function Economy.cloutForTier(tier: number): number
	return math.floor(Career.TierBase * (tier - 1) ^ Career.TierPower)
end

function Economy.tier(clout: number): number
	for tier = Career.MaxTier, 2, -1 do
		if clout >= Economy.cloutForTier(tier) then
			return tier
		end
	end
	return 1
end

-- cost of going from `level` to level + 1
function Economy.tuneCost(part: string, level: number): number
	return math.floor(Career.Tuning.Parts[part].cost * Career.Tuning.Growth ^ level + 0.5)
end

function Economy.maxed(levels: { [string]: number }): boolean
	for _, part in Career.Tuning.Order do
		if (levels[part] or 0) < Career.Tuning.MaxLevel then
			return false
		end
	end
	return true
end

export type VehicleStats = { speed: number, accel: number, turn: number, brake: number, nitro: number }

function Economy.vehicle(baseSpeed: number, levels: { [string]: number }, prestige: number): VehicleStats
	local t = Career.Tuning
	return {
		speed = baseSpeed * (1 + t.Speed * (levels.Engine or 0)) * (1 + t.PrestigeSpeed * prestige),
		accel = t.AccelBase + t.Accel * (levels.Turbo or 0),
		turn = t.TurnBase + t.Turn * (levels.Tires or 0),
		brake = t.BrakeBase + t.Brake * (levels.Brakes or 0),
		nitro = t.NitroSeconds * (levels.Nitro or 0),
	}
end

-- best desk placed in the house
function Economy.deskBonus(layout: { { id: string } }): number
	local best = 0
	for _, placed in layout do
		best = math.max(best, Career.Desks[placed.id] or 0)
	end
	return best
end

function Economy.frameSlots(layout: { { id: string } }): number
	local slots = 0
	for _, placed in layout do
		slots += Career.Frames.Slots[placed.id] or 0
	end
	return math.min(slots, Career.Frames.MaxSlots)
end

-- can this held clip be sent? Clips of anything (no momentId) always can.
function Economy.sendable(clip: any, moments: { [string]: any }): boolean
	return clip.momentId == nil or moments[clip.momentId] ~= nil
end

-- where = "newsroom", "home" or "wifi"
function Economy.payout(clicks: number, where: string, deskBonus: number): (number, string, number)
	local multiplier, label = 1 + deskBonus, "Home studio"
	if where == "newsroom" then
		multiplier, label = Career.Upload.FrontPage, "Front Page deadline"
	elseif where == "wifi" then
		multiplier, label = Career.Upload.WifiReward, "Public Wi-Fi, " .. Career.Upload.WifiQuality
	end
	return math.floor(clicks * multiplier + 0.5), label, multiplier
end

-- what the clip looks like once it has been sent from there
function Economy.quality(where: string): string?
	return if where == "wifi" then Career.Upload.WifiQuality else nil -- nil is full 4K
end

function Economy.uploadSeconds(base: number, where: string, waiting: number): number
	if where == "home" then
		return base * Career.Upload.HomeSpeed
	elseif where == "wifi" then
		return base * Career.Upload.WifiSlow
	end
	return base + waiting * Career.Upload.QueueSeconds
end

-- Ad Revenue earned by framed clips since `since`
function Economy.adRevenue(frames: { { clicks: number, rarity: string? } }, slots: number, since: number, now: number): number
	local hours = math.clamp((now - since) / 3600, 0, Career.Frames.CapHours)
	local perHour = 0
	for i = 1, math.min(#frames, slots) do
		perHour += frames[i].clicks * Career.Frames.PerHour * (Career.Frames.Rarity[frames[i].rarity or "Scene"] or 1)
	end
	return math.floor(perHour * hours)
end

-- 0 in full day, 1 in full night; the same in every server
function Economy.night(now: number): number
	local phase, fade = Career.DayNight.PhaseSeconds, Career.DayNight.FadeSeconds
	local t = now % (phase * 2)
	if t < phase then
		return math.max(1 - t / fade, 0) -- dawn
	end
	return math.min((t - phase) / fade, 1) -- dusk
end

return Economy

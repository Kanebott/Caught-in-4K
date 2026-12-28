-- The saved data of one player. Bump VERSION and add a step in `migrate` when it changes.
local Profile = {}

Profile.VERSION = 2

function Profile.new(now: number)
	return {
		version = Profile.VERSION,
		cash = 0, followers = 0, likes = 0, clicks = 0, reputation = 0, uploads = 0,
		camera = "Phone", lens = "Stock", vehicle = "Skateboard",
		card = "SDCard1", radar = "NoRadar", uplink = "Net3G",
		tuning = {}, -- vehicleId -> { Engine, Turbo, Tires, Brakes, Nitro }
		prestige = {}, -- vehicleId -> times reborn as a Press Edition
		properties = {}, -- id -> true
		frames = {}, -- framed photos: { at, title, clicks, rarity }
		adSince = now, -- Ad Revenue counted from here
		equipped = {}, -- uids of the pets that follow (pets are items: { pet, variant, level })
		discovered = {}, -- "petId:variant" -> true
		zones = {}, -- districts ever visited
		indexClaimed = {}, -- index milestone number -> true
		passes = {}, -- perks redeemed from vouchers
		rebirths = 0,
		earned = 0, -- Clicks earned over all time (leaderboard)
		playSeconds = 0,
		totals = { frontPage = 0, home = 0, wifi = 0, posts = 0 },
		owned = { Phone = true, Stock = true, Skateboard = true },
		items = {}, -- uid -> { id, title, serial?, at, holdUntil, history = {} }
		album = {}, -- mood -> { momentId, clicks }
		bestClips = {},
		index = {}, -- momentId -> best clicks, for the collection screen
		home = { tier = "Room", owned = { Room = true }, layout = {}, likes = 0 },
		furniture = {}, -- id -> count not yet placed
		contracts = { day = 0, list = {} },
		daily = { lastClaimDay = 0, streak = 0 },
		event = { index = 0, tokens = 0, bought = {} },
		season = { index = 0, points = 0, claimed = {} },
		receipts = {}, receiptOrder = {},
		openTrades = {}, appliedTrades = {},
		tradePartners = {},
		stats = { firstJoin = now, sessions = 0, robuxSpent = 0 },
		settings = {},
	}
end

-- fills fields added since the profile was saved, without touching what is there
function Profile.migrate(data: any, now: number): any
	if (data.version or 1) < 2 then
		-- Clicks are the currency now and everything costs ten times as much
		data.cash = (data.cash or 0) * 10
		local renamed = { Wide = "LensWide", Tele = "LensTele" }
		data.lens = renamed[data.lens] or data.lens
		for old, new in renamed do
			if data.owned and data.owned[old] then
				data.owned[old], data.owned[new] = nil, true
			end
		end
	end
	local function fill(target, template)
		for key, value in template do
			if target[key] == nil then
				target[key] = value
			elseif type(value) == "table" and type(target[key]) == "table" and next(value) ~= nil then
				fill(target[key], value)
			end
		end
	end
	local fresh = Profile.new(now)
	-- collections keep exactly what was saved
	fresh.owned = nil :: any
	fill(data, fresh)
	data.version = Profile.VERSION
	return data
end

function Profile.countKeys(t: { [any]: any }): number
	local n = 0
	for _ in t do
		n += 1
	end
	return n
end

return Profile

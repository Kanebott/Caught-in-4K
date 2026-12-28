-- The saved data of one player. Bump VERSION and add a step in `migrate` when it changes.
local Profile = {}

Profile.VERSION = 1

function Profile.new(now: number)
	return {
		version = Profile.VERSION,
		cash = 0, followers = 0, likes = 0, clicks = 0, reputation = 0, uploads = 0,
		camera = "Phone", lens = "Stock", vehicle = "Skateboard",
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

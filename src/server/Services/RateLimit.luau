local RateLimit = {}
local last: { [Player]: { [string]: number } } = setmetatable({}, { __mode = "k" }) :: any

-- true when the player may do `key` again
function RateLimit.check(player: Player, key: string, minInterval: number): boolean
	local mine = last[player]
	if not mine then
		mine = {}
		last[player] = mine
	end
	local now = os.clock()
	if now - (mine[key] or -math.huge) < minInterval then
		return false
	end
	mine[key] = now
	return true
end

return RateLimit

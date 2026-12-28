-- Pure sampling of a moment timeline: the same answer on server and client.
local Moments = require(script.Parent.Config.Moments)

local MomentPath = {}

local function lerp(a, b, alpha)
	return a + (b - a) * alpha
end

local cache = {}

-- base keys, plus the ending's keys once it is known (the base pose is held until payoff)
local function keysFor(momentId: string, actor: string, ending: string?)
	local id = momentId .. "/" .. actor .. "/" .. (ending or "")
	local keys = cache[id]
	if keys then
		return keys
	end
	local moment = Moments[momentId]
	keys = table.clone(moment.actors[actor])
	local extra = ending and moment.endings[ending][actor]
	if extra then
		while #keys > 1 and keys[#keys][1] >= moment.payoff do
			table.remove(keys)
		end
		local last = keys[#keys]
		if last[1] < moment.payoff then
			table.insert(keys, { moment.payoff, last[2], last[3], last[4], last[5], last[6], last[7] })
		end
		for _, key in extra do
			table.insert(keys, key)
		end
	end
	cache[id] = keys
	return keys
end

-- World CFrame (bottom centre) of one actor, t seconds after the moment started.
function MomentPath.sample(momentId: string, actor: string, ending: string?, t: number, origin: CFrame): CFrame
	local keys = keysFor(momentId, actor, ending)
	local previous, nextKey = keys[1], nil
	for _, key in keys do
		if key[1] >= t then
			nextKey = key
			break
		end
		previous = key
	end
	nextKey = nextKey or previous
	local span = nextKey[1] - previous[1]
	local alpha = if span > 0 then math.clamp((t - previous[1]) / span, 0, 1) else 1
	-- pitch and roll are optional sixth and seventh values
	return origin
		* CFrame.new(lerp(previous[2], nextKey[2], alpha), lerp(previous[3], nextKey[3], alpha), lerp(previous[4], nextKey[4], alpha))
		* CFrame.Angles(0, math.rad(lerp(previous[5], nextKey[5], alpha)), 0)
		* CFrame.Angles(math.rad(lerp(previous[6] or 0, nextKey[6] or 0, alpha)), 0, math.rad(lerp(previous[7] or 0, nextKey[7] or 0, alpha)))
end

return MomentPath

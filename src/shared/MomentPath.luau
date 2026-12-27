-- Pure sampling of a moment timeline: the same answer on server and client.
local Moments = require(script.Parent.Config.Moments)

local MomentPath = {}

local function lerp(a, b, alpha)
	return a + (b - a) * alpha
end

-- ending keys continue the base keys; before payoff (or with no ending yet) only base keys count
local function sampleKeys(keys, extra, t)
	local previous = keys[1]
	for _, list in { keys, extra or {} } do
		for _, key in list do
			if key[1] >= t then
				local span = key[1] - previous[1]
				local alpha = if span > 0 then math.clamp((t - previous[1]) / span, 0, 1) else 1
				return lerp(previous[2], key[2], alpha), lerp(previous[3], key[3], alpha),
					lerp(previous[4], key[4], alpha), lerp(previous[5], key[5], alpha)
			end
			previous = key
		end
	end
	return previous[2], previous[3], previous[4], previous[5]
end

-- World CFrame (bottom centre) of one actor, t seconds after the moment started.
function MomentPath.sample(momentId: string, actor: string, ending: string?, t: number, origin: CFrame): CFrame
	local moment = Moments[momentId]
	local keys = moment.actors[actor]
	local extra = ending and moment.endings[ending][actor]
	-- hold the last base pose until payoff so ending motion does not start early
	if extra and t > moment.payoff and keys[#keys][1] < moment.payoff then
		local last = keys[#keys]
		keys = table.clone(keys)
		table.insert(keys, { moment.payoff, last[2], last[3], last[4], last[5] })
	end
	local x, y, z, yaw = sampleKeys(keys, extra, t)
	return origin * CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(yaw), 0)
end

return MomentPath

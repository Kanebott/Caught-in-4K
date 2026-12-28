-- Turns a finished clip into clicks. Numbers only, so it is easy to test and tune.
local Config = require(script.Parent.Config.Game)

local Scoring = {}

export type Upload = {
	rarity: string,
	framing: number, -- 0..1
	hook: boolean,
	payoff: boolean,
	ageSeconds: number,
	earlierUploaders: number,
	ownRepeat: boolean,
	trending: boolean,
	captionMatches: boolean,
	mashup: boolean?,
	photobombed: boolean?,
}

function Scoring.clicks(upload: Upload): (number, { { label: string, multiplier: number } })
	local s = Config.Score
	local parts = {}
	local total = s.RarityBase[upload.rarity]

	local function apply(label: string, multiplier: number)
		total *= multiplier
		table.insert(parts, { label = label, multiplier = multiplier })
	end

	apply("Framing", 0.25 + 0.75 * math.clamp(upload.framing, 0, 1))
	if upload.hook then
		apply("Hook", s.HookBonus)
	end
	if upload.payoff then
		apply("Payoff", s.PayoffBonus)
	end
	apply("Speed", 1 + s.SpeedBonus * math.clamp(1 - upload.ageSeconds / s.SpeedDecaySeconds, 0, 1))
	if upload.ownRepeat then
		apply("Repost", s.OwnRepeatMultiplier)
	else
		local index = math.min(upload.earlierUploaders + 1, #s.CopyMultipliers)
		if index > 1 then
			apply("Copy", s.CopyMultipliers[index])
		end
	end
	if upload.trending then
		apply("Trending", s.TrendBonus)
	end
	if upload.mashup then
		apply("Mashup", Config.Mashup.ScoreBonus)
	end
	if upload.photobombed then
		apply("Photobombed", 0.85)
	end
	apply(upload.captionMatches and "Caption" or "Wrong caption", upload.captionMatches and s.CaptionMatch or s.CaptionMiss)

	return math.floor(total + 0.5), parts
end

-- A clip of anything that is not a scripted moment.
function Scoring.scene(points: number, repeats: number, ageSeconds: number): (number, { { label: string, multiplier: number } })
	local scene, s = Config.Scene, Config.Score
	local parts = {}
	local total = scene.BaseClicks + points * scene.ClicksPerPoint
	local function apply(label: string, multiplier: number)
		total *= multiplier
		table.insert(parts, { label = label, multiplier = multiplier })
	end
	apply("Speed", 1 + s.SpeedBonus * math.clamp(1 - ageSeconds / s.SpeedDecaySeconds, 0, 1))
	local index = math.min(repeats + 1, #scene.RepeatMultipliers)
	if index > 1 then
		apply("Seen it", scene.RepeatMultipliers[index])
	end
	return math.floor(total + 0.5), parts
end

return Scoring

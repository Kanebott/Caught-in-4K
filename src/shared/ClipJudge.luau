-- Reads a clip's camera samples against the moments that were running. Server only uses it.
local Config = require(script.Parent.Config.Game)
local Moments = require(script.Parent.Config.Moments)
local MomentPath = require(script.Parent.MomentPath)
local Framing = require(script.Parent.Framing)

local ClipJudge = {}

export type Sample = { time: number, camera: CFrame }
export type Instance_ = { uid: number, momentId: string, start: number, origin: CFrame, ending: string }
export type Result = { uid: number, momentId: string, framing: number, hook: boolean, payoff: boolean, framedSeconds: number }

local SHORT, TALL = { 2.5 }, { 2.5, 14, 32, 60 }

local function judgeOne(samples: { Sample }, run: Instance_, isVisible: (Vector3, Vector3) -> boolean, fov: number?): Result?
	local moment = Moments[run.momentId]
	local clipStart = samples[1].time
	local framedCount, qualitySum, hook, payoffCount = 0, 0, false, 0
	for _, sample in samples do
		local t = sample.time - run.start
		if t < 0 or t > moment.duration then
			continue
		end
		local ending = if t >= moment.payoff then run.ending else nil
		local sum, best = 0, 0
		for _, subject in moment.subjects do
			local base = MomentPath.sample(run.momentId, subject, ending, t, run.origin).Position
			-- the big set pieces are tall: a shot of the head counts as much as one of the feet
			local quality = 0
			for _, height in if moment.wild then TALL else SHORT do
				local point = base + Vector3.new(0, height, 0)
				local seen = Framing.pointQuality(sample.camera, point, fov)
				if seen > quality and isVisible(sample.camera.Position, point) then
					quality = seen
				end
			end
			sum += quality
			best = math.max(best, quality)
		end
		if best <= 0 then
			continue
		end
		framedCount += 1
		qualitySum += (best + sum / #moment.subjects) / 2
		if t >= moment.hook and t <= moment.hook + 3 and sample.time - clipStart <= Config.Framing.HookWindow then
			hook = true
		end
		if t >= moment.payoff and t <= moment.payoff + 4 then
			payoffCount += 1
		end
	end
	local framedSeconds = framedCount * Config.Camera.SampleInterval
	if framedSeconds < Config.Framing.MinFramedSeconds then
		return nil
	end
	return {
		uid = run.uid,
		momentId = run.momentId,
		framing = qualitySum / framedCount,
		hook = hook,
		payoff = payoffCount * Config.Camera.SampleInterval >= 1,
		framedSeconds = framedSeconds,
	}
end

-- The clip belongs to whichever moment it shows best.
function ClipJudge.judge(samples: { Sample }, runs: { Instance_ }, isVisible: (Vector3, Vector3) -> boolean, fov: number?): Result?
	if #samples == 0 then
		return nil
	end
	local winner: Result?, winnerWeight = nil, 0
	for _, run in runs do
		local result = judgeOne(samples, run, isVisible, fov)
		if result then
			local weight = result.framing * result.framedSeconds
			if weight > winnerWeight then
				winner, winnerWeight = result, weight
			end
		end
	end
	return winner
end

return ClipJudge

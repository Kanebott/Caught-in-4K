--!strict
-- Turns the joints of an art-thread actor: Animator.play(model, clips, "idle" | "action" | "payoffA" | "payoffB" | ...).
-- Actors have an anchored Root and Motor6Ds named after their joints, so PivotTo and clips work together.
-- Client only. One shared RenderStepped loop, models that left the world drop out by themselves.
local RunService = game:GetService("RunService")

local FADE = 0.2

type Motor = { motor: Motor6D, base: CFrame, now: CFrame, from: CFrame }
type Run = { motors: { [string]: Motor }, clips: any, clip: any, time: number, fade: number, speed: number }

local Animator = {}
local runs: { [Model]: Run } = {}

local function toCFrame(p: { number }): CFrame
	return CFrame.new(p[4] or 0, p[5] or 0, p[6] or 0)
		* CFrame.fromEulerAnglesYXZ(math.rad(p[1]), math.rad(p[2]), math.rad(p[3]))
end

local NONE = { 0, 0, 0 }

-- Baked base = C0 without the rest pose. C0 = base * translation * rotation.
local function collect(model: Model, clips: any): { [string]: Motor }
	local motors = {}
	for _, item in model:GetDescendants() do
		if item:IsA("Motor6D") then
			local rest = toCFrame(clips.Rest[item.Name] or NONE)
			motors[item.Name] = { motor = item, base = item.C0 * rest:Inverse(), now = rest, from = rest }
		end
	end
	return motors
end

local function sample(keys: { { number } }, frame: number): CFrame
	local count = #keys
	if count == 1 then
		return toCFrame(keys[1])
	end
	local index = math.clamp(math.floor(frame) + 1, 1, count - 1)
	return toCFrame(keys[index]):Lerp(toCFrame(keys[index + 1]), math.clamp(frame - index + 1, 0, 1))
end

local function step(dt: number)
	for model, run in runs do
		if not model:IsDescendantOf(workspace) then
			-- not parented yet on the first frames, gone for good after that
			run.fade += dt
			if run.fade > 5 then
				runs[model] = nil
			end
			continue
		end
		local clip = run.clip
		run.time += dt * run.speed
		run.fade += dt
		local t = if clip.Loop then run.time % clip.Length else math.min(run.time, clip.Length)
		local blend = math.min(run.fade / FADE, 1)
		for name, motor in run.motors do
			local keys = clip.Joints[name]
			local goal = if keys then sample(keys, t * clip.Fps) else CFrame.identity
			if blend < 1 then
				goal = motor.from:Lerp(goal, blend)
			end
			if goal ~= motor.now then
				motor.now = goal
				motor.motor.C0 = motor.base * goal
			end
		end
	end
end

local connection: RBXScriptConnection? = nil

function Animator.play(model: Model, clips: any, clipName: string, speed: number?)
	local clip = clips.Clips[clipName]
	if not clip then
		return
	end
	local run = runs[model]
	if not run then
		run = { motors = collect(model, clips), clips = clips, clip = clip, time = 0, fade = 0, speed = 1 }
		runs[model] = run
	end
	for _, motor in run.motors do
		motor.from = motor.now
	end
	run.clip, run.time, run.fade, run.speed = clip, 0, 0, speed or 1
	if not connection then
		connection = RunService.RenderStepped:Connect(step)
	end
end

function Animator.stop(model: Model)
	runs[model] = nil
end

return Animator

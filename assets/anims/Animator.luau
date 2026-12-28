--!nocheck
--[[
Turns the joints of an art-thread actor: Animator.play(model, clips, "idle" | "action" | "payoffA" | "payoffB" | "Walk" | ...).
Actors have an anchored Root and Motor6Ds named after their joints, so PivotTo and clips work together.

<Name>Clips.luau = { Rest, Clips } with its own clips, and for people { Use = { idle = "Wave", ... }, Scale, Move = true }
which borrows from Shared.luau. With Move the model also walks, runs or flails by itself as soon as it is moved around.
Client only. One shared RenderStepped loop. Far models update less often, models that left the world drop out by themselves.
]]
local RunService = game:GetService("RunService")
local Shared = require(script.Parent.Shared)

local FADE = 0.2
local NONE = { 0, 0, 0 }
local WALK, RUN, AIR = 1.2, 9, 3.5 -- studs per second

local Animator = {}
local runs = {}

local function toCFrame(p, scale: number): CFrame
	return CFrame.new((p[4] or 0) * scale, (p[5] or 0) * scale, (p[6] or 0) * scale)
		* CFrame.fromEulerAnglesYXZ(math.rad(p[1]), math.rad(p[2]), math.rad(p[3]))
end

-- somebody else plays the part (Casts.luau): the clips stay those of the part, but the joints start from the rest pose of the stand-in
local function restOf(model: Model, clips)
	local stand = model:GetAttribute("CastModel")
	if type(stand) ~= "string" then
		return clips.Rest
	end
	local module = script.Parent:FindFirstChild(stand .. "Clips")
	local ok, own = false, nil
	if module and module:IsA("ModuleScript") then
		ok, own = pcall(require, module)
	end
	return if ok and own then own.Rest else {}
end

-- Baked base = C0 without the rest pose. C0 = base * translation * rotation.
local function collect(model: Model, clips)
	local pose = restOf(model, clips)
	local motors = {}
	for _, item in model:GetDescendants() do
		if item:IsA("Motor6D") then
			local rest = toCFrame(pose[item.Name] or NONE, 1)
			motors[item.Name] = { motor = item, base = item.C0 * rest:Inverse(), now = rest, from = rest }
		end
	end
	return motors
end

local function sample(keys, frame: number, scale: number): CFrame
	local count = #keys
	if count == 1 then
		return toCFrame(keys[1], scale)
	end
	local index = math.clamp(math.floor(frame) + 1, 1, count - 1)
	return toCFrame(keys[index], scale):Lerp(toCFrame(keys[index + 1], scale), math.clamp(frame - index + 1, 0, 1))
end

-- own clip first, then the shared one it points to, then the shared one of that name
local function find(clips, name: string)
	local own = clips.Clips[name]
	if own then
		return own, 1
	end
	return Shared.Clips[clips.Use and clips.Use[name] or name], clips.Scale or 1
end

local function switch(run, clip, scale: number)
	if run.clip == clip then
		return
	end
	for _, motor in run.motors do
		motor.from = motor.now
	end
	run.clip, run.scale, run.time, run.fade = clip, scale, 0, 0
end

-- feet follow the path: walking, running and falling are read from how the model really moves
local function gait(run, position: Vector3, dt: number)
	local last = run.position
	run.position = position
	if not last or dt <= 0 then
		run.mark, run.markTime, run.ground = position, 0, 0
		return nil, 1
	end
	run.markTime += dt
	if run.markTime >= 0.3 then
		local flat = (position - run.mark) * Vector3.new(1, 0, 1)
		run.ground = flat.Magnitude / run.markTime
		run.mark, run.markTime = position, 0
	end
	local rise = math.abs(position.Y - last.Y) / dt
	run.air = if rise > AIR and rise < 200 then 0.15 else math.max((run.air or 0) - dt, 0)
	if run.air > 0 then
		return "Air", 1
	elseif run.ground > RUN and run.ground < 200 then
		return "Run", math.clamp(run.ground / 16, 0.8, 1.5)
	elseif run.ground > WALK and run.ground < 200 then
		return "Walk", math.clamp(run.ground / 6, 0.6, 1.7)
	end
	return nil, 1
end

local frame = 0
local function step(dt: number)
	frame += 1
	local camera = workspace.CurrentCamera
	local eye = camera and camera.CFrame.Position or Vector3.zero
	for model, run in runs do
		if not model:IsDescendantOf(workspace) then
			-- not parented yet on the first frames, gone for good after that
			run.lost += dt
			if run.lost > 5 then
				runs[model] = nil
			end
			continue
		end
		run.lost = 0
		run.pending += dt
		local position = model:GetPivot().Position
		local distance = (position - eye).Magnitude
		local every = if distance < 90 then 1 elseif distance < 180 then 2 else 5
		if (frame + run.slot) % every ~= 0 then
			continue
		end
		local delta = run.pending
		run.pending = 0

		local rate = 1
		if run.clips.Move then
			local name
			name, rate = gait(run, position, delta)
			if name then
				switch(run, Shared.Clips[name], run.clips.Scale or 1)
			else
				switch(run, run.pose, run.poseScale)
			end
		end
		local clip = run.clip
		run.time += delta * run.speed * rate
		run.fade += delta
		local t = if clip.Loop then run.time % clip.Length else math.min(run.time, clip.Length)
		local blend = math.min(run.fade / FADE, 1)
		for name, motor in run.motors do
			local keys = clip.Joints[name]
			local goal = if keys then sample(keys, t * clip.Fps, run.scale) else CFrame.identity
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
local slots = 0

function Animator.play(model: Model, clips, clipName: string, speed: number?)
	local clip, scale = find(clips, clipName)
	if not clip then
		return
	end
	local run = runs[model]
	if not run then
		slots += 1
		run = { motors = collect(model, clips), clips = clips, slot = slots, pending = 0, lost = 0, time = 0, fade = 0 }
		runs[model] = run
	end
	run.pose, run.poseScale, run.speed = clip, scale, speed or 1
	run.clip = nil
	switch(run, clip, scale)
	if not connection then
		connection = RunService.RenderStepped:Connect(step)
	end
end

function Animator.stop(model: Model)
	runs[model] = nil
end

return Animator

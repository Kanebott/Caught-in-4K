-- Draws active moments from the shared timeline, with a floating "!" so players can find them.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Ambience = require(ReplicatedStorage.Shared.Config.Ambience)
local MomentPath = require(ReplicatedStorage.Shared.MomentPath)
local ActorModels = require(script.Parent.ActorModels)
local Animations = require(script.Parent.Animations)
local Kit = require(script.Parent.Parent.UI.Kit)
local Vfx = require(script.Parent.Vfx)

local MomentRenderer = {}
MomentRenderer.active = {} :: { [Instance]: any }
MomentRenderer.hidden = false

local function marker(origin: CFrame): (BasePart, TextLabel)
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.Transparency = 1
	part.Size = Vector3.one
	part.Position = origin.Position + Vector3.new(0, 11, 0)
	local billboard = Instance.new("BillboardGui")
	billboard.Size = UDim2.fromOffset(220, 56)
	billboard.AlwaysOnTop = true
	billboard.MaxDistance = 800
	billboard.Parent = part
	local label = Kit.label(billboard, "❗", { TextSize = 16, TextColor3 = Kit.Gold })
	part.Parent = workspace
	return part, label
end

local function add(node: Instance)
	local momentId = node:GetAttribute("MomentId")
	local moment = Moments[momentId]
	if not moment then
		return
	end
	local run = {
		node = node,
		momentId = momentId,
		start = node:GetAttribute("Start"),
		origin = node:GetAttribute("Origin"),
		actors = {},
		played = {} :: { [number]: boolean },
		phase = "",
	}
	run.marker, run.label = marker(run.origin)
	MomentRenderer.active[node] = run
	Vfx("VFX_MomentAlert", run.marker.Position)
end

local function remove(node: Instance)
	local run = MomentRenderer.active[node]
	if not run then
		return
	end
	MomentRenderer.active[node] = nil
	for _, model in run.actors do
		model:Destroy()
	end
	run.marker:Destroy()
end

local effectTable: any
local function momentEffects(): any
	if not effectTable then
		local folder = ReplicatedStorage:FindFirstChild("Assets") and ReplicatedStorage.Assets:FindFirstChild("VFX")
		local module = folder and folder:FindFirstChild("MomentEffects")
		effectTable = if module and module:IsA("ModuleScript") then (require(module) :: any) else {}
	end
	return effectTable
end

-- actors exist only for moments close enough to see, which keeps phones smooth
local DRAW_DISTANCE = 350

local function setDrawn(run, drawn: boolean)
	if drawn == (next(run.actors) ~= nil) then
		return
	end
	local moment = Moments[run.momentId]
	if drawn then
		for name in moment.actors do
			local model = ActorModels.create(name, moment.looks and moment.looks[name], run.momentId, run.node:GetAttribute("Cast"))
			ActorModels.dress(model, run.node:GetAttribute("Variant"), run.start + #name * 17)
			model.Parent = workspace
			run.actors[name] = model
		end
		run.phase = ""
	else
		for _, model in run.actors do
			model:Destroy()
		end
		table.clear(run.actors)
	end
end

-- the ground jumps when something heavy lands nearby
local shakeUntil, shakeSize = 0, 0
local function quake(at: Vector3, size: number, seconds: number?)
	local near = 1 - math.clamp((workspace.CurrentCamera.CFrame.Position - at).Magnitude / 220, 0, 1)
	if near > 0 then
		shakeUntil, shakeSize = os.clock() + (seconds or 0.5), math.max(size * near, if os.clock() < shakeUntil then shakeSize else 0)
	end
end

local function rumble()
	local character = Players.LocalPlayer.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not humanoid then
		return
	end
	local left = math.clamp((shakeUntil - os.clock()) * 2, 0, 1)
	humanoid.CameraOffset = if left > 0
		then Vector3.new(math.noise(os.clock() * 30, 0), math.noise(0, os.clock() * 30), 0) * shakeSize * left * 2
		else Vector3.zero
end

-- the timed bangs of the big set pieces, once each: effects rows { t, name, x, y, z, scale },
-- shake rows { t, strength, seconds }, both for the moment and for the ending that happens
local function playEffects(run: any, moment: any, t: number, ending: string?)
	local lists = { moment, ending and moment.endings[ending] }
	for _, source in lists do
		for _, row in source.effects or {} do
			if not run.played[row] and t >= row[1] then
				run.played[row] = true
				if t - row[1] < 1 then -- not the ones that happened before you got here
					Vfx(row[2], run.origin:PointToWorldSpace(Vector3.new(row[3], row[4], row[5])), row[6])
				end
			end
		end
		for _, row in source.shake or {} do
			if not run.played[row] and t >= row[1] then
				run.played[row] = true
				if t - row[1] < 1 then
					quake(run.origin.Position, row[2], row[3])
				end
			end
		end
	end
end

local function update()
	local now = workspace:GetServerTimeNow()
	local character = Players.LocalPlayer.Character
	local rootPart = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	for _, run in MomentRenderer.active do
		local moment = Moments[run.momentId]
		local t = now - run.start
		local ending = run.node:GetAttribute("Ending")
		local eye = workspace.CurrentCamera.CFrame.Position
		local far = moment.view or (if moment.wild then DRAW_DISTANCE * 2 else DRAW_DISTANCE)
		setDrawn(run, (eye - run.origin.Position).Magnitude < far and not MomentRenderer.hidden)
		if next(run.actors) then
			playEffects(run, moment, t, ending)
		end
		run.marker.Parent = if MomentRenderer.hidden then nil else workspace
		for name, model in run.actors do
			local cf = MomentPath.sample(run.momentId, name, ending, t, run.origin)
			-- waiting under the ground: not drawn at all
			local hidden = cf.Position.Y - run.origin.Position.Y < -40
			local parent = if hidden then nil else workspace
			if model.Parent ~= parent then
				model.Parent = parent
				if parent then
					Animations.play(model, if run.phase == "" then "idle" else run.phase)
				end
			end
			model:PivotTo(cf)
		end
		local phase = if t < moment.hook then "idle" elseif t < moment.payoff or not ending then "action" else "payoff" .. ending
		if phase ~= run.phase then
			run.phase = phase
			for _, model in run.actors do
				Animations.play(model, phase)
			end
			if phase ~= "idle" then
				Vfx("VFX_Payoff", run.origin.Position + Vector3.new(0, 3, 0))
				local effects = ending and momentEffects()[run.momentId]
				if effects and phase == "payoff" .. ending then
					Vfx(effects[ending], run.origin.Position + Vector3.new(0, 3, 0))
				end
			end
		end
		local distance = rootPart and math.floor((rootPart.Position - run.origin.Position).Magnitude) or 0
		local headline = if t < moment.hook
			then "❗ " .. moment.warning
			elseif t < moment.payoff then "🎬 HAPPENING NOW"
			else "✨ " .. moment.title
		local variant = run.node:GetAttribute("Variant")
		if variant == "Rainbow" then
			headline = "🌈 RAINBOW x5 " .. headline
			run.label.TextColor3 = Color3.fromHSV(os.clock() % 1, 0.6, 1)
		elseif variant == "Golden" then
			headline = "✨ GOLDEN x2 " .. headline
		end
		run.label.Text = headline .. "\n" .. distance .. " studs"
	end
end

-- a gold outline on what is worth filming, for the closest moment only
local function spotlight()
	local eye = workspace.CurrentCamera.CFrame.Position
	local best, bestDistance = nil, 130
	for _, run in MomentRenderer.active do
		local distance = (run.origin.Position - eye).Magnitude
		if next(run.actors) and distance < bestDistance then
			best, bestDistance = run, distance
		end
	end
	for _, run in MomentRenderer.active do
		for name, model in run.actors do
			local wanted = run == best and table.find(Moments[run.momentId].subjects, name) ~= nil
			local glow = model:FindFirstChild("Spotlight")
			if wanted and not glow then
				local highlight = Instance.new("Highlight")
				highlight.Name = "Spotlight"
				highlight.FillTransparency = 1
				highlight.OutlineColor = Ambience.Accent
				highlight.DepthMode = Enum.HighlightDepthMode.Occluded
				highlight.Parent = model
			elseif not wanted and glow then
				glow:Destroy()
			end
		end
	end
end

function MomentRenderer.start()
	task.spawn(function()
		while true do
			task.wait(0.5)
			spotlight()
		end
	end)
	local folder = ReplicatedStorage:WaitForChild("ActiveMoments")
	folder.ChildAdded:Connect(add)
	folder.ChildRemoved:Connect(remove)
	for _, node in folder:GetChildren() do
		add(node)
	end
	RunService.RenderStepped:Connect(function()
		update()
		rumble()
	end)
end

return MomentRenderer

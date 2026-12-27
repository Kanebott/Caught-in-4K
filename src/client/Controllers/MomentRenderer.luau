-- Draws active moments from the shared timeline, with a floating "!" so players can find them.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Ambience = require(ReplicatedStorage.Shared.Config.Ambience)
local MomentPath = require(ReplicatedStorage.Shared.MomentPath)
local ActorModels = require(script.Parent.ActorModels)
local Animations = require(script.Parent.Animations)
local Studs = require(script.Parent.Parent.UI.Studs)
local Vfx = require(script.Parent.Vfx)
local sound = require(script.Parent.Sound)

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
	billboard.MaxDistance = 500
	billboard.Parent = part
	local label = Studs.label(billboard, "❗", { TextSize = 16, TextColor3 = Studs.Gold })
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
		phase = "",
	}
	run.marker, run.label = marker(run.origin)
	MomentRenderer.active[node] = run
	sound("MomentAlert")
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
			local model = ActorModels.create(name, moment.looks and moment.looks[name], run.momentId)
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

local function update()
	local now = workspace:GetServerTimeNow()
	local character = Players.LocalPlayer.Character
	local rootPart = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	for _, run in MomentRenderer.active do
		local moment = Moments[run.momentId]
		local t = now - run.start
		local ending = run.node:GetAttribute("Ending")
		local eye = workspace.CurrentCamera.CFrame.Position
		setDrawn(run, (eye - run.origin.Position).Magnitude < DRAW_DISTANCE and not MomentRenderer.hidden)
		run.marker.Parent = if MomentRenderer.hidden then nil else workspace
		for name, model in run.actors do
			model:PivotTo(MomentPath.sample(run.momentId, name, ending, t, run.origin))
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
	RunService.RenderStepped:Connect(update)
end

return MomentRenderer

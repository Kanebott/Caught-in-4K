-- A clip is positions and times, not video: rebuild the actors and fly the camera along the path.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local MomentPath = require(ReplicatedStorage.Shared.MomentPath)
local ActorModels = require(script.Parent.ActorModels)
local MomentRenderer = require(script.Parent.MomentRenderer)
local Kit = require(script.Parent.Parent.UI.Kit)
local Hud = require(script.Parent.Hud)

local Replay = {}
local stopCurrent: (() -> ())?

-- `embedded` leaves out the close button and stamp; returns a function that ends the replay
function Replay.play(clip: any, embedded: boolean?): (() -> ())?
	if stopCurrent then
		stopCurrent()
	end
	-- clips of anything else replay the camera over the live town
	local moment = clip.momentId and Moments[clip.momentId]
	if (clip.momentId and not moment) or #clip.path < 2 then
		return nil
	end
	local o = clip.origin
	local origin = CFrame.new(o[1], o[2], o[3]) * CFrame.Angles(0, o[4], 0)
	local frames = {}
	for _, f in clip.path do
		table.insert(frames, { t = f[1], cf = CFrame.new(f[2], f[3], f[4]) * CFrame.fromOrientation(f[5], f[6], 0) })
	end

	local player = Players.LocalPlayer
	local camera = workspace.CurrentCamera
	local previousFov = camera.FieldOfView
	MomentRenderer.hidden = true
	local actors = {}
	local connection: RBXScriptConnection?
	local closeRoot: Frame?
	-- a clip squeezed through public Wi-Fi looks it: soft, grainy and jerky
	local blur: BlurEffect?
	local stamp: TextLabel?
	if clip.quality then
		local effect = Instance.new("BlurEffect")
		effect.Size = 7
		effect.Parent = camera
		blur = effect
		stamp = not embedded and Kit.label(Hud.gui(), `📶 {clip.quality}`, {
			Size = UDim2.fromOffset(120, 30), Position = UDim2.new(0, 16, 1, -46), TextSize = 22,
		})
	end

	local function stop()
		stopCurrent = nil
		if connection then
			connection:Disconnect()
		end
		for _, model in actors do
			model:Destroy()
		end
		if closeRoot then
			closeRoot:Destroy()
		end
		if blur then
			blur:Destroy()
		end
		if stamp then
			stamp:Destroy()
		end
		camera.CameraType = Enum.CameraType.Custom
		camera.FieldOfView = previousFov
		MomentRenderer.hidden = false
	end
	stopCurrent = stop

	if not embedded then
		local _, root = Kit.button(Hud.gui(), {
			text = `⏹ Close replay · {clip.clicks} clicks`, color = "red", size = UDim2.fromOffset(260, 52),
			anchorPoint = Vector2.new(0.5, 1), position = UDim2.new(0.5, 0, 1, -130), onClick = stop,
		})
		closeRoot = root
	end

	-- the room is far from the city, so ask for that area before showing it
	task.spawn(function()
		pcall(player.RequestStreamAroundAsync, player, origin.Position, 3)
	end)
	for name in moment and moment.actors or {} do
		local model = ActorModels.create(name, moment.looks and moment.looks[name], clip.momentId, clip.cast)
		ActorModels.dress(model, clip.variant, clip.at or 1)
		model.Parent = workspace
		actors[name] = model
	end

	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = clip.fov or 50
	local t = frames[1].t
	local index, shownAt = 1, -1
	connection = RunService.RenderStepped:Connect(function(delta)
		t += delta
		while frames[index + 1] and frames[index + 1].t < t do
			index += 1
		end
		if clip.quality then -- eight pictures a second
			if math.abs(t - shownAt) < 0.125 then
				return
			end
			shownAt = t
		end
		local a, b = frames[index], frames[index + 1]
		if not b then
			t, index = frames[1].t, 1 -- loop
			return
		end
		camera.CFrame = a.cf:Lerp(b.cf, math.clamp((t - a.t) / math.max(b.t - a.t, 0.01), 0, 1))
		if not moment then
			return
		end
		local ending = if t >= moment.payoff then clip.ending else nil
		for name, model in actors do
			model:PivotTo(MomentPath.sample(clip.momentId, name, ending, t, origin))
		end
	end)
	return stop
end

return Replay

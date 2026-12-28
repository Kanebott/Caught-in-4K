-- The phone camera: first-person viewfinder with the scoring frame, record button and sampling.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config.Game)
local Net = require(ReplicatedStorage.Shared.Net)
local Kit = require(script.Parent.Parent.UI.Kit)
local Window = require(script.Parent.Parent.UI.Window)
local Phone = require(script.Parent.Phone)
local State = require(script.Parent.State)
local Hud = require(script.Parent.Hud)
local Vfx = require(script.Parent.Vfx)
local Drone = require(script.Parent.Drone)
local sound = require(script.Parent.Sound)

local CameraController = {}
local player = Players.LocalPlayer
local saved: { min: number, max: number, fov: number }?

local overlay: Frame
local recordFace: TextButton
local recordRoot: Frame
local recordText: TextLabel
local closeRoot: Frame

local function setViewfinder(on: boolean)
	if on == State.viewfinder then
		return
	end
	local camera = workspace.CurrentCamera
	State.viewfinder = on
	if on then
		saved = { min = player.CameraMinZoomDistance, max = player.CameraMaxZoomDistance, fov = camera.FieldOfView }
		player.CameraMaxZoomDistance = 0.5
		player.CameraMinZoomDistance = 0.5
		camera.FieldOfView = State.fov
	elseif saved then
		if State.recording then
			Net.get("SetRecording"):FireServer(false)
		end
		player.CameraMaxZoomDistance = saved.max
		player.CameraMinZoomDistance = math.max(saved.min, 8)
		camera.FieldOfView = saved.fov
		task.delay(0.1, function()
			if not State.viewfinder then
				player.CameraMinZoomDistance = (saved :: any).min
			end
		end)
	end
	Drone.setFlying(on and player:GetAttribute("Drone") ~= nil)
	overlay.Visible = on
	recordRoot.Visible = on
	closeRoot.Visible = on
	State.fire()
end

local function toggleRecord()
	if not State.viewfinder then
		return
	end
	local on = not State.recording
	Net.get("SetRecording"):FireServer(on)
	if on then
		sound("RecordStart")
		sound("Shutter")
		local camera = workspace.CurrentCamera
		Vfx("VFX_CameraFlash", (camera.CFrame * CFrame.new(0, 0, -6)).Position)
	end
end

local function buildUi()
	local gui = Hud.gui()
	overlay = Kit.make("Frame", {
		Name = "Viewfinder", BackgroundTransparency = 1, Visible = false,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(Config.Camera.FrameHeight, Config.Camera.FrameHeight),
	}, gui)
	Kit.make("UIAspectRatioConstraint", {
		AspectRatio = Config.Camera.FrameAspect, DominantAxis = Enum.DominantAxis.Height,
		AspectType = Enum.AspectType.FitWithinMaxSize,
	}, overlay)
	Kit.make("UIStroke", { Thickness = 3, Color = Color3.new(1, 1, 1), Transparency = 0.2 }, overlay)
	local rec = Kit.label(overlay, "", {
		Size = UDim2.fromOffset(120, 30), Position = UDim2.fromOffset(8, 8), TextSize = 20,
		TextXAlignment = Enum.TextXAlignment.Left,
	})

	local cameraHolder = Hud.holder(UDim2.fromOffset(190, 76), UDim2.new(1, -16, 0.5, -90), Vector2.new(1, 0.5))
	local recordHolder = Hud.holder(UDim2.fromOffset(190, 86), UDim2.new(1, -16, 0.5, 0), Vector2.new(1, 0.5))
	local _, close = Kit.button(cameraHolder, {
		text = "✖ Close camera (Q)", color = "gold", textSize = 23, size = UDim2.fromScale(1, 1),
		onClick = function()
			setViewfinder(false)
		end,
	})
	closeRoot = close
	closeRoot.Visible = false
	recordFace, recordRoot, recordText = Kit.button(recordHolder, {
		text = "⏺ RECORD (R)", color = "red", textSize = 23, size = UDim2.fromScale(1, 1),
		onClick = toggleRecord,
	})
	recordRoot.Visible = false

	local startedAt = 0
	State.changed:Connect(function()
		if State.recording and startedAt == 0 then
			startedAt = os.clock()
		elseif not State.recording then
			startedAt = 0
			rec.Text = ""
		end
		recordText.Text = if State.recording then "⏹ STOP (R)" else "⏺ RECORD (R)"
		Kit.recolor(recordFace, if State.recording then "grey" else "red")
	end)
	RunService.RenderStepped:Connect(function()
		if startedAt > 0 then
			rec.Text = string.format("🔴 %.1f s", os.clock() - startedAt)
		end
	end)
end

CameraController.setViewfinder = setViewfinder

function CameraController.toggle()
	if not State.viewfinder then
		Window.close()
		Phone.close()
	end
	setViewfinder(not State.viewfinder)
end

function CameraController.start()
	buildUi()
	-- Q whips the camera out and puts it away again
	ContextActionService:BindAction("ToggleCamera", function(_, inputState)
		if inputState == Enum.UserInputState.Begin then
			CameraController.toggle()
			return Enum.ContextActionResult.Sink
		end
		return Enum.ContextActionResult.Pass
	end, false, Enum.KeyCode.Q, Enum.KeyCode.DPadUp)
	ContextActionService:BindAction("ToggleRecord", function(_, inputState)
		if inputState == Enum.UserInputState.Begin then
			toggleRecord()
			return Enum.ContextActionResult.Sink
		end
		return Enum.ContextActionResult.Pass
	end, false, Enum.KeyCode.R, Enum.KeyCode.ButtonR2)

	local elapsed = 0
	RunService.Heartbeat:Connect(function(delta)
		if not State.recording then
			elapsed = 0
			return
		end
		elapsed += delta
		if elapsed >= Config.Camera.SampleInterval then
			elapsed -= Config.Camera.SampleInterval
			Net.get("CameraSample"):FireServer(workspace.CurrentCamera.CFrame, workspace:GetServerTimeNow())
		end
	end)
	State.changed:Connect(function()
		if State.viewfinder then
			workspace.CurrentCamera.FieldOfView = State.fov
		end
	end)
	player.CharacterRemoving:Connect(function()
		setViewfinder(false)
	end)
end

return CameraController

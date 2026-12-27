-- Opens at the Wi-Fi spot: pick a preset caption, upload, see the click breakdown.
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Net = require(ReplicatedStorage.Shared.Net)
local Studs = require(script.Parent.Parent.UI.Studs)
local State = require(script.Parent.State)
local Hud = require(script.Parent.Hud)
local Vfx = require(script.Parent.Vfx)
local sound = require(script.Parent.Sound)

local UploadPanel = {}
local body: Frame
local root: Frame

local function clear()
	for _, child in body:GetChildren() do
		child:Destroy()
	end
end

local function closeButton(text: string)
	Studs.button(body, {
		text = text, color = "grey", size = UDim2.new(1, 0, 0, 44),
		anchorPoint = Vector2.new(0, 1), position = UDim2.fromScale(0, 1),
		onClick = function()
			root.Visible = false
		end,
	})
end

local function showCaptions()
	clear()
	local clip = State.clips[#State.clips]
	if not clip then
		root.Visible = false
		Hud.toast("No clip yet. Film a ❗ first.")
		return
	end
	local moment = Moments[clip.momentId]
	Studs.label(body, "🎞️ " .. moment.title .. "\nPick the caption:", { Size = UDim2.new(1, 0, 0, 56), TextSize = 20 })
	local others = {}
	for _, entry in Moments do
		if entry.caption ~= moment.caption then
			table.insert(others, entry.caption)
		end
	end
	local random = Random.new()
	random:Shuffle(others)
	local options = { moment.caption, others[1], others[2] }
	random:Shuffle(options)
	for index, caption in options do
		Studs.button(body, {
			text = caption, color = "purple", size = UDim2.new(1, 0, 0, 48),
			position = UDim2.fromOffset(0, 62 + (index - 1) * 54),
			onClick = function()
				root.Visible = false
				Net.get("Upload"):FireServer(clip.id, caption)
			end,
		})
	end
	closeButton("Close")
	root.Visible = true
end

local function showResult(result)
	clear()
	Studs.label(body, `🚀 {result.clicks} CLICKS`, { Size = UDim2.new(1, 0, 0, 44), TextSize = 32, TextColor3 = Studs.Gold })
	local lines = {}
	for _, part in result.parts do
		table.insert(lines, string.format("%s  x%.2f", part.label, part.multiplier))
	end
	Studs.label(body, table.concat(lines, "\n"), {
		Size = UDim2.new(1, 0, 1, -130), Position = UDim2.fromOffset(0, 48), TextSize = 17, TextColor3 = Studs.Dim,
	})
	Studs.label(body, `+{result.cash} 💵   +{result.followers} 👥`, {
		Size = UDim2.new(1, 0, 0, 28), Position = UDim2.new(0, 0, 1, -80), TextSize = 20, TextColor3 = Studs.Green,
	})
	closeButton("Film more!")
	root.Visible = true
end

-- the character celebrates; which move depends on the victory poses owned
local function victory(pose: string)
	local character = game:GetService("Players").LocalPlayer.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local rootPart = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not humanoid or not rootPart or humanoid.SeatPart then
		return
	end
	humanoid:ChangeState(Enum.HumanoidStateType.Jumping)
	if pose == "spin" then
		rootPart.AssemblyAngularVelocity = Vector3.new(0, 25, 0)
	elseif pose == "backflip" then
		rootPart.AssemblyAngularVelocity = rootPart.CFrame.RightVector * 12
	end
end

function UploadPanel.start()
	local gui = Hud.gui()
	body, root = Studs.panel(gui, {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(360, 300), Visible = false, ZIndex = 10,
	})
	Studs.make("UIScale", {
		Scale = math.min(1, workspace.CurrentCamera.ViewportSize.Y / 420),
	}, root)

	ProximityPromptService.PromptTriggered:Connect(function(prompt)
		if prompt.Name == "UploadPrompt" then
			showCaptions()
		end
	end)
	Net.get("Notice").OnClientEvent:Connect(function(kind, payload)
		if kind == "uploaded" then
			sound("UploadSuccess")
			local character = game:GetService("Players").LocalPlayer.Character
			if character then
				Vfx("VFX_UploadSuccess", character:GetPivot().Position)
			end
			showResult(payload)
			victory(payload.pose)
		end
	end)
end

return UploadPanel

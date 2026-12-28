-- Opens at the Newsroom, your PC or a free Wi-Fi spot: pick a preset caption, upload, see the click breakdown.
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Net = require(ReplicatedStorage.Shared.Net)
local Kit = require(script.Parent.Parent.UI.Kit)
local State = require(script.Parent.State)
local Window = require(script.Parent.Parent.UI.Window)
local Hud = require(script.Parent.Hud)
local Vfx = require(script.Parent.Vfx)

local UploadPanel = {}

-- for clips of anything that is not a scripted moment; the server rates the picture, not the words
local FREE_CAPTIONS = {
	"POV: my city", "You had to be there", "No context needed", "Wait for it...", "Main character energy",
	"Caught in 4K", "Only in this town", "I was NOT ready",
}

local function open(title: string, icon: string): Frame
	Window.open(title, icon, "blue")
	Hud.setVisible(false)
	return Window.clear()
end

local function showCaptions(quality: string?)
	local clip = State.clips[#State.clips]
	if not clip then
		Hud.toast("No clip yet. Film something first.")
		return
	end
	local body = open("Upload", "🚀")
	local moment = clip.momentId and Moments[clip.momentId]
	local warning = if quality then `\n⚠️ Public Wi-Fi: sent in {quality}, pays 40% less` else ""
	Kit.label(body, `{clip.rating}  {clip.title}\nPick the caption:{warning}`, {
		Size = UDim2.new(1, 0, 0, 78), TextSize = if quality then 19 else 24,
	})
	local random = Random.new()
	local options
	if moment then
		local others = {}
		for _, entry in Moments do
			if entry.caption ~= moment.caption then
				table.insert(others, entry.caption)
			end
		end
		random:Shuffle(others)
		options = { moment.caption, others[1], others[2] }
	else
		local all = table.clone(FREE_CAPTIONS)
		random:Shuffle(all)
		options = { all[1], all[2], all[3] }
	end
	random:Shuffle(options)
	for index, caption in options do
		Kit.button(body, {
			text = caption, color = "purple", textSize = 22, size = UDim2.new(1, -20, 0, 62),
			position = UDim2.new(0, 10, 0, 80 + (index - 1) * 72),
			onClick = function()
				Window.close()
				Net.get("Upload"):FireServer(clip.id, caption)
			end,
		})
	end
	Kit.button(body, {
		text = `🗑️ Delete this clip ({#State.clips} on the card)`, color = "red", textSize = 18,
		size = UDim2.new(0.6, 0, 0, 46), position = UDim2.new(0.2, 0, 0, 300),
		onClick = function()
			Window.close()
			Net.get("Action"):FireServer("discardClip", clip.id)
		end,
	})
end

local function showResult(result)
	local body = open(result.rating, "🚀")
	Kit.label(body, `{result.clicks} CLICKS`, { Size = UDim2.new(1, 0, 0, 56), TextSize = 46, TextColor3 = Kit.Gold })
	Kit.label(body, `{result.title} · {result.quality or "4K"}`, { Size = UDim2.new(1, 0, 0, 28), Position = UDim2.fromOffset(0, 56), TextSize = 20 })
	local lines = {}
	for _, part in result.parts do
		table.insert(lines, string.format("%s  x%.2f", part.label, part.multiplier))
	end
	Kit.label(body, table.concat(lines, "\n"), {
		Size = UDim2.new(1, 0, 1, -218), Position = UDim2.fromOffset(0, 90), TextSize = 18, TextColor3 = Kit.Dim,
	})
	Kit.label(body, `+{result.followers} 👥    +{result.likes} ❤️    +{result.cash} 🖱️`, {
		Size = UDim2.new(1, 0, 0, 40), Position = UDim2.new(0, 0, 1, -118), TextSize = 30, TextColor3 = Kit.Green,
	})
	Kit.button(body, {
		text = "Film more!", color = "green", textSize = 26, size = UDim2.new(0.6, 0, 0, 62),
		anchorPoint = Vector2.new(0.5, 1), position = UDim2.fromScale(0.5, 1),
		onClick = Window.close,
	})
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
	-- turn only: tipping the body over can leave the character stumbling
	if pose == "spin" then
		rootPart.AssemblyAngularVelocity = Vector3.new(0, 25, 0)
	elseif pose == "backflip" then
		rootPart.AssemblyAngularVelocity = Vector3.new(0, 40, 0)
	end
end

function UploadPanel.start()
	ProximityPromptService.PromptTriggered:Connect(function(prompt)
		if prompt.Name == "UploadPrompt" then
			showCaptions(prompt:GetAttribute("Quality"))
		end
	end)
	Net.get("Notice").OnClientEvent:Connect(function(kind, payload)
		if kind == "uploaded" then
			local character = game:GetService("Players").LocalPlayer.Character
			if character then
				Vfx("VFX_UploadSuccess", character:GetPivot().Position)
				Vfx("CashBurst", character:GetPivot().Position)
			end
			showResult(payload)
			victory(payload.pose)
		end
	end)
end

return UploadPanel

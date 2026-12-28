-- Townspeople and banana peels: the server says where to, the client walks them there.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local ActorModels = require(script.Parent.ActorModels)
local Animations = require(script.Parent.Animations)

local NpcRenderer = {}

local DRAW_DISTANCE = 220
local BUBBLES = {
	sit = "😌", chat = "💬", snack = "🌭", feedPigeons = "🍞", chasePigeons = "😆", jog = "💨", busk = "🎸",
	watch = "👀", cheer = "👏", selfie = "🤳", sweep = "🧹", walkDog = "🐕", slip = "", laugh = "😂",
	flee = "😱", grumpy = "😠", pose = "✌️",
}
local ANIMS = { wander = "Walk", jog = "Run", flee = "Run", chasePigeons = "Run", cheer = "Cheer", busk = "Dance", grumpy = "Angry", sit = "Sit", pose = "Wave", selfie = "Film" }

local shirts = {
	Color3.fromRGB(240, 120, 90), Color3.fromRGB(90, 170, 240), Color3.fromRGB(120, 200, 110),
	Color3.fromRGB(245, 200, 70), Color3.fromRGB(180, 120, 230),
}

local live: { [Instance]: any } = {}

local function add(node: Instance)
	live[node] = { index = tonumber(string.match(node.Name, "%d+")) or 1 }
end

local function draw(node: Instance, npc: any)
	local shirt = shirts[npc.index % #shirts + 1]
	local role = node:GetAttribute("Role")
	local look = { "person", shirt.R * 255, shirt.G * 255, shirt.B * 255, if role == "Kid" then 0.65 else 1 }
	local person = node:GetAttribute("Look")
	npc.model = ActorModels.create(person or "Npc_" .. role, look)
	if person and role == "Kid" then
		npc.model:ScaleTo(0.7)
	end
	local billboard = Instance.new("BillboardGui")
	billboard.Size = UDim2.fromOffset(36, 36)
	billboard.StudsOffsetWorldSpace = Vector3.new(0, 7, 0)
	billboard.MaxDistance = 90
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.TextScaled = true
	label.Text = ""
	label.Parent = billboard
	billboard.Parent = npc.model.PrimaryPart
	npc.label = label
	npc.model.Parent = workspace
	npc.behaviour = nil
end

local function update()
	local now = workspace:GetServerTimeNow()
	local eye = workspace.CurrentCamera.CFrame.Position
	for node, npc in live do
		local from: Vector3, to: Vector3 = node:GetAttribute("From"), node:GetAttribute("To")
		local duration = node:GetAttribute("Duration") or 0
		local alpha = if duration > 0 then math.clamp((now - node:GetAttribute("Start")) / duration, 0, 1) else 1
		local position = from:Lerp(to, alpha)
		local behaviour = node:GetAttribute("Behaviour")
		-- a slipping townsperson is drawn by the BananaSlip moment instead
		local visible = (position - eye).Magnitude < DRAW_DISTANCE and behaviour ~= "slip"
		if visible and not npc.model then
			draw(node, npc)
		elseif not visible and npc.model then
			npc.model:Destroy()
			npc.model = nil
		end
		if npc.model then
			local direction = to - from
			if direction.Magnitude > 0.1 and alpha < 1 then
				npc.facing = math.atan2(-direction.X, -direction.Z)
			end
			-- jointed people have a walk cycle of their own; bobbing on top made them hop
			local bob = if alpha < 1 then (if npc.model:FindFirstChildWhichIsA("Motor6D", true) then 0 else math.abs(math.sin(now * 9)) * 0.3)
				elseif behaviour == "cheer" or behaviour == "laugh" or behaviour == "busk" then math.abs(math.sin(now * 6)) * 0.8
				else 0
			local drop = if behaviour == "sit" and alpha >= 1 then -1.2 else 0
			-- someone standing around turns to a player who walks up and waves
			local root = Players.LocalPlayer.Character and Players.LocalPlayer.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			local greet = root ~= nil and alpha >= 1 and (behaviour == "wander" or behaviour == "selfie")
				and (root.Position - position).Magnitude < 9
			if greet and root then
				npc.facing = math.atan2(position.X - root.Position.X, position.Z - root.Position.Z)
			end
			if greet ~= npc.greeting then
				npc.greeting = greet
				npc.label.Text = if greet then "👋" else BUBBLES[behaviour] or ""
				Animations.play(npc.model, if greet then "Wave" else ANIMS[behaviour] or "Idle")
			end
			npc.model:PivotTo(CFrame.new(position + Vector3.new(0, bob + drop, 0)) * CFrame.Angles(0, npc.facing or 0, 0))
			if behaviour ~= npc.behaviour then
				npc.behaviour = behaviour
				npc.label.Text = BUBBLES[behaviour] or ""
				Animations.play(npc.model, ANIMS[behaviour] or "Idle")
			end
		end
	end
end

local function peel(node: Instance)
	local model = ActorModels.create("BananaPeel", { "box", 255, 220, 50, 0.6 })
	model:PivotTo(CFrame.new(node:GetAttribute("Position")))
	model.Parent = workspace
	node.Destroying:Connect(function()
		model:Destroy()
	end)
	node.AncestryChanged:Connect(function()
		if not node.Parent then
			model:Destroy()
		end
	end)
end

function NpcRenderer.start()
	local folder = ReplicatedStorage:WaitForChild("Npcs")
	folder.ChildAdded:Connect(add)
	for _, node in folder:GetChildren() do
		add(node)
	end
	local peels = ReplicatedStorage:WaitForChild("Peels")
	peels.ChildAdded:Connect(peel)
	for _, node in peels:GetChildren() do
		peel(node)
	end
	RunService.RenderStepped:Connect(update)
end

return NpcRenderer

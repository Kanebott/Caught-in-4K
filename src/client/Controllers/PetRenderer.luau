--[[
Draws everybody's pets behind them. The server only says who has which (the "Pets"
attribute, "id:variant,..."); models are Assets.Models.Pet_<id> with a stand-in until
they exist.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config.Pets)

local PetRenderer = {}

local teams: { [Player]: { Model } } = {}
local folder: Folder

local TINT = { Golden = Color3.fromRGB(255, 200, 30), Rainbow = Color3.fromRGB(255, 80, 200), Shiny = Color3.fromRGB(170, 255, 250) }

local function assets(): Instance?
	return ReplicatedStorage:FindFirstChild("Assets")
end

local function ball(model: Model, size: number, color: Color3, offset: Vector3): Part
	local part = Instance.new("Part")
	part.Shape = Enum.PartType.Ball
	part.Size = Vector3.one * size
	part.Color = color
	part.Material = Enum.Material.SmoothPlastic
	part.CFrame = CFrame.new(offset)
	part.Parent = model
	return part
end

local function standIn(color: Color3): Model
	local model = Instance.new("Model")
	local body = ball(model, 2.2, color, Vector3.new(0, 1.1, 0))
	body.Name = "Body"
	for _, side in { -1, 1 } do
		ball(model, 0.55, Color3.new(1, 1, 1), Vector3.new(side * 0.45, 1.45, -0.92))
		ball(model, 0.3, Color3.new(0, 0, 0), Vector3.new(side * 0.45, 1.45, -1.14))
		ball(model, 0.75, color:Lerp(Color3.new(), 0.25), Vector3.new(side * 0.75, 2.05, 0))
	end
	model.PrimaryPart = body
	model.WorldPivot = CFrame.identity
	return model
end

-- moves the emitters of a looping aura from Assets.VFX onto the pet
local function aura(model: Model, name: string)
	local vfx = assets() and (assets() :: Instance):FindFirstChild("VFX")
	local template = vfx and vfx:FindFirstChild(name)
	local body = model.PrimaryPart or model:FindFirstChildWhichIsA("BasePart")
	if not template or not body then
		return
	end
	local ok, effect = pcall(function()
		return if template:IsA("ModuleScript") then (require(template) :: any)() else template:Clone()
	end)
	if ok and typeof(effect) == "Instance" then
		if effect:IsA("ParticleEmitter") then
			effect.Parent = body
		end
		for _, item in effect:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				item.Parent = body
			end
		end
	end
end

local function build(petId: string, variant: number): Model?
	local pet = Config.ById[petId]
	if not pet then
		return nil
	end
	local models = assets() and (assets() :: Instance):FindFirstChild("Models")
	local template = models and models:FindFirstChild("Pet_" .. petId)
	local model = if template and template:IsA("Model")
		then template:Clone()
		else standIn(Color3.fromRGB(pet.color[1], pet.color[2], pet.color[3]))
	local kind = Config.Variants[variant].id
	if kind ~= "" then
		local body = model:FindFirstChild("Body", true)
		local skins
		local module = assets() and (assets() :: Instance):FindFirstChild("PetSkins")
		if module then
			local ok, result = pcall(require, module)
			skins = ok and result or nil
		end
		local texture = skins and skins[kind]
		if body and body:IsA("MeshPart") and texture and texture ~= "" and texture ~= 0 then
			body.TextureID = if type(texture) == "number" then "rbxassetid://" .. texture else texture
		elseif body and body:IsA("BasePart") then
			body.Color = TINT[kind]
		end
		aura(model, "Pet" .. kind)
	end
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
		end
	end
	-- rarity shows: a name in its colour, and a glow for the best
	local rank = 1
	for order, rarity in Config.Rarities do
		if rarity.id == pet.rarity then
			rank = order
		end
	end
	local color = Config.Rarities[rank].color
	local tint = Color3.fromRGB(color[1], color[2], color[3]):Lerp(Color3.new(1, 1, 1), 0.35)
	local body = model.PrimaryPart or model:FindFirstChildWhichIsA("BasePart", true)
	if body then
		local gui = Instance.new("BillboardGui")
		gui.Size = UDim2.fromOffset(130, 22)
		gui.StudsOffsetWorldSpace = Vector3.new(0, 2.8, 0)
		gui.MaxDistance = 60
		local label = Instance.new("TextLabel")
		label.BackgroundTransparency = 1
		label.Size = UDim2.fromScale(1, 1)
		label.Font = Enum.Font.FredokaOne
		label.TextScaled = true
		label.TextColor3 = tint
		label.TextStrokeTransparency = 0
		label.Text = (if kind == "" then "" else kind .. " ") .. pet.title
		label.Parent = gui
		gui.Parent = body
		if rank >= 3 then
			local sparkles = Instance.new("ParticleEmitter")
			sparkles.Texture = "rbxasset://textures/particles/sparkles_main.dds"
			sparkles.Color = ColorSequence.new(tint)
			sparkles.Rate = rank * 2
			sparkles.Lifetime = NumberRange.new(0.5, 1.1)
			sparkles.Speed = NumberRange.new(0.5, 1.5)
			sparkles.SpreadAngle = Vector2.new(180, 180)
			sparkles.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 0) })
			sparkles.LightEmission = 1
			sparkles.Parent = body
		end
		if rank >= 4 then
			local light = Instance.new("PointLight")
			light.Color = tint
			light.Range = 9
			light.Brightness = 1.5
			light.Parent = body
		end
	end
	model.Parent = folder
	return model
end

local function clear(player: Player)
	for _, model in teams[player] or {} do
		model:Destroy()
	end
	teams[player] = nil
end

local function rebuild(player: Player)
	clear(player)
	local team = {}
	for petId, variant in string.gmatch(player:GetAttribute("Pets") or "", "(%a+):(%d+)") do
		local model = build(petId, tonumber(variant) :: number)
		if model then
			table.insert(team, model)
		end
	end
	teams[player] = team
end

local function watch(player: Player)
	player:GetAttributeChangedSignal("Pets"):Connect(function()
		rebuild(player)
	end)
	rebuild(player)
end

function PetRenderer.start()
	folder = Instance.new("Folder")
	folder.Name = "Pets"
	folder.Parent = workspace
	Players.PlayerAdded:Connect(watch)
	Players.PlayerRemoving:Connect(clear)
	for _, player in Players:GetPlayers() do
		watch(player)
	end
	local elapsed = 0
	RunService.RenderStepped:Connect(function(delta)
		elapsed += delta
		for player, team in teams do
			local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if root then
				local moving = root.AssemblyLinearVelocity.Magnitude > 2
				for index, model in team do
					-- rows of three behind the owner
					local row, column = (index - 1) // 3, (index - 1) % 3
					local spot = root.CFrame * CFrame.new((column - 1) * 3.6, -2.9, 4 + row * 3.4)
					local hop = math.abs(math.sin(elapsed * (if moving then 9 else 2) + index)) * (if moving then 0.9 else 0.25)
					-- lean into the hop when running, sway gently when waiting
					local lean = if moving then math.sin(elapsed * 18 + index) * 0.12 else 0
					local sway = math.sin(elapsed * 1.6 + index * 2) * (if moving then 0 else 0.18)
					local target = (spot + Vector3.new(0, hop, 0)) * CFrame.Angles(lean, sway, -lean * 0.6)
					local current = model:GetPivot()
					if (current.Position - target.Position).Magnitude > 60 then
						model:PivotTo(target)
					else
						model:PivotTo(current:Lerp(target, math.min(1, delta * 9)))
					end
				end
			end
		end
	end)
end

return PetRenderer

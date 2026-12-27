-- Art-thread model if present, otherwise a readable block placeholder. Pivot = bottom centre.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ActorModels = {}

local rgb = Color3.fromRGB
-- each block: { sizeX, sizeY, sizeZ, x, bottomY, z, color }
local person = function(shirt: Color3)
	return {
		{ 1.6, 2, 1, 0, 0, 0, rgb(50, 60, 90) },
		{ 2, 2, 1.2, 0, 2, 0, shirt },
		{ 1.4, 1.4, 1.4, 0, 4, 0, rgb(255, 205, 160) },
		{ 0.9, 0.2, 0.1, 0, 4.8, -0.75, rgb(20, 20, 30) },
	}
end

local shapes = {
	OfficeWorker = person(rgb(90, 150, 220)),
	Proposer = person(rgb(60, 60, 70)),
	Partner = person(rgb(235, 90, 130)),
	Chef = person(rgb(245, 245, 245)),
	Hero = {
		{ 1.6, 2, 1, 0, 0, 0, rgb(40, 80, 220) },
		{ 2.4, 2.2, 1.4, 0, 2, 0, rgb(40, 80, 220) },
		{ 1.4, 1.4, 1.4, 0, 4.2, 0, rgb(255, 205, 160) },
		{ 2.4, 3.4, 0.2, 0, 0.8, 0.9, rgb(225, 40, 40) },
	},
	Seagull = {
		{ 1.2, 1, 2, 0, 0, 0, rgb(245, 245, 250) },
		{ 3.6, 0.2, 0.9, 0, 0.8, 0.2, rgb(180, 190, 205) },
		{ 0.9, 0.8, 0.8, 0, 0.8, -1.2, rgb(245, 245, 250) },
		{ 0.3, 0.3, 0.7, 0, 0.9, -1.9, rgb(255, 170, 40) },
	},
	Sandwich = {
		{ 1.2, 0.2, 1, 0, 0, 0, rgb(220, 180, 120) },
		{ 1.3, 0.2, 1.1, 0, 0.2, 0, rgb(90, 180, 70) },
		{ 1.2, 0.2, 1, 0, 0.4, 0, rgb(220, 180, 120) },
	},
	ParkBench = {
		{ 6, 0.4, 2, 0, 1.6, 0, rgb(150, 100, 60) },
		{ 6, 2, 0.4, 0, 2, 1, rgb(150, 100, 60) },
		{ 5, 1.6, 0.4, 0, 0, 0, rgb(70, 70, 80) },
	},
	RingBox = {
		{ 0.7, 0.5, 0.7, 0, 0, 0, rgb(180, 30, 50) },
		{ 0.3, 0.3, 0.3, 0, 0.5, 0, rgb(255, 215, 70) },
	},
	RevolvingDoor = {
		{ 7, 7, 0.2, 0, 0, 0, rgb(150, 215, 245) },
		{ 0.2, 7, 7, 0, 0, 0, rgb(150, 215, 245) },
		{ 0.6, 7.6, 0.6, 0, 0, 0, rgb(255, 205, 80) },
		{ 8, 0.6, 8, 0, 7.6, 0, rgb(120, 30, 50) },
	},
	Raccoon = {
		{ 1.3, 1.2, 1.8, 0, 0, 0, rgb(120, 120, 130) },
		{ 1.3, 1, 1, 0, 0.9, -1.1, rgb(150, 150, 160) },
		{ 1.35, 0.3, 0.1, 0, 1.3, -1.65, rgb(30, 30, 35) },
		{ 0.6, 0.6, 1.4, 0, 0.5, 1.4, rgb(70, 70, 80) },
	},
	CakeTable = {
		{ 4, 0.4, 4, 0, 2.6, 0, rgb(250, 250, 250) },
		{ 0.6, 2.6, 0.6, 0, 0, 0, rgb(90, 70, 60) },
	},
	PrizeCake = {
		{ 2.4, 1, 2.4, 0, 0, 0, rgb(255, 150, 190) },
		{ 1.6, 0.8, 1.6, 0, 1, 0, rgb(255, 240, 220) },
		{ 0.5, 0.5, 0.5, 0, 1.8, 0, rgb(220, 30, 40) },
	},
	Robot = {
		{ 1.6, 1.4, 1, 0, 0, 0, rgb(90, 100, 115) },
		{ 2.2, 2.2, 1.4, 0, 1.4, 0, rgb(180, 190, 200) },
		{ 1.6, 1.3, 1.3, 0, 3.6, 0, rgb(180, 190, 200) },
		{ 1, 0.3, 0.1, 0, 4.1, -0.7, rgb(80, 230, 255) },
	},
	Portal = {
		{ 1, 9, 1, -4, 0, 0, rgb(70, 50, 110) },
		{ 1, 9, 1, 4, 0, 0, rgb(70, 50, 110) },
		{ 9, 1, 1, 0, 9, 0, rgb(70, 50, 110) },
		{ 7, 9, 0.3, 0, 0, 0, rgb(170, 90, 255) },
	},
}

local function prepare(model: Model)
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") then
			item.CanCollide = false
			item.CanQuery = false
			item.CanTouch = false
		end
	end
	local root = model.PrimaryPart
	if root then
		root.Anchored = true
	end
end

local function placeholder(name: string): Model
	local model = Instance.new("Model")
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.new(0.2, 0.2, 0.2)
	root.Position = Vector3.zero
	root.Transparency = 1
	root.Anchored = true
	root.Parent = model
	model.PrimaryPart = root
	root.PivotOffset = CFrame.identity
	for _, block in shapes[name] do
		local part = Instance.new("Part")
		part.Size = Vector3.new(block[1], block[2], block[3])
		part.Position = Vector3.new(block[4], block[5] + block[2] / 2, block[6])
		part.Color = block[7]
		part.Material = Enum.Material.SmoothPlastic
		part.Anchored = true
		part.TopSurface = Enum.SurfaceType.Studs
		if name == "Portal" and block[3] < 0.5 then
			part.Material = Enum.Material.Neon
			part.Transparency = 0.4
		elseif name == "RevolvingDoor" and block[2] == 7 and (block[1] < 0.5 or block[3] < 0.5) then
			part.Transparency = 0.5
		end
		part.Parent = model
	end
	return model
end

function ActorModels.create(name: string): Model
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local models = assets and assets:FindFirstChild("Models")
	local template = models and models:FindFirstChild(name)
	local model
	if template and template:IsA("ModuleScript") then
		local ok, built = pcall(function()
			return (require(template) :: any)()
		end)
		model = ok and built or nil
		if not ok then
			warn("Model builder " .. name .. " failed: " .. tostring(built))
		end
	elseif template and template:IsA("Model") then
		model = template:Clone()
	end
	if not model or not model.PrimaryPart then
		model = placeholder(name)
	end
	model.Name = name
	prepare(model)
	return model
end

return ActorModels

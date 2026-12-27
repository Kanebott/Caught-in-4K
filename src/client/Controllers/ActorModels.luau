-- Art-thread model if present, otherwise a readable block placeholder. Pivot = bottom centre.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ActorModels = {}

local rgb = Color3.fromRGB
local SKIN, DARK, WHITE = rgb(255, 205, 160), rgb(30, 30, 40), rgb(245, 245, 250)

-- block = { sizeX, sizeY, sizeZ, x, bottomY, z, color }
local kinds: { [string]: (Color3) -> { { any } } } = {
	person = function(c)
		return {
			{ 1.6, 2, 1, 0, 0, 0, rgb(50, 60, 90) }, { 2, 2, 1.2, 0, 2, 0, c },
			{ 1.4, 1.4, 1.4, 0, 4, 0, SKIN }, { 0.9, 0.2, 0.1, 0, 4.8, -0.75, DARK },
		}
	end,
	toon = function(c)
		return {
			{ 0.7, 2.4, 0.7, -0.5, 0, 0, DARK }, { 0.7, 2.4, 0.7, 0.5, 0, 0, DARK }, { 2.4, 1.8, 1.4, 0, 2.4, 0, c },
			{ 2.4, 2.2, 2.2, 0, 4.2, 0, SKIN }, { 0.5, 0.7, 0.1, -0.5, 5.3, -1.15, DARK }, { 0.5, 0.7, 0.1, 0.5, 5.3, -1.15, DARK },
		}
	end,
	hero = function(c)
		return {
			{ 1.6, 2, 1, 0, 0, 0, c }, { 2.4, 2.2, 1.4, 0, 2, 0, c }, { 1.4, 1.4, 1.4, 0, 4.2, 0, SKIN },
			{ 2.4, 3.4, 0.2, 0, 0.8, 0.9, rgb(225, 40, 40) }, { 0.9, 0.9, 0.2, 0, 2.8, -0.8, rgb(255, 215, 70) },
		}
	end,
	animal = function(c)
		return {
			{ 1.4, 1.2, 2.2, 0, 0.6, 0, c }, { 1.2, 1.1, 1.1, 0, 1.4, -1.4, c },
			{ 0.4, 0.6, 0.4, -0.5, 0, -0.8, DARK }, { 0.4, 0.6, 0.4, 0.5, 0, -0.8, DARK },
			{ 0.4, 0.6, 0.4, -0.5, 0, 0.8, DARK }, { 0.4, 0.6, 0.4, 0.5, 0, 0.8, DARK },
			{ 0.3, 0.3, 1.2, 0, 1.4, 1.6, c }, { 0.8, 0.2, 0.1, 0, 2.1, -1.98, DARK },
		}
	end,
	bird = function(c)
		return {
			{ 1.2, 1, 2, 0, 0.3, 0, c }, { 3.6, 0.2, 0.9, 0, 1.1, 0.2, rgb(180, 190, 205) },
			{ 0.8, 0.9, 0.8, 0, 1.1, -1.2, c }, { 0.3, 0.3, 0.7, 0, 1.3, -1.9, rgb(255, 170, 40) },
		}
	end,
	car = function(c)
		return {
			{ 5, 1.6, 9, 0, 0.8, 0, c }, { 4.4, 1.6, 4.4, 0, 2.4, 0.6, rgb(180, 225, 250) },
			{ 1, 1.6, 1.6, -2.6, 0, -3, DARK }, { 1, 1.6, 1.6, 2.6, 0, -3, DARK },
			{ 1, 1.6, 1.6, -2.6, 0, 3, DARK }, { 1, 1.6, 1.6, 2.6, 0, 3, DARK },
		}
	end,
	bus = function(c)
		return {
			{ 7, 6, 18, 0, 1.2, 0, c }, { 7.2, 2, 15, 0, 4, 0, rgb(180, 225, 250) },
			{ 1, 2, 2, -3.5, 0, -6, DARK }, { 1, 2, 2, 3.5, 0, -6, DARK }, { 1, 2, 2, -3.5, 0, 6, DARK }, { 1, 2, 2, 3.5, 0, 6, DARK },
		}
	end,
	box = function(c)
		return { { 1.2, 1, 1.2, 0, 0, 0, c }, { 1.3, 0.2, 1.3, 0, 1, 0, WHITE } }
	end,
	orb = function(c)
		return { { 1, 0.8, 1, 0, 0, 0, c }, { 0.6, 0.6, 0.6, 0.3, 0.7, -0.2, c } }
	end,
	rainbow = function(_)
		local bands = { rgb(255, 80, 80), rgb(255, 165, 60), rgb(255, 230, 80), rgb(90, 210, 90), rgb(70, 160, 255), rgb(160, 100, 230) }
		local blocks = {}
		for i, color in bands do
			local radius = 46 - i * 2.4
			for step = 0, 16 do
				local angle = math.pi * step / 16
				table.insert(blocks, { 2.4, 2.4, 2, math.cos(angle) * radius, math.sin(angle) * radius, 0, color })
			end
		end
		return blocks
	end,
}

-- looks of the first five moments' actors
local defaults = {
	OfficeWorker = { "person", 90, 150, 220 }, Proposer = { "person", 60, 60, 70 }, Partner = { "person", 235, 90, 130 },
	Chef = { "person", 245, 245, 245 }, Hero = { "hero", 40, 80, 220 }, Seagull = { "bird", 245, 245, 250 },
	Sandwich = { "box", 220, 180, 120, 0.8 }, ParkBench = { "box", 150, 100, 60, 3 }, RingBox = { "box", 180, 30, 50, 0.6 },
	RevolvingDoor = { "box", 150, 215, 245, 6 }, Raccoon = { "animal", 130, 130, 140 }, CakeTable = { "box", 250, 250, 250, 2.6 },
	PrizeCake = { "box", 255, 150, 190, 1.6 }, Robot = { "person", 180, 190, 200 }, Portal = { "box", 150, 90, 230, 6 },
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

local function placeholder(look: { any }): Model
	local model = Instance.new("Model")
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.new(0.2, 0.2, 0.2)
	root.Transparency = 1
	root.Anchored = true
	root.Parent = model
	model.PrimaryPart = root
	local scale = look[5] or 1
	for _, block in kinds[look[1]](rgb(look[2], look[3], look[4])) do
		local part = Instance.new("Part")
		part.Size = Vector3.new(block[1], block[2], block[3]) * scale
		part.Position = Vector3.new(block[4], block[5] + block[2] / 2, block[6]) * scale
		part.Color = block[7]
		part.Material = Enum.Material.SmoothPlastic
		part.Anchored = true
		part.TopSurface = Enum.SurfaceType.Studs
		part.Parent = model
	end
	return model
end

-- `look` is used only when the art thread has not delivered a model of this name
function ActorModels.create(name: string, look: { any }?, momentId: string?): Model
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local models = assets and assets:FindFirstChild("Models")
	-- "<MomentId>_<name>" wins where two moments use the same actor name
	local template = models and ((momentId and models:FindFirstChild(momentId .. "_" .. name)) or models:FindFirstChild(name))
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
		model = placeholder(look or defaults[name] or { "person", 160, 160, 170 })
	end
	model.Name = if template then template.Name else name
	prepare(model)
	return model
end

return ActorModels

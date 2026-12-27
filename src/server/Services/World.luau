-- Builds the town square (or clones the art thread's TownSquare) and exposes its markers.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Config.World)

local World = {}
World.folder = nil :: Folder?
World.markers = {} :: { [string]: CFrame }
World.uploadSpot = CFrame.identity

local function groundCFrame(entry): CFrame
	return CFrame.new(entry.x, 0, entry.z) * CFrame.Angles(0, math.rad(entry.yaw or 0), 0)
end

local function part(parent: Instance, name: string, size: Vector3, position: Vector3, color: Color3, material: Enum.Material?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.Position = position
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Studs
	p.Parent = parent
	return p
end

local function placeholderSquare(folder: Folder)
	local size = Layout.Size
	part(folder, "Ground", Vector3.new(size, 4, size), Vector3.new(0, -2, 0), Color3.fromRGB(176, 170, 160))
	part(folder, "Fountain", Vector3.new(12, 2, 12), Vector3.new(0, 1, 0), Color3.fromRGB(90, 170, 220))
	part(folder, "FountainSpout", Vector3.new(2, 6, 2), Vector3.new(0, 4, 0), Color3.fromRGB(230, 235, 240))
	local colors = {
		Color3.fromRGB(235, 130, 100), Color3.fromRGB(250, 205, 90), Color3.fromRGB(120, 190, 140),
		Color3.fromRGB(110, 150, 230), Color3.fromRGB(190, 130, 220),
	}
	local half = size / 2
	for i = -2, 2 do
		local offset = i * 34
		local height = 22 + (i % 3) * 6
		local color = colors[i + 3]
		part(folder, "BuildingNorth", Vector3.new(28, height, 12), Vector3.new(offset, height / 2, -half + 6), color)
		part(folder, "BuildingWest", Vector3.new(12, height, 28), Vector3.new(-half + 6, height / 2, offset), color)
		part(folder, "BuildingEast", Vector3.new(12, height, 28), Vector3.new(half - 6, height / 2, offset), color)
	end
	for _, x in { -22, 22 } do
		part(folder, "Trunk", Vector3.new(2, 7, 2), Vector3.new(x, 3.5, 14), Color3.fromRGB(120, 85, 60))
		part(folder, "Leaves", Vector3.new(8, 6, 8), Vector3.new(x, 9, 14), Color3.fromRGB(80, 170, 80))
	end
end

local function uploadSign(folder: Folder, at: CFrame)
	local pad = part(folder, "WifiPad", Vector3.new(10, 0.4, 10), at.Position + Vector3.new(0, 0.2, 0), Color3.fromRGB(63, 169, 245), Enum.Material.Neon)
	pad.CanCollide = false
	local pole = part(folder, "WifiPole", Vector3.new(1, 10, 1), at.Position + Vector3.new(0, 5, -4), Color3.fromRGB(60, 65, 80))

	local billboard = Instance.new("BillboardGui")
	billboard.Size = UDim2.fromOffset(160, 40)
	billboard.StudsOffset = Vector3.new(0, 7, 0)
	billboard.AlwaysOnTop = true
	billboard.MaxDistance = 400
	billboard.Parent = pole
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.Text = "📶 FREE Wi-Fi"
	label.TextScaled = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextStrokeTransparency = 0
	label.Parent = billboard

	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "UploadPrompt"
	prompt.ActionText = "Upload clip"
	prompt.ObjectText = "Wi-Fi spot"
	prompt.HoldDuration = 0
	prompt.MaxActivationDistance = 14
	prompt.RequiresLineOfSight = false
	prompt.Parent = pad
end

function World.build()
	local folder = Instance.new("Folder")
	folder.Name = "World"

	for name, entry in Layout.Markers do
		World.markers[name] = groundCFrame(entry)
	end
	World.uploadSpot = groundCFrame(Layout.UploadSpot)
	local spawnAt = groundCFrame(Layout.PlayerSpawn)

	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local models = assets and assets:FindFirstChild("Models")
	local asset = models and models:FindFirstChild("TownSquare")
	if asset and asset:IsA("ModuleScript") then
		local ok, built = pcall(function()
			return (require(asset) :: any)()
		end)
		asset = ok and built or nil
		if not ok then
			warn("TownSquare builder failed: " .. tostring(built))
		end
	elseif asset then
		asset = asset:Clone()
	end

	if asset then
		asset.Parent = folder
		local markers = asset:FindFirstChild("Markers")
		if markers then
			for _, marker in markers:GetChildren() do
				if not marker:IsA("BasePart") then
					continue
				end
				-- markers may sit at any height; moments are authored from ground level
				local cf = marker.CFrame - Vector3.new(0, marker.Size.Y / 2, 0)
				local momentName = string.match(marker.Name, "^Moment_(.+)$")
				if momentName then
					World.markers[momentName] = cf
				elseif marker.Name == "UploadSpot" then
					World.uploadSpot = cf
				elseif marker.Name == "PlayerSpawn" then
					spawnAt = cf
				end
				marker.Transparency = 1
				marker.CanCollide = false
				marker.CanQuery = false
			end
		end
	else
		placeholderSquare(folder)
	end

	local spawnPad = Instance.new("SpawnLocation")
	spawnPad.Anchored = true
	spawnPad.Size = Vector3.new(8, 0.4, 8)
	spawnPad.CFrame = spawnAt + Vector3.new(0, 0.2, 0)
	spawnPad.Transparency = 1
	spawnPad.CanCollide = false
	spawnPad.CanQuery = false
	spawnPad.Parent = folder

	uploadSign(folder, World.uploadSpot)
	folder.Parent = workspace
	World.folder = folder
end

-- Line of sight against static world geometry (actors exist only on clients).
function World.isVisible(from: Vector3, to: Vector3): boolean
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { World.folder :: Folder }
	local hit = workspace:Raycast(from, to - from, params)
	return hit == nil or hit.Instance.Transparency > 0.5 or (hit.Position - to).Magnitude < 3
end

return World

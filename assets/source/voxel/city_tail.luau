
local STEP = 60 -- templates cloned between frames, so the server never freezes

local function ground(parent, row)
	local part = Instance.new("Part")
	part.Name = "Ground"
	part.Anchored = true
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.CastShadow = false
	part.CanTouch = false
	part.Size = Vector3.new(row[4], row[5], row[6])
	part.Position = Vector3.new(row[1], row[2], row[3])
	part.Color = Color3.fromHex(row[7])
	part.Material = M[row[8]]
	part.CanCollide = row[9]
	part.CanQuery = row[9] and row[10] < 1
	part.Transparency = row[10]
	part.Parent = parent
end

local function place(parent, template, row)
	local model = template:Clone()
	if row[5] and row[5] ~= 1 then
		model:ScaleTo(row[5])
	end
	model:PivotTo(CFrame.new(row[1], row[2], row[3]) * CFrame.Angles(0, math.rad(row[4]), 0))
	local tint = row[6] and Tints[row[6]]
	if tint then
		for _, part in model:GetDescendants() do
			if part:IsA("BasePart") then
				local other = tint[part.Color:ToHex()]
				if other then
					part.Color = Color3.fromHex(other)
				end
			elseif part:IsA("SurfaceAppearance") then
				local other = tint[part.Color:ToHex()]
				if other then
					part.Color = Color3.fromHex(other)
				end
			end
		end
	end
	local root = model.PrimaryPart
	if root then
		root:Destroy() -- only needed for the pivot, saves a part
	end
	model.Parent = parent
end

return function()
	local city = Instance.new("Model")
	city.Name = "City"
	local base = Instance.new("Folder")
	base.Name = "Ground"
	base.Parent = city
	for _, row in Ground do
		ground(base, row)
	end
	-- the sea: real water, swims and shines
	local terrain = workspace.Terrain
	terrain.WaterColor = Color3.fromRGB(38, 132, 178)
	terrain.WaterTransparency = 0.45
	terrain.WaterReflectance = 0.35
	terrain.WaterWaveSize = 0.18
	terrain.WaterWaveSpeed = 9
	for x = Sea[1], Sea[2] - 1, 500 do
		terrain:FillBlock(CFrame.new(math.min(x + 250, Sea[2]), -13, (Sea[3] + Sea[4]) / 2), Vector3.new(500, 16, Sea[4] - Sea[3]), Enum.Material.Water)
	end
	local count = 0
	for name, rows in Places do
		local template = script.Parent:FindFirstChild(name)
		if not template then
			warn("City: template missing: " .. name)
			continue
		end
		local folder = Instance.new("Folder")
		folder.Name = name
		folder.Parent = city
		for _, row in rows do
			place(folder, template, row)
			count += 1
			if count % STEP == 0 and coroutine.isyieldable() then
				task.wait()
			end
		end
	end
	local markers = Instance.new("Folder")
	markers.Name = "Markers"
	for name, row in Markers do
		local part = Instance.new("Part")
		part.Name = name
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.Transparency = 1
		-- plain spots stand on the ground; screens (with a size) are given by their middle
		part.Size = if row[5] then Vector3.new(row[5], row[6], row[7]) else Vector3.new(4, 4, 4)
		part.CFrame = CFrame.new(row[1], row[2] + (if row[5] then 0 else 2), row[3]) * CFrame.Angles(0, math.rad(row[4]), 0)
		part.Parent = markers
	end
	markers.Parent = city
	return city
end

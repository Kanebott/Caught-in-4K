
-- Small detail (window bars, shop goods, door handles, wheel spokes ...) lives only close to the camera.
-- start() is called once by the client; everything is local and never collides.
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local CELL = 64
local REACH = 1.25 -- keep what is shown until it is this much too far, so nothing blinks at the edge
local SPARE = 3 -- hidden copies kept per template, to reuse instead of cloning again

local Detail = {}
local started = false

local function build()
	local cells, widest = {}, 0
	for name, info in Info do
		widest = math.max(widest, info[1] + info[2])
		for _, row in Places[name] do
			local key = math.floor(row[1] / CELL) * 4096 + math.floor(row[3] / CELL)
			local cell = cells[key]
			if not cell then
				cell = {}
				cells[key] = cell
			end
			table.insert(cell, { name = name, row = row, near = info[1], half = info[2], parts = info[3], x = row[1], z = row[3] })
		end
	end
	return cells, math.ceil(widest / CELL)
end

local function make(entry)
	local template = script:FindFirstChild(entry.name)
	if not template then
		return nil
	end
	local row = entry.row
	local model = template:Clone()
	if row[5] and row[5] ~= 1 then
		model:ScaleTo(row[5])
	end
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
	return model
end

function Detail.start()
	if started then
		return
	end
	started = true
	local cells, around = build()
	local phone = UserInputService.TouchEnabled and not UserInputService.MouseEnabled
	local budget, reach, burst = 6500, 1, 260
	if phone then
		budget, reach, burst = 2200, 0.7, 90
	end
	local folder = Instance.new("Folder")
	folder.Name = "CityDetail"
	folder.Parent = workspace
	local shown, spare = {}, {}
	local queue = {}
	local clock = 1

	local function kind(entry)
		return entry.name .. "/" .. (entry.row[6] or 0) .. "/" .. (entry.row[5] or 1)
	end
	local function hide(entry)
		local model = shown[entry]
		shown[entry] = nil
		local key = kind(entry)
		local list = spare[key] or {}
		spare[key] = list
		if #list < SPARE then
			model.Parent = nil
			table.insert(list, model)
		else
			model:Destroy()
		end
	end
	local function show(entry)
		local list = spare[kind(entry)]
		local model = list and table.remove(list) or make(entry)
		if model then
			local row = entry.row
			model:PivotTo(CFrame.new(row[1], row[2], row[3]) * CFrame.Angles(0, math.rad(row[4]), 0))
			model.Parent = folder
			shown[entry] = model
		end
	end

	local function choose()
		local camera = workspace.CurrentCamera
		local eye = camera.CFrame.Position
		local cx, cz = math.floor(eye.X / CELL), math.floor(eye.Z / CELL)
		local list = {}
		for i = cx - around, cx + around do
			for k = cz - around, cz + around do
				for _, entry in cells[i * 4096 + k] or {} do
					local away = math.sqrt((entry.x - eye.X) ^ 2 + (entry.z - eye.Z) ^ 2 + math.max(eye.Y - 40, 0) ^ 2) - entry.half
					entry.score = away / (entry.near * reach)
					if entry.score < (shown[entry] and REACH or 1) then
						table.insert(list, entry)
					end
				end
			end
		end
		table.sort(list, function(a, b)
			return a.score < b.score
		end)
		local want, used = {}, 0
		queue = {}
		for _, entry in list do
			if used + entry.parts <= budget then
				used += entry.parts
				want[entry] = true
				if not shown[entry] then
					table.insert(queue, entry)
				end
			end
		end
		for entry in table.clone(shown) do
			if not want[entry] then
				hide(entry)
			end
		end
	end

	RunService.Heartbeat:Connect(function(step)
		clock += step
		if clock > 0.4 then
			clock = 0
			choose()
		end
		-- nearest first, a few hundred parts per frame at most
		local made = 0
		while queue[1] and made < burst do
			local entry = table.remove(queue, 1)
			if not shown[entry] then
				show(entry)
				made += entry.parts
			end
		end
	end)
end

return Detail

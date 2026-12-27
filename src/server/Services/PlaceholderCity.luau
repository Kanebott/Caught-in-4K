-- Stand-in city used until the art thread delivers assets/models/City. Districts, roads, houses.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Config.World)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)

local City = {}

local rgb = Color3.fromRGB

local function part(parent: Instance, size: Vector3, position: Vector3, color: Color3, material: Enum.Material?): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.Size = size
	p.Position = position
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Studs
	p.Parent = parent
	return p
end

local function clearOfMoments(x: number, z: number, radius: number): boolean
	for _, moment in Moments do
		if not moment.tool and (Vector2.new(x, z) - Vector2.new(moment.spot.x, moment.spot.z)).Magnitude < radius then
			return false
		end
	end
	for _, list in { Layout.UploadSpots, Layout.VehicleSpawns, { Layout.PlayerSpawn, Layout.HomeDoor, Layout.TradeDock } } do
		for _, spot in list do
			if (Vector2.new(x, z) - Vector2.new(spot.x, spot.z)).Magnitude < radius then
				return false
			end
		end
	end
	return true
end

function City.build(folder: Instance)
	part(folder, Vector3.new(2000, 4, 2000), Vector3.new(0, -2.2, 0), rgb(120, 165, 100))
	local random = Random.new(4000)
	for name, district in Layout.Districts do
		local model = Instance.new("Model")
		model.Name = name
		model.Parent = folder
		local color = rgb(district.color[1], district.color[2], district.color[3])
		part(model, Vector3.new(district.w, 0.2, district.d), Vector3.new(district.x, -0.1, district.z), color)
		-- road from the centre of town
		local delta = Vector3.new(district.x, 0, district.z)
		if delta.Magnitude > 0 then
			local road = part(model, Vector3.new(30, 0.2, delta.Magnitude), delta / 2, rgb(70, 72, 82))
			road.CFrame = CFrame.lookAt(delta / 2 + Vector3.new(0, -0.05, 0), delta + Vector3.new(0, -0.05, 0))
		end
		-- ring of buildings with windows
		for gx = -district.w / 2 + 24, district.w / 2 - 24, 48 do
			for gz = -district.d / 2 + 24, district.d / 2 - 24, 48 do
				local x, z = district.x + gx, district.z + gz
				local edge = math.max(math.abs(gx) / district.w, math.abs(gz) / district.d) > 0.34
				if edge and math.abs(x) > 24 and math.abs(z) > 24 and clearOfMoments(x, z, 34) and name ~= "Harbor" then
					local height = random:NextInteger(14, if name == "CapeCity" or name == "NeonFuture" then 70 else 34)
					local tint = color:Lerp(Color3.fromHSV(random:NextNumber(), 0.55, 0.95), 0.6)
					part(model, Vector3.new(26, height, 26), Vector3.new(x, height / 2, z), tint)
					part(model, Vector3.new(28, 1.5, 28), Vector3.new(x, height + 0.75, z), tint:Lerp(Color3.new(), 0.4))
					for y = 6, height - 4, 9 do
						local glass = if name == "NeonFuture" then Enum.Material.Neon else Enum.Material.SmoothPlastic
						part(model, Vector3.new(26.4, 3, 26.4), Vector3.new(x, y, z), rgb(170, 220, 250), glass)
					end
				end
			end
		end
	end
	part(folder, Vector3.new(16, 2, 16), Vector3.new(0, 1, 0), rgb(90, 170, 220))
	part(folder, Vector3.new(3, 8, 3), Vector3.new(0, 5, 0), rgb(230, 235, 240))
	part(folder, Vector3.new(700, 1, 200), Vector3.new(0, 0.1, 750), rgb(60, 140, 220), Enum.Material.Glass)
	part(folder, Vector3.new(40, 3, 240), Vector3.new(200, 1.5, 740), rgb(180, 90, 60))
	for _, x in { -30, 30, -90, 90, -170, 170 } do
		for _, z in { -40, 40 } do
			if clearOfMoments(x, z, 22) then
				part(folder, Vector3.new(2, 8, 2), Vector3.new(x, 4, z), rgb(120, 85, 60))
				part(folder, Vector3.new(9, 7, 9), Vector3.new(x, 11, z), rgb(80, 170, 80))
			end
		end
	end
end

return City

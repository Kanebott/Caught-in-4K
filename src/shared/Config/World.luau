-- City layout, matching docs/WORLD.md. A City model with a "Markers" folder overrides positions.
local World = {}

World.PlayerSpawn = { x = 0, z = 55 }

World.Districts = {
	Downtown = { x = 0, z = 0, w = 400, d = 400, followers = 0, universe = "Street", color = { 176, 170, 160 } },
	Harbor = { x = 0, z = 650, w = 700, d = 400, followers = 0, universe = "Street", color = { 150, 160, 170 } },
	MarketDock = { x = 500, z = 600, w = 250, d = 250, followers = 0, universe = "Street", color = { 160, 120, 90 } },
	Homes = { x = -600, z = 600, w = 350, d = 350, followers = 0, universe = "Street", color = { 140, 180, 120 } },
	CapeCity = { x = 650, z = 0, w = 500, d = 500, followers = 250, universe = "CapeCity", color = { 120, 140, 200 } },
	ToonTown = { x = -650, z = 0, w = 500, d = 500, followers = 250, universe = "ToonTown", color = { 250, 200, 110 } },
	MonsterWilds = { x = 0, z = -650, w = 600, d = 400, followers = 1000, universe = "MonsterWilds", color = { 90, 140, 80 } },
	HauntedSide = { x = -650, z = -650, w = 400, d = 400, followers = 2500, universe = "HauntedSide", color = { 95, 85, 115 } },
	NeonFuture = { x = 650, z = -650, w = 400, d = 400, followers = 2500, universe = "NeonFuture", color = { 45, 50, 80 } },
}

World.Newsroom = { x = -52, z = 42 } -- stand-in until the city has a Newsroom marker
World.Mechanic = { x = 70, z = 75 }

World.VehicleSpawns = {
	{ x = 30, z = 75 }, { x = -90, z = 75 }, { x = 210, z = 20 }, { x = -210, z = -20 }, { x = 20, z = 480 },
}

World.HomeDoor = { x = -600, z = 470 }
World.TradeDock = { x = 500, z = 520 }

-- stand-in plots west of the Homes district, used until the City has HomePlot_N markers
World.HomePlots = {}
for i = 0, 11 do
	table.insert(World.HomePlots, { x = if i % 2 == 0 then -840 else -940, z = 330 + math.floor(i / 2) * 72, yaw = if i % 2 == 0 then 90 else -90 })
end

-- the art's CityInfo, when it ships, decides where districts lie and how big the city is
World.info = nil :: any
if game then
	local assets = game:GetService("ReplicatedStorage"):FindFirstChild("Assets")
	local models = assets and assets:FindFirstChild("Models")
	local module = models and models:FindFirstChild("CityInfo")
	if module and module:IsA("ModuleScript") then
		World.info = require(module) :: any
		-- districts the old layout did not have
		local extra = {
			SnowPeaks = { followers = 3600, color = { 225, 240, 250 } },
			SunsetDesert = { followers = 9800, color = { 235, 180, 100 } },
			Coast = { followers = 1200, color = { 120, 200, 220 } },
			SkyIsland = { followers = 32500, color = { 200, 180, 250 } },
		}
		for name, place in World.info.Districts or {} do
			local district = World.Districts[name]
			if not district then
				local look = extra[name] or { followers = 0, color = { 180, 180, 180 } }
				district = { x = 0, z = 0, w = 300, d = 300, followers = look.followers, universe = "Street", color = look.color }
				World.Districts[name] = district
			end
			district.x, district.z, district.w, district.d = place.x, place.z, place.w, place.d
		end
	end
end

return World

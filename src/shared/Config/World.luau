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

World.UploadSpots = {
	{ x = -52, z = 42 }, { x = 130, z = -110 }, { x = 40, z = 540 }, { x = 560, z = 80 },
	{ x = -560, z = 80 }, { x = 60, z = -540 }, { x = -580, z = -560 }, { x = 580, z = -560 },
}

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

return World

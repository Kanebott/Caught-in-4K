--[[
Mood per district (docs/ALIVE_AND_COLOR.md). Grading is gentle and changes over a few
seconds, so it is felt more than noticed. Sound ids live in assets/SoundIds.luau.
]]
local rgb = Color3.fromRGB

return {
	-- The one "look here" colour: the Newsroom, moments, subjects and the guide beam.
	Accent = rgb(255, 205, 80),
	BlendSeconds = 4,
	Districts = {
		Road = { tint = rgb(255, 250, 244), saturation = 0, contrast = 0.03, haze = rgb(200, 215, 235) },
		Downtown = { tint = rgb(248, 249, 255), saturation = -0.05, contrast = 0.04, haze = rgb(195, 208, 228), motes = { rgb(255, 245, 220), 2 } },
		Harbor = { tint = rgb(234, 248, 255), saturation = -0.05, contrast = 0.03, haze = rgb(175, 215, 230), motes = { rgb(230, 250, 255), 3 } },
		MarketDock = { tint = rgb(255, 244, 232), saturation = -0.03, contrast = 0.03, haze = rgb(220, 205, 190) },
		Homes = { tint = rgb(255, 248, 236), saturation = -0.03, contrast = 0.02, haze = rgb(220, 220, 200), motes = { rgb(255, 210, 225), 3 } },
		CapeCity = { tint = rgb(240, 244, 255), saturation = -0.08, contrast = 0.08, haze = rgb(190, 200, 230) },
		ToonTown = { tint = rgb(255, 250, 240), saturation = 0.08, contrast = 0.03, haze = rgb(255, 225, 190), motes = { rgb(255, 150, 210), 4 } },
		MonsterWilds = { tint = rgb(236, 252, 232), saturation = -0.08, contrast = 0.05, haze = rgb(165, 200, 160), motes = { rgb(215, 255, 150), 8 } },
		HauntedSide = { tint = rgb(228, 220, 250), saturation = -0.22, contrast = 0.06, haze = rgb(140, 125, 170), motes = { rgb(190, 180, 230), 6 } },
		SunsetDesert = { tint = rgb(255, 244, 228), saturation = 0, contrast = 0.04, haze = rgb(235, 200, 160), motes = { rgb(240, 210, 160), 4 } },
		SnowPeaks = { tint = rgb(236, 246, 255), saturation = -0.1, contrast = 0.03, haze = rgb(210, 228, 245), motes = { rgb(255, 255, 255), 8 } },
		Coast = { tint = rgb(236, 250, 255), saturation = 0, contrast = 0.03, haze = rgb(180, 220, 235) },
		NeonFuture = { tint = rgb(232, 232, 255), saturation = 0, contrast = 0.1, haze = rgb(90, 90, 150), motes = { rgb(90, 240, 255), 5 } },
	},
	-- one-off calls per district; the looping bed is SoundIds["Bed_" .. district]
	Calls = {
		Downtown = { "Pigeon", "Dog", "CarHorn" },
		Harbor = { "Gull" },
		MarketDock = { "Gull", "Dog" },
		Homes = { "Dog", "Pigeon" },
		CapeCity = { "CarHorn" },
		ToonTown = { "Dog", "CarHorn" },
	},
	Flocks = { -- birds that take off when a player gets close
		{ x = -18, z = 30 }, { x = 24, z = -40 }, { x = -110, z = 120 }, { x = 30, z = 520 },
		{ x = -90, z = 580 }, { x = 140, z = 90 }, { x = -610, z = 540 },
	},
	-- city models that move a little when seen: "bob" floats, "spin" turns
	MovingProps = { SailBoat = "bob", FishingBoat = "bob", HotAirBalloon = "bob", Carousel = "spin", HoloBoard = "bob" },
}

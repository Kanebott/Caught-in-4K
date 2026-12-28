-- Progression, tuning, cameras' extras, uploading, properties and studio furniture. Numbers only.
local Career = {}

-- 20 career tiers from Clout (experience)
Career.MaxTier = 20
Career.TierBase, Career.TierPower = 50, 2.2

Career.Tuning = {
	MaxLevel = 10,
	Growth = 1.45, -- each level costs this much more than the last
	Order = { "Engine", "Turbo", "Tires", "Brakes", "Nitro" },
	Parts = {
		Engine = { cost = 150, text = "+3.5% top speed" },
		Turbo = { cost = 200, text = "Quicker off the line" },
		Tires = { cost = 120, text = "Sharper turning" },
		Brakes = { cost = 100, text = "Stops shorter" },
		Nitro = { cost = 250, text = "+0.5 s of boost (Shift)" },
	},
	Speed = 0.035, AccelBase = 3, Accel = 0.25, TurnBase = 2, Turn = 0.08, BrakeBase = 3, Brake = 0.4,
	NitroSeconds = 0.5, NitroBoost = 1.35, NitroRecharge = 12,
	-- a maxed car can be reborn as a Press Edition
	MaxPrestige = 5, PrestigeSpeed = 0.1,
}

-- how many clips the card holds before they have to be uploaded
Career.Cards = {
	{ id = "SDCard1", title = "4 GB card", cost = 0, tier = 1, clips = 3 },
	{ id = "SDCard2", title = "16 GB card", cost = 1500, tier = 2, clips = 5 },
	{ id = "SDCard3", title = "64 GB card", cost = 6000, tier = 5, clips = 8 },
	{ id = "SDCard4", title = "256 GB card", cost = 20000, tier = 9, clips = 12 },
	{ id = "SDCard5", title = "1 TB card", cost = 60000, tier = 14, clips = 20 },
}
-- warns you of big moments before the rest of the server
Career.Radars = {
	{ id = "NoRadar", title = "No scanner", cost = 0, tier = 1, lead = 0 },
	{ id = "Radar1", title = "Police scanner", cost = 4000, tier = 3, lead = 10 },
	{ id = "Radar2", title = "News radar", cost = 18000, tier = 8, lead = 15 },
	{ id = "Radar3", title = "Satellite uplink", cost = 70000, tier = 15, lead = 20 },
}
-- seconds it takes to send one clip
Career.Uplinks = {
	{ id = "Net3G", title = "3G dongle", cost = 0, tier = 1, seconds = 8 },
	{ id = "Net4G", title = "4G hotspot", cost = 2000, tier = 3, seconds = 6 },
	{ id = "Net5G", title = "5G modem", cost = 9000, tier = 7, seconds = 4 },
	{ id = "Fibre", title = "Fibre backpack", cost = 30000, tier = 11, seconds = 2.5 },
	{ id = "Dish", title = "Satellite dish", cost = 90000, tier = 16, seconds = 1.5 },
}
-- scoring extras; night bonuses only count after dark
Career.Attachments = {
	{ id = "Flash", title = "Flash unit", cost = 1200, tier = 2, night = 0.15, always = 0 },
	{ id = "NightVision", title = "Night-vision adapter", cost = 8000, tier = 6, night = 0.35, always = 0 },
	{ id = "Stabiliser", title = "Gimbal stabiliser", cost = 5000, tier = 5, night = 0, always = 0.08 },
}

Career.Upload = {
	FrontPage = 1.25, -- Newsroom bonus
	QueueSeconds = 2, -- per other player already uploading there
	HomeSpeed = 0.5, -- a home PC sends twice as fast
	-- public Wi-Fi: squeezed to 480p, pays less and takes longer
	WifiReward = 0.6,
	WifiSlow = 1.5,
	WifiQuality = "480p",
}

-- the best desk in your house sets the home multiplier
Career.Desks = { Desk1 = 0.10, Desk2 = 0.15, Desk3 = 0.22, Desk4 = 0.35, Desk5 = 0.50 }
Career.DishSpeed = 0.5 -- a satellite dish at home halves the sending time again
Career.DronePingSeconds = 90

-- framed photos earn Ad Revenue while you are out
Career.Frames = {
	Slots = { PictureFrame = 1, PictureFrameLarge = 2, TrophyWall = 3 },
	MaxSlots = 12,
	PerHour = 0.02, -- share of the clip's payout
	CapHours = 8,
	Rarity = { Common = 1, Uncommon = 1.5, Rare = 2.5, Legendary = 5, Scene = 1 },
}

-- `desk` is built in. `at` is only a stand-in until the city has Property_<id> markers.
Career.Properties = {
	{ id = "Studio", title = "Downtown Studio Apartment", tier = 4, cost = 8000, desk = "Desk2", garage = 1, at = { x = -130, y = 0, z = 130 } },
	{ id = "Beach", title = "Coastal Beach House", tier = 8, cost = 30000, desk = "Desk3", garage = 2, at = { x = -300, y = 0, z = 740 } },
	{ id = "Chalet", title = "Mountain Ski Chalet", tier = 12, cost = 90000, desk = "Desk4", garage = 4, at = { x = -930, y = 0, z = -930 } },
	{ id = "Bunker", title = "Secret Desert Bunker", tier = 16, cost = 220000, desk = "Desk4", garage = 6, at = { x = 960, y = 0, z = 330 } },
	{ id = "SkyVilla", title = "Sky-Island Penthouse", tier = 20, cost = 600000, desk = "Desk5", garage = 10, instant = true, at = { x = 0, y = 260, z = -250 } },
}

Career.DayNight = { PhaseSeconds = 1800, FadeSeconds = 60 }

Career.Feed = { Keep = 30, CloutPerLike = 3, MaxLikesPaid = 20 }

return Career

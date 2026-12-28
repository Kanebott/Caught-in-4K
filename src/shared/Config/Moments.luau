--[[
Timeline data for the 5 moments. Server and client both sample it (MomentPath), so
the server can score a clip without moving any part, and a replay only needs the
moment id, its start time and the camera samples.

Keys are { t, x, y, z, yaw }, relative to the moment's marker. y = height of the
model's bottom. yaw in degrees, 0 faces -Z. Phases: warning 0..hook, then action,
payoff (one of two endings) until duration.
]]

local Moments = {}

-- The five original moments are written out in full; the rest are in MoreMoments.
Moments.SeagullSandwich = {
	universe = "Street",
	district = "Downtown",
	spot = { x = 38, z = 28, yaw = 0 },
	title = "Sandwich Heist",
	mood = "Laughter",
	rarity = "Common",
	warning = "A seagull is circling...",
	duration = 20,
	hook = 6,
	payoff = 11,
	caption = "Bro lost his lunch 🥪",
	subjects = { "Seagull", "OfficeWorker" },
	actors = {
		ParkBench = { { 0, 0, 0, 1, 0 } },
		OfficeWorker = { { 0, 0, 0, 0, 0 } },
		Sandwich = { { 0, 0, 2.6, -1.2, 0 }, { 6, 0, 2.6, -1.2, 0 } },
		Seagull = {
			{ 0, 10, 12, 0, 90 }, { 1.5, 0, 13, -10, 180 }, { 3, -10, 12, 0, -90 },
			{ 4.5, 0, 12, 8, 0 }, { 6, 6, 10, -8, 140 }, { 8, 0, 3, -1.6, 180 }, { 11, 0, 3, -1.6, 180 },
		},
	},
	endings = {
		A = { -- gull escapes with lunch
			Seagull = { { 13, -5, 8, -6, 45 }, { 20, -22, 18, -14, 60 } },
			Sandwich = { { 11, 0, 3, -2, 0 }, { 13, -5, 7.5, -7, 0 }, { 20, -22, 17.5, -15, 0 } },
			OfficeWorker = { { 11, 0, 0, 0, 0 }, { 11.5, 0, 1.5, 0, 0 }, { 14, -3, 0, -4, 45 }, { 20, -8, 0, -6, 60 } },
		},
		B = { -- sandwich lands on the worker's head
			Seagull = { { 12.5, 0, 9, -1, 180 }, { 14, 0, 5.2, 0, 180 }, { 20, 0, 5.2, 0, 180 } },
			Sandwich = { { 11, 0, 3, -2, 0 }, { 12.5, 0, 8.5, -0.5, 0 }, { 13.5, 0, 5, 0, 0 } },
		},
	},
}

Moments.StreetProposal = {
	universe = "Street",
	district = "Downtown",
	spot = { x = 0, z = -22, yaw = 180 },
	title = "Street Proposal",
	mood = "Surprise",
	rarity = "Uncommon",
	warning = "Someone keeps patting their pocket...",
	duration = 22,
	hook = 7,
	payoff = 12,
	caption = "She said YES! 💍",
	subjects = { "Proposer", "Partner" },
	actors = {
		Partner = { { 0, 3, 0, 0, 90 } },
		Proposer = { { 0, -12, 0, 2, -90 }, { 4, -4, 0, 0, -90 }, { 5, -5, 0, 0, -90 }, { 6, -3, 0, 0, -90 }, { 7, -1, 0, 0, -90 } },
		RingBox = { { 0, -12, 1.8, 2, -90 }, { 6, -3, 1.8, 0, -90 }, { 7, 0, 2.2, 0, -90 } },
	},
	endings = {
		A = { -- yes: jumping hug
			Partner = { { 12, 3, 0, 0, 90 }, { 12.5, 3, 2.5, 0, 90 }, { 13, 3, 0, 0, 450 }, { 14, 1.5, 2, 0, 450 }, { 15, 0.5, 0, 0, 450 } },
			Proposer = { { 12, -1, 0, 0, -90 }, { 14, -1.5, 0, 0, -90 } },
			RingBox = { { 12, 0, 2.2, 0, -90 }, { 14, 0, 4.5, 0, -90 } },
		},
		B = { -- ring drops, both dive after it
			RingBox = { { 12, 0, 2.2, 0, -90 }, { 13, 1, 0, 3, 0 }, { 16, 3, 0, 7, 180 }, { 19, 0, 0, 8, 270 } },
			Proposer = { { 12, -1, 0, 0, -90 }, { 14, 0, 0, 3, 180 }, { 17, 2, 0, 6, 180 }, { 19, 0, 0, 7, 180 } },
			Partner = { { 12.5, 3, 0, 0, 90 }, { 15, 3, 0, 4, 135 }, { 18, 4, 0, 8, 90 } },
		},
	},
}

Moments.HeroRevolvingDoor = {
	universe = "CapeCity",
	district = "Downtown",
	spot = { x = -48, z = -156, yaw = 135 },
	title = "Captain Oops",
	mood = "Laughter",
	rarity = "Uncommon",
	warning = "A hero is in a BIG hurry...",
	duration = 21,
	hook = 5,
	payoff = 12,
	caption = "Saving the day... eventually 🚪",
	subjects = { "Hero" },
	actors = {
		RevolvingDoor = { { 0, 0, 0, 0, 0 }, { 5, 0, 0, 0, 0 }, { 8, 0, 0, 0, 540 }, { 12, 0, 0, 0, 1800 } },
		Hero = {
			{ 0, -4, 0, -26, 180 }, { 5, 0, 0, -1.5, 180 }, { 6, 1.5, 0, 0, 270 }, { 7, 0, 0, 1.5, 360 },
			{ 8, -1.5, 0, 0, 450 }, { 9, 0, 0, -1.5, 540 }, { 10, 1.5, 0, 0, 810 }, { 11, -1.5, 0, 0, 1170 }, { 12, 0, 0, 1.5, 1440 },
		},
	},
	endings = {
		A = { Hero = { { 13, 0, 1, 7, 1440 }, { 14, 0, 6, 9, 1440 }, { 16, 0, 40, 20, 1440 } } },
		B = { Hero = { { 13, 0, 5, 9, 1800 }, { 14, 0, 0, 14, 2160 }, { 21, 0, 0, 14, 2160 } } },
	},
}

Moments.RaccoonCake = {
	universe = "Street",
	district = "Downtown",
	spot = { x = -54, z = -26, yaw = -135 },
	title = "Cake Heist",
	mood = "Anger",
	rarity = "Common",
	warning = "Something is rustling near the cake...",
	duration = 21,
	hook = 6,
	payoff = 11,
	caption = "Cake thief! 🎂",
	subjects = { "Raccoon", "Chef", "PrizeCake" },
	actors = {
		CakeTable = { { 0, 0, 0, 0, 0 } },
		PrizeCake = { { 0, 0, 3, 0, 0 } },
		Chef = { { 0, 4, 0, 0, 0 }, { 6, 4, 0, 0, 0 }, { 7, 4, 1, 0, 90 } },
		Raccoon = { { 0, -14, 0, 4, -90 }, { 2, -10, 0, 5, -90 }, { 3, -10, 0, 5, -90 }, { 6, -4, 0, 0, -90 }, { 7, -1.5, 4.5, 0, -90 } },
	},
	endings = {
		A = { -- raccoon runs off with the cake
			Raccoon = { { 11, -1.5, 4.5, 0, -90 }, { 12, 0, 3, -3, 0 }, { 16, 2, 0, -14, -20 }, { 21, 12, 0, -20, -70 } },
			PrizeCake = { { 11, 0, 3, 0, 0 }, { 12, 0, 4.5, -3, 0 }, { 16, 2, 2.2, -14, 90 }, { 21, 12, 2.2, -20, 200 } },
			Chef = { { 11, 4, 1, 0, 90 }, { 13, 4, 0, -4, 0 }, { 21, 9, 0, -17, -60 } },
		},
		B = { -- cake lands on the chef
			PrizeCake = { { 11, 0, 3, 0, 0 }, { 12, 2, 8, 0, 180 }, { 13, 4, 4.6, 0, 360 } },
			Raccoon = { { 11, -1.5, 4.5, 0, -90 }, { 13, 0, 3, 0, -90 } },
			Chef = { { 13, 4, 1, 0, 90 }, { 14, 4, 0, 0, 90 } },
		},
	},
}

Moments.RobotPortal = {
	universe = "NeonFuture",
	district = "Downtown",
	spot = { x = 48, z = -156, yaw = 180 },
	title = "Waiting at the Portal",
	mood = "Sadness",
	rarity = "Rare",
	warning = "The old portal is humming again...",
	duration = 22,
	hook = 6,
	payoff = 13,
	caption = "Space friend never forgets 🤖",
	subjects = { "Robot", "Portal" },
	actors = {
		Portal = { { 0, 0, 0, -8, 180 } },
		Robot = { { 0, 0, 0, 2, 0 }, { 6, 0, 0, 2, 0 }, { 8, 0, 0, -3, 0 } },
	},
	endings = {
		A = { -- a signal comes through: joy
			Robot = { { 13, 0, 0, -3, 0 }, { 13.5, 0, 3, -3, 0 }, { 14, 0, 0, -3, 180 }, { 14.5, 0, 3, -3, 180 }, { 15, 0, 0, -3, 360 } },
		},
		B = { -- nothing today: sits down
			Robot = { { 14, 0, 0, -3, 0 }, { 16, 0, 0, -1, 180 }, { 18, 0, 0, -1, 180 } },
		},
	},
}

for _, source in { script.Parent.MoreMoments, script.Parent.ExtraMoments } do
	for id, moment in require(source) do
		Moments[id] = moment
	end
end

-- where two moments take turns on one spot; map markers may override either
for id, moment in require(script.Parent.WildMoments) do
	Moments[id] = moment
	moment.insane = moment.wild
end
-- the modeling side's set pieces (assets/InsaneMoments.luau), when they have shipped them
if game then
	local assets = game:GetService("ReplicatedStorage"):FindFirstChild("Assets")
	local module = assets and assets:FindFirstChild("InsaneMoments")
	if module and module:IsA("ModuleScript") then
		for id, moment in require(module) :: any do
			moment.wild, moment.insane = true, true
			Moments[id] = Moments[id] or moment
		end
	end
end
for _, moment in Moments do
	if moment.share then
		moment.spot = Moments[moment.share].spot
	elseif moment.site then
		-- stand-in only: the server uses the map's own free circle (CityInfo.Spots)
		local x = if moment.district == "SunsetDesert" then 1600 elseif moment.district == "SnowPeaks" then -1600 else -1700
		moment.spot = { x = x + moment.site * 90, z = if moment.district == "Coast" then 950 else 100, yaw = 0 }
	end
end

-- the older ones that are loud enough to be worth an alert
for _, id in { "SkyWhale", "BridgeClash", "BrakesGone", "SlimeSneeze", "PianoRope", "HeroLanding" } do
	Moments[id].wild = true
end

return Moments

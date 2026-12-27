--[[
The other moments from the brief. Keys are { t, x, y, z, yaw } like in Moments.
Every moment: warning (0..hook), action, then ending A or B from `payoff`.
looks[actor] = { kind, r, g, b, scale } drives the placeholder model.
]]
local list = {}

local function at(x, z, yaw, y)
	return { { 0, x, y or 0, z, yaw or 0 } }
end

local function def(id, info)
	info.duration = info.duration or 21
	info.hook = info.hook or 6
	info.payoff = info.payoff or 12
	info.endings = { A = info.A or {}, B = info.B or {} }
	info.A, info.B = nil, nil
	list[id] = info
end

-- Joy
def("ExamPass", {
	title = "Passed!", mood = "Joy", rarity = "Common", universe = "Street", district = "Downtown",
	spot = { x = -40, z = 60, yaw = 0 }, warning = "A student is staring at their phone...",
	caption = "I PASSED!!! 🎓", subjects = { "Student", "Friend" },
	looks = { Student = { "person", 90, 200, 120 }, Friend = { "person", 250, 150, 60 } },
	actors = {
		Student = { { 0, 0, 0, 0, 0 }, { 6, 0, 0, 0, 0 }, { 6.5, 0, 4, 0, 180 }, { 7, 0, 0, 0, 360 }, { 7.5, 0, 4, 0, 540 }, { 8, 0, 0, 0, 720 } },
		Friend = { { 0, 9, 0, 3, 90 }, { 6, 9, 0, 3, 90 }, { 8, 2.5, 0, 0, 90 } },
	},
	A = { Student = { { 14, 0, 3, 0, 900 }, { 15, 0, 0, 0, 1080 } }, Friend = { { 13, 2.5, 3, 0, 90 }, { 14, 2.5, 0, 0, 90 } } },
	B = { Student = { { 13, 0, 8, 0, 720 }, { 14.5, -4, 0, 0, 720 } }, Friend = { { 14.5, -3, 0, 0, 90 } } },
})
def("StreetDance", {
	title = "Universe Dance-Off", mood = "Joy", rarity = "Rare", universe = "ToonTown", district = "ToonTown",
	spot = { x = -650, z = 0, yaw = 0 }, warning = "A boombox just booted up...",
	caption = "Toons vs heroes dance-off 🕺", subjects = { "Toon", "Cape", "Toon2" },
	looks = { Toon = { "toon", 255, 90, 160 }, Toon2 = { "toon", 90, 210, 255 }, Cape = { "hero", 230, 60, 50 }, Boombox = { "box", 40, 40, 50, 1 } },
	actors = {
		Boombox = at(0, 5),
		Toon = { { 0, -10, 0, 0, -90 }, { 6, -4, 0, 0, -90 }, { 7, -4, 3, 0, 0 }, { 8, -4, 0, 0, 90 }, { 9, -4, 3, 0, 180 }, { 10, -4, 0, 0, 270 }, { 11, -4, 3, 0, 360 } },
		Cape = { { 0, 10, 0, 0, 90 }, { 6, 4, 0, 0, 90 }, { 8, 4, 0, 0, 450 }, { 10, 4, 0, 0, 810 }, { 12, 4, 0, 0, 1170 } },
		Toon2 = { { 0, 0, 0, -12, 180 }, { 7, 0, 0, -3, 180 }, { 9, 0, 4, -3, 0 }, { 11, 0, 0, -3, 180 } },
	},
	A = { Toon = { { 14, -2, 7, 0, 720 }, { 16, -4, 0, 0, 720 } }, Toon2 = { { 14, 0, 9, -3, 540 }, { 16, 0, 0, -3, 540 } }, Cape = { { 14, 2, 6, 0, 1530 }, { 16, 4, 0, 0, 1530 } } },
	B = { Cape = { { 13, 4, -1, 0, 1170 }, { 16, 4, -1, 0, 1170 } }, Toon = { { 14, 4, 2, 0, 450 }, { 16, 4, 1, 0, 450 } } },
})

-- Surprise / Awe
def("UpwardRain", {
	title = "Soup Knight", mood = "Surprise", rarity = "Rare", universe = "HauntedSide", district = "HauntedSide",
	spot = { x = -650, z = -650, yaw = 0 }, warning = "The puddles are wobbling...",
	caption = "Rain forgot which way is down ☔", subjects = { "Knight", "Drops" },
	looks = { Knight = { "person", 170, 180, 195 }, Pot = { "box", 90, 90, 100, 0.8 }, Drops = { "orb", 120, 190, 255, 1.5 } },
	actors = {
		Knight = { { 0, -12, 0, 0, -90 }, { 6, 0, 0, 0, -90 } }, Pot = { { 0, -10, 2, 0, 0 }, { 6, 2, 2, 0, 0 } },
		Drops = { { 0, 3, -3, 0, 0 }, { 6, 3, 0, 0, 0 }, { 12, 3, 16, 0, 360 } },
	},
	A = { Drops = { { 14, 2, 3, 0, 720 } }, Knight = { { 14, 0, 3, 0, 270 }, { 15, 0, 0, 0, 270 } } },
	B = { Drops = { { 17, 3, 45, 0, 900 } }, Pot = { { 13, 2, 6, 0, 0 }, { 14, 0, 4.6, 0, 180 } } },
})
def("HarborRainbow", {
	title = "Double Rainbow", mood = "Awe", rarity = "Uncommon", universe = "Street", district = "Harbor",
	spot = { x = 0, z = 700, yaw = 0 }, warning = "The clouds over the harbor are breaking...",
	caption = "Harbor looking unreal 🌈", subjects = { "Rainbow" },
	looks = { Rainbow = { "rainbow", 255, 80, 80, 1 } },
	actors = { Rainbow = { { 0, 0, -40, 30, 0 }, { 6, 0, -30, 30, 0 }, { 12, 0, 0, 30, 0 } } },
	A = { Rainbow = { { 21, 0, 4, 30, 0 } } },
	B = { Rainbow = { { 16, 0, 0, 30, 0 }, { 21, 0, -30, 30, 0 } } },
})
def("BridgeClash", {
	title = "Dragon vs Mech", mood = "Awe", rarity = "Legendary", universe = "MonsterWilds", district = "Harbor",
	spot = { x = 200, z = 650, yaw = 0 }, warning = "The bridge is shaking. Something HUGE is coming!",
	caption = "Kaiju traffic jam 🐉🤖", subjects = { "Dragon", "Mech" }, duration = 34, hook = 12, payoff = 22,
	looks = { Dragon = { "animal", 90, 190, 90, 6 }, Mech = { "person", 180, 190, 210, 5 } },
	actors = {
		Dragon = { { 0, -90, 60, 0, -90 }, { 12, -30, 8, 0, -90 }, { 15, -10, 14, 0, -90 }, { 18, -24, 6, 0, -90 }, { 21, -10, 10, 0, -90 } },
		Mech = { { 0, 90, 0, 0, 90 }, { 12, 26, 0, 0, 90 }, { 15, 12, 0, 0, 90 }, { 18, 24, 0, 0, 90 }, { 21, 12, 0, 0, 90 } },
	},
	A = { Dragon = { { 26, -60, 50, -30, -50 }, { 34, -140, 90, -80, -50 } }, Mech = { { 25, 14, 6, 0, 450 }, { 27, 14, 0, 0, 450 } } },
	B = { Mech = { { 25, 40, -2, 0, 90 }, { 34, 40, -8, 0, 90 } }, Dragon = { { 25, -6, 20, 0, -90 }, { 28, -6, 30, 0, 270 }, { 34, -6, 60, 0, 270 } } },
})

-- Heartwarming
def("SoldierHome", {
	title = "Welcome Home", mood = "Heartwarming", rarity = "Uncommon", universe = "Street", district = "Homes",
	spot = { x = -600, z = 600, yaw = 0 }, warning = "A family is waiting with a banner...",
	caption = "Home at last 🫶", subjects = { "Soldier", "Kid" },
	looks = { Soldier = { "person", 90, 110, 70 }, Kid = { "person", 255, 200, 70, 0.6 }, Parent = { "person", 190, 110, 200 } },
	actors = {
		Parent = at(2, 0, 90), Kid = { { 0, 1, 0, 2, 90 }, { 7, 1, 0, 2, 90 }, { 10, -3, 0, 0, 90 } },
		Soldier = { { 0, -22, 0, 0, -90 }, { 10, -5, 0, 0, -90 } },
	},
	A = { Kid = { { 13, -4.5, 3.5, 0, 90 }, { 17, -4.5, 3.5, 0, 450 } }, Soldier = { { 17, -5, 0, 0, 270 } } },
	B = { Parent = { { 15, -4, 0, 1.5, 90 } }, Kid = { { 14, -4, 0, -1.5, 90 }, { 15, -4, 2, -1.5, 90 }, { 16, -4, 0, -1.5, 90 } } },
})
def("VillainHelps", {
	title = "Soft-Hearted Villain", mood = "Heartwarming", rarity = "Rare", universe = "CapeCity", district = "CapeCity",
	spot = { x = 650, z = 0, yaw = 0 }, warning = "A lost kid is looking around...",
	caption = "Villains have feelings too 🦹", subjects = { "Villain", "LostKid" },
	looks = { Villain = { "hero", 90, 40, 120 }, LostKid = { "person", 100, 200, 230, 0.6 }, Mum = { "person", 240, 130, 100 } },
	actors = {
		LostKid = { { 0, 0, 0, 0, 0 }, { 8, 0, 0, 0, 0 }, { 12, 6, 0, -8, -37 } },
		Villain = { { 0, -14, 0, -6, -90 }, { 6, -2.5, 0, 0, -90 }, { 8, -2.5, -1, 0, -90 }, { 12, 3.5, 0, -8, -37 } },
		Mum = at(14, -16, 180),
	},
	A = { LostKid = { { 15, 13, 0, -16, -50 } }, Villain = { { 15, 8, 0, -12, -40 }, { 21, 0, 0, -6, 90 } } },
	B = { Mum = { { 14, 8, 0, -10, 140 } }, LostKid = { { 14, 7, 0, -9, -40 } }, Villain = { { 14, 5, 0, -9, 90 }, { 16, 5, 3, -9, 90 }, { 17, 5, 0, -9, 90 } } },
})

-- Sadness (kept gentle)
def("TwoCoffees", {
	title = "Two Coffees", mood = "Sadness", rarity = "Uncommon", universe = "Street", district = "Downtown",
	spot = { x = 70, z = 70, yaw = 0 }, warning = "An old man is buying two coffees...",
	caption = "Somebody sit with him ☕", subjects = { "OldMan", "Cups" },
	looks = { OldMan = { "person", 140, 130, 110 }, Cups = { "box", 250, 250, 240, 0.4 }, Stranger = { "person", 80, 170, 200 } },
	actors = {
		OldMan = { { 0, -10, 0, 0, -90 }, { 6, 0, -1, 0, 0 } }, Cups = { { 0, -10, 2.5, -1, 0 }, { 6, 1.5, 2, -1, 0 } },
		Stranger = at(16, 2, 90),
	},
	A = { Stranger = { { 16, 3, -1, 0, 0 } }, Cups = { { 17, 2.8, 2.5, -1, 0 } } },
	B = { OldMan = { { 15, 0, -1, 0, -30 }, { 17, 0, -1, 0, 30 }, { 19, 0, -1, 0, 0 } }, Stranger = { { 19, 6, 0, -10, 40 } } },
})

-- Fear (kept gentle)
def("BrakesGone", {
	title = "No Brakes!", mood = "Fear", rarity = "Rare", universe = "Street", district = "Downtown",
	spot = { x = -140, z = 120, yaw = 0 }, warning = "A car is squeaking downhill...",
	caption = "My heart stopped 😨", subjects = { "RunawayCar" }, hook = 5, payoff = 11,
	looks = { RunawayCar = { "car", 230, 70, 60 }, Haybale = { "box", 220, 190, 90, 3 } },
	actors = {
		Haybale = at(26, 0),
		RunawayCar = { { 0, -60, 0, 0, -90 }, { 5, -36, 0, 0, -90 }, { 7, -16, 0, 4, -105 }, { 9, 0, 0, -4, -75 }, { 11, 14, 0, 0, -90 } },
	},
	A = { RunawayCar = { { 12, 21, 0, 0, -90 } }, Haybale = { { 12, 30, 4, 0, 90 }, { 13, 33, 0, 0, 180 } } },
	B = { RunawayCar = { { 13, 24, 0, 10, -180 }, { 15, 14, 0, 14, -270 } } },
})
def("CopySteps", {
	title = "Who's Copying Me?", mood = "Fear", rarity = "Rare", universe = "HauntedSide", district = "HauntedSide",
	spot = { x = -720, z = -580, yaw = 0 }, warning = "The streetlights are flickering...",
	caption = "It copied my walk 👻", subjects = { "Walker", "Shadow" },
	looks = { Walker = { "person", 200, 120, 80 }, Shadow = { "person", 30, 25, 50, 1.25 } },
	actors = {
		Walker = { { 0, -16, 0, 0, -90 }, { 6, -2, 0, 0, -90 }, { 7, -2, 0, 0, 90 }, { 8, -2, 0, 0, -90 }, { 10, 4, 0, 0, -90 } },
		Shadow = { { 0, -28, -7, 0, -90 }, { 6, -14, -7, 0, -90 }, { 7, -14, 0, 0, -90 }, { 8, -10, 0, 0, -90 }, { 10, -4, 0, 0, -90 } },
	},
	A = { Walker = { { 15, 22, 0, 0, -90 } }, Shadow = { { 15, -4, 0, 0, -90 }, { 16, -4, 2, 0, 270 } } },
	B = { Walker = { { 13, 4, 0, 0, 90 }, { 15, 1, 0, 0, 90 } }, Shadow = { { 13, -4, 0, 0, -90 }, { 15, -2, 0, 0, -90 }, { 16, -2, 3, 0, -90 }, { 17, -2, 0, 0, -90 } } },
})

-- Suspense
def("LedgeCat", {
	title = "Ledge Cat", mood = "Suspense", rarity = "Common", universe = "Street", district = "Downtown",
	spot = { x = -130, z = -130, yaw = 0 }, warning = "Meowing from somewhere high up...",
	caption = "Nine lives, used one 🐈", subjects = { "Cat" },
	looks = { Cat = { "animal", 240, 160, 60, 0.8 }, Ledge = { "box", 170, 120, 100, 8 } },
	actors = {
		Ledge = at(0, 4),
		Cat = { { 0, -3, 16, 0, -90 }, { 6, 3, 16, 0, -90 }, { 8, 3, 16, 0, 90 }, { 9, 0, 15, -0.8, 90 }, { 10, -1, 16, 0, 90 } },
	},
	A = { Cat = { { 13, -1, 18, -1, 90 }, { 14.5, -2, 0, -4, 0 }, { 21, -10, 0, -12, 50 } } },
	B = { Cat = { { 13, -1, 14.5, -1, 0 }, { 15, -1, 14.5, -1, 0 }, { 16, -1, 16, 0, 180 } } },
})
def("PianoRope", {
	title = "Hanging by a Thread", mood = "Suspense", rarity = "Rare", universe = "ToonTown", district = "ToonTown",
	spot = { x = -560, z = -100, yaw = 0 }, warning = "That rope does not look healthy...",
	caption = "Wait for it... 🎹", subjects = { "Piano", "Mover" }, payoff = 13,
	looks = { Piano = { "box", 40, 30, 30, 3.5 }, Mover = { "toon", 250, 190, 60 } },
	actors = {
		Piano = { { 0, 0, 22, 0, 0 }, { 3, 1.5, 22, 0, 0 }, { 6, -2, 21, 0, 0 }, { 8, 2.5, 18, 0, 20 }, { 10, -2.5, 17, 0, -20 }, { 13, 0, 15, 0, 0 } },
		Mover = { { 0, -14, 0, 0, -90 }, { 10, 0, 0, 0, -90 } },
	},
	A = { Piano = { { 14, 0, 0, 0, 40 } }, Mover = { { 13.5, 7, 0, 0, -90 }, { 15, 10, 0, 0, 90 } } },
	B = { Piano = { { 14, 0, 6, 0, 0 }, { 16, 0, 9, 0, 180 }, { 18, 0, 3, 0, 360 } } },
})

-- Anger
def("ParkingFight", {
	title = "That's My Spot!", mood = "Anger", rarity = "Common", universe = "Street", district = "Downtown",
	spot = { x = 130, z = 60, yaw = 0 }, warning = "Two cars want the same spot...",
	caption = "Main character parking 🚗", subjects = { "DriverRed", "DriverBlue" },
	looks = { DriverRed = { "person", 220, 60, 50 }, DriverBlue = { "person", 50, 90, 220 }, CarRed = { "car", 220, 60, 50 }, CarBlue = { "car", 50, 90, 220 } },
	actors = {
		CarRed = { { 0, -30, 0, 6, -90 }, { 5, -10, 0, 6, -90 } }, CarBlue = { { 0, 30, 0, 6, 90 }, { 5, 10, 0, 6, 90 } },
		DriverRed = { { 0, -10, -4, 6, -90 }, { 5, -10, 0, 2, -90 }, { 6, -2, 0, 0, -90 }, { 7, -2, 1, 0, -90 }, { 8, -1.5, 0, 0, -90 }, { 9, -2.5, 1, 0, -90 } },
		DriverBlue = { { 0, 10, -4, 6, 90 }, { 5, 10, 0, 2, 90 }, { 6, 2, 0, 0, 90 }, { 8, 1.5, 1, 0, 90 }, { 10, 2.5, 0, 0, 90 } },
	},
	A = { DriverRed = { { 14, -1.2, 0, 0, -90 } }, DriverBlue = { { 14, 1.2, 0, 0, 90 }, { 15, 1.2, 2, 0, 90 }, { 16, 1.2, 0, 0, 90 } } },
	B = { DriverRed = { { 15, -10, 0, 2, 90 } }, DriverBlue = { { 15, 10, 0, 2, -90 } }, CarRed = { { 15, -10, 0, 6, -90 }, { 19, -30, 0, 6, -90 } }, CarBlue = { { 19, 30, 0, 6, 90 } } },
})

-- Gross-out (cartoon only)
def("BinBagSplit", {
	title = "Bin Bag Boom", mood = "Gross-out", rarity = "Common", universe = "Street", district = "Downtown",
	spot = { x = -150, z = 30, yaw = 0 }, warning = "That bin bag is swelling in the sun...",
	caption = "I can smell this clip 🤢", subjects = { "BinBag", "Cleaner" },
	looks = { BinBag = { "orb", 40, 45, 40, 2.5 }, Cleaner = { "person", 250, 160, 40 }, Gunk = { "orb", 140, 200, 60, 2 } },
	actors = {
		BinBag = { { 0, 0, 0, 0, 0 }, { 6, 0, 0, 0, 0 }, { 8, 0, 0.5, 0, 30 }, { 10, 0, 0, 0, -30 } },
		Cleaner = { { 0, -14, 0, 0, -90 }, { 12, -3, 0, 0, -90 } }, Gunk = at(0, 0, 0, -6),
	},
	A = { Gunk = { { 12.5, 0, 6, 0, 0 }, { 13.5, -3, 3.5, 0, 0 } }, Cleaner = { { 16, -3, 0, 0, 270 } } },
	B = { Gunk = { { 12.5, 0, 7, 0, 0 }, { 14, 5, 0, 3, 0 } }, Cleaner = { { 13, -9, 0, 0, -90 }, { 15, -11, 3, 0, -90 }, { 16, -11, 0, 0, -90 } } },
})
def("SlimeSneeze", {
	title = "Parade Sneeze", mood = "Gross-out", rarity = "Rare", universe = "MonsterWilds", district = "MonsterWilds",
	spot = { x = 0, z = -650, yaw = 0 }, warning = "The swamp beast is sniffing... ah... ah...",
	caption = "Bless you?! 🤧", subjects = { "SwampBeast", "Slime" },
	looks = { SwampBeast = { "animal", 80, 130, 60, 4 }, Slime = { "orb", 120, 230, 80, 4 }, Marcher = { "person", 230, 60, 90 }, Marcher2 = { "person", 250, 220, 70 } },
	actors = {
		SwampBeast = { { 0, -16, 0, 0, -90 }, { 6, -12, 0, 0, -90 }, { 8, -13, 2, 0, -90 }, { 10, -14, 3, 0, -90 }, { 12, -9, 0, 0, -90 } },
		Marcher = { { 0, 4, 0, -26, 180 }, { 12, 4, 0, -2, 180 } }, Marcher2 = { { 0, 9, 0, -30, 180 }, { 12, 9, 0, -5, 180 } },
		Slime = at(-10, 0, 0, -10),
	},
	A = { Slime = { { 12.3, -5, 5, 0, 0 }, { 13.5, 5, 2, -2, 0 } }, Marcher = { { 14, 8, 0, 0, 90 } }, Marcher2 = { { 14, 13, 0, -3, 90 } } },
	B = { Slime = { { 13, -5, 14, 0, 0 }, { 15, -10, 5, 0, 0 } }, Marcher = { { 21, 4, 0, 22, 180 } }, Marcher2 = { { 21, 9, 0, 19, 180 } } },
})

-- Embarrassment
def("WrongWave", {
	title = "Wasn't For You", mood = "Embarrassment", rarity = "Common", universe = "Street", district = "Downtown",
	spot = { x = 60, z = -60, yaw = 0 }, warning = "Someone is about to wave...",
	caption = "Pretend you didn't see this 🙈", subjects = { "Waver", "Stranger2" }, hook = 5, payoff = 10,
	looks = { Waver = { "person", 250, 200, 60 }, Stranger2 = { "person", 100, 100, 180 }, RealFriend = { "person", 80, 180, 120 } },
	actors = {
		Waver = { { 0, -6, 0, 0, -90 }, { 5, -6, 0, 0, -90 }, { 5.5, -6, 2, 0, -90 }, { 6, -6, 0, 0, -90 }, { 6.5, -6, 2, 0, -90 }, { 7, -6, 0, 0, -90 } },
		Stranger2 = { { 0, 16, 0, 0, 90 }, { 9, 3, 0, 0, 90 } }, RealFriend = at(-14, 0, -90),
	},
	A = { Waver = { { 12, -6, -1.6, 0, -90 }, { 16, -6, -1.6, 0, 90 } }, Stranger2 = { { 18, -12, 0, 0, 90 } } },
	B = { Waver = { { 11, -6, 0, 0, 0 }, { 15, -6, 0, -14, 0 } }, Stranger2 = { { 14, -4, 0, 0, 0 } } },
})
def("WrongStatue", {
	title = "Wrong Statue", mood = "Embarrassment", rarity = "Uncommon", universe = "CapeCity", district = "CapeCity",
	spot = { x = 700, z = -100, yaw = 0 }, warning = "The mayor is about to pull the cloth...",
	caption = "That is NOT the hero 🗿", subjects = { "Statue", "Mayor" },
	looks = { Statue = { "animal", 150, 150, 160, 2.5 }, Cloth = { "box", 180, 40, 60, 5 }, Mayor = { "person", 60, 60, 80 }, HeroGuest = { "hero", 240, 190, 40 } },
	actors = {
		Statue = at(0, 0), Cloth = { { 0, 0, 0, 0, 0 }, { 6, 0, 0, 0, 0 }, { 8, 6, 3, -2, 40 }, { 9, 9, -6, -3, 90 } },
		Mayor = { { 0, 7, 0, -3, 90 }, { 6, 7, 0, -3, 90 } }, HeroGuest = at(-9, -3, -90),
	},
	A = { HeroGuest = { { 16, -20, 0, -10, 70 } }, Mayor = { { 14, 7, -1, -3, 90 } } },
	B = { Cloth = { { 13, 0, 8, 0, 360 }, { 14, 0, 0, 0, 360 } }, Mayor = { { 14, 3, 0, -2, 90 } } },
})

-- Nostalgia
def("OldSongDance", {
	title = "Our Song", mood = "Nostalgia", rarity = "Uncommon", universe = "Street", district = "Downtown",
	spot = { x = -70, z = 100, yaw = 0 }, warning = "An old record starts to crackle...",
	caption = "Relationship goals, 50 years later 💞", subjects = { "Grandma", "Grandpa" },
	looks = { Grandma = { "person", 200, 120, 190 }, Grandpa = { "person", 120, 130, 100 }, Radio = { "box", 150, 100, 60, 1 } },
	actors = {
		Radio = at(0, 5),
		Grandma = { { 0, -8, 0, 0, -90 }, { 6, -1.3, 0, 0, -90 }, { 8, 0, 0, -1.3, 180 }, { 10, 1.3, 0, 0, 90 }, { 12, 0, 0, 1.3, 0 } },
		Grandpa = { { 0, 8, 0, 0, 90 }, { 6, 1.3, 0, 0, 90 }, { 8, 0, 0, 1.3, 0 }, { 10, -1.3, 0, 0, -90 }, { 12, 0, 0, -1.3, -180 } },
	},
	A = { Grandma = { { 15, 0, 0, 1.3, 360 }, { 17, 0, -0.8, 2.5, 360 } }, Grandpa = { { 17, 0, 0, 0, -180 } } },
	B = { Grandma = { { 14, -1.3, 0, 0, -90 }, { 18, -1.3, 0, 0, 270 } }, Grandpa = { { 14, 1.3, 0, 0, 90 }, { 18, 1.3, 0, 0, -270 } } },
})
def("RetiredHero", {
	title = "One Last Flight", mood = "Nostalgia", rarity = "Rare", universe = "CapeCity", district = "CapeCity",
	spot = { x = 580, z = 120, yaw = 0 }, warning = "An old hero is opening a dusty box...",
	caption = "The legend still got it 🦸", subjects = { "OldHero" },
	looks = { OldHero = { "hero", 60, 100, 200 }, Trunk = { "box", 130, 90, 50, 1.5 } },
	actors = {
		Trunk = at(3, 0), OldHero = { { 0, -8, 0, 0, -90 }, { 6, 0, 0, 0, -90 }, { 8, 0, -1, 0, -90 }, { 10, 0, 0, 0, 0 } },
	},
	A = { OldHero = { { 14, 0, 8, 0, 0 }, { 17, 0, 20, -10, 0 }, { 21, -20, 26, -10, 90 } } },
	B = { OldHero = { { 13, 0, 3, 0, 0 }, { 14, 0, 0, 0, 0 }, { 16, 0, -1.2, 0, 20 }, { 21, 0, -1.2, 0, 20 } } },
})

-- Hope
def("BrokenBus", {
	title = "Push It!", mood = "Hope", rarity = "Common", universe = "Street", district = "Downtown",
	spot = { x = 0, z = 140, yaw = 0 }, warning = "The bus coughed and stopped...",
	caption = "Faith in humanity restored 🚌", subjects = { "Bus", "Helper" },
	looks = { Bus = { "bus", 250, 190, 40 }, Helper = { "person", 90, 160, 230 }, Helper2 = { "person", 230, 110, 90 } },
	actors = {
		Bus = { { 0, -10, 0, 0, -90 }, { 8, -10, 0, 0, -90 }, { 10, -8, 0, 0, -90 }, { 12, -9, 0, 0, -90 } },
		Helper = { { 0, -30, 0, -2, -90 }, { 7, -20, 0, -2, -90 }, { 10, -18, 0, -2, -90 } },
		Helper2 = { { 0, -34, 0, 6, -90 }, { 8, -20, 0, 2, -90 }, { 10, -18, 0, 2, -90 } },
	},
	A = { Bus = { { 21, 24, 0, 0, -90 } }, Helper = { { 16, -6, 0, -2, -90 }, { 17, -6, 3, -2, -90 }, { 18, -6, 0, -2, -90 } }, Helper2 = { { 16, -6, 0, 2, -90 } } },
	B = { Bus = { { 15, -2, 0, 0, -90 } }, Helper = { { 15, -12, -1.2, -2, -90 } }, Helper2 = { { 15, -12, -1.2, 2, -90 } } },
})
def("Treehouse", {
	title = "Rebuild Day", mood = "Hope", rarity = "Uncommon", universe = "ToonTown", district = "ToonTown",
	spot = { x = -700, z = 110, yaw = 0 }, warning = "Neighbors are carrying planks...",
	caption = "Neighbors > everything 🌳", subjects = { "Treehouse", "Builder" },
	looks = { Treehouse = { "box", 160, 110, 60, 5 }, Builder = { "toon", 250, 200, 60 }, Builder2 = { "toon", 90, 200, 140 } },
	actors = {
		Treehouse = { { 0, 0, -3, 0, 40 }, { 6, 0, -3, 0, 40 }, { 12, 0, 6, 0, 0 } },
		Builder = { { 0, -14, 0, 0, -90 }, { 6, -4, 0, 0, -90 }, { 8, -4, 2, 0, -90 }, { 10, -4, 0, 0, -90 }, { 12, -4, 2, 0, -90 } },
		Builder2 = { { 0, 14, 0, 0, 90 }, { 6, 4, 0, 0, 90 }, { 9, 4, 2, 0, 90 }, { 12, 4, 0, 0, 90 } },
	},
	A = { Treehouse = { { 14, 0, 8, 0, 0 } }, Builder = { { 14, -4, 5, 0, 270 }, { 15, -4, 0, 0, 270 } } },
	B = { Treehouse = { { 13, 0, 7, 0, -15 }, { 15, 0, 6, 0, 0 } }, Builder2 = { { 14, 2, 0, -2, 90 } } },
})

-- Bonus moments from the brief
def("FallingTray", {
	title = "Waiter Save", mood = "Surprise", rarity = "Common", universe = "Street", district = "Downtown",
	spot = { x = 100, z = 100, yaw = 0 }, warning = "That tray is stacked way too high...",
	caption = "Reflexes: 100 🍽️", subjects = { "Waiter", "Tray" }, hook = 5, payoff = 9, duration = 17,
	looks = { Waiter = { "person", 40, 40, 50 }, Tray = { "box", 220, 220, 230, 1 } },
	actors = {
		Waiter = { { 0, -10, 0, 0, -90 }, { 5, 0, 0, 0, -90 }, { 6, 1, -1, 0, -90 } },
		Tray = { { 0, -9, 4, 0, 0 }, { 5, 1, 4, 0, 0 }, { 6, 4, 6, 0, 90 }, { 8, 6, 3, 0, 200 } },
	},
	A = { Waiter = { { 10, 5, -1, 0, -90 } }, Tray = { { 10, 6, 2, 0, 360 }, { 12, 5.5, 4, 0, 360 } } },
	B = { Tray = { { 10, 7, 0, 0, 400 } }, Waiter = { { 12, 2, -1.5, 0, -90 } } },
})
def("HatDog", {
	title = "Hat Thief", mood = "Laughter", rarity = "Common", universe = "Street", district = "Downtown",
	spot = { x = -60, z = -110, yaw = 0 }, warning = "A dog is eyeing that hat...",
	caption = "He has a new career now 🐕", subjects = { "Dog", "Performer" },
	looks = { Dog = { "animal", 170, 120, 70, 1 }, Performer = { "person", 150, 50, 180 }, Hat = { "box", 30, 30, 35, 0.6 } },
	actors = {
		Performer = { { 0, 0, 0, 0, 0 } }, Hat = { { 0, 2, 0, -3, 0 } },
		Dog = { { 0, 16, 0, -4, 90 }, { 6, 3, 0, -3, 90 } },
	},
	A = { Dog = { { 14, -8, 0, -8, 60 }, { 17, -10, 0, 8, 180 }, { 21, 14, 0, 10, -90 } }, Hat = { { 12.5, 2, 2, -3, 0 }, { 14, -9, 2, -8, 0 }, { 17, -10, 2, 7, 0 }, { 21, 13, 2, 10, 0 } }, Performer = { { 14, 0, 0, -2, 90 }, { 21, 8, 0, 8, -90 } } },
	B = { Dog = { { 14, 0.5, 0, -2, 0 }, { 15, 0.5, 2, -2, 360 } }, Hat = { { 14, 0, 5, 0, 180 } } },
})
def("JanitorPiano", {
	title = "Janitor Virtuoso", mood = "Awe", rarity = "Uncommon", universe = "Street", district = "Downtown",
	spot = { x = 90, z = -130, yaw = 0 }, warning = "The janitor keeps looking at the piano...",
	caption = "Never judge a mop 🎹", subjects = { "Janitor", "StreetPiano" },
	looks = { Janitor = { "person", 90, 100, 130 }, StreetPiano = { "box", 30, 25, 25, 3 }, Fan = { "person", 250, 130, 130 }, Fan2 = { "person", 130, 220, 150 } },
	actors = {
		StreetPiano = at(0, -2), Janitor = { { 0, -12, 0, 0, -90 }, { 6, 0, -1, 1.5, 0 }, { 8, -0.6, -1, 1.5, 0 }, { 10, 0.6, -1, 1.5, 0 } },
		Fan = { { 0, 18, 0, 8, 60 }, { 12, 6, 0, 5, 50 } }, Fan2 = { { 0, -18, 0, 9, -60 }, { 12, -6, 0, 5, -50 } },
	},
	A = { Fan = { { 14, 5, 3, 4, 50 }, { 15, 5, 0, 4, 50 } }, Fan2 = { { 15, -5, 3, 4, -50 }, { 16, -5, 0, 4, -50 } }, Janitor = { { 16, 0, 0, 2.5, 180 } } },
	B = { Janitor = { { 14, 0, 0, 2.5, 180 }, { 16, 0, -1.5, 3, 180 }, { 18, 0, 0, 3, 180 } } },
})
def("IceCreamKarma", {
	title = "Instant Karma", mood = "Laughter", rarity = "Common", universe = "Street", district = "Downtown",
	spot = { x = 120, z = -20, yaw = 0 }, warning = "Someone is sneaking past the queue...",
	caption = "Karma in 4K 🍦", subjects = { "Cutter", "IceCream" },
	looks = { Cutter = { "person", 240, 90, 40 }, IceCream = { "orb", 255, 170, 200, 0.8 }, Queuer = { "person", 90, 140, 220 }, Stall = { "box", 250, 120, 140, 4 } },
	actors = {
		Stall = at(6, 0), Queuer = at(-1, 0, -90), Cutter = { { 0, -12, 0, 4, -90 }, { 5, 1, 0, 2, -90 }, { 8, 2, 0, 0, -90 }, { 10, 1, 0, 0, 90 } },
		IceCream = { { 0, 3, 2.5, 0, 0 }, { 8, 3, 2.5, 0, 0 }, { 10, 0, 2.5, 0, 0 } },
	},
	A = { IceCream = { { 13, -1, 0, 0, 180 } }, Cutter = { { 14, 1, -1.2, 0, 90 } }, Queuer = { { 14, -1, 2, 0, -90 }, { 15, -1, 0, 0, -90 } } },
	B = { IceCream = { { 12.5, -1, 9, 0, 180 }, { 14, -3, 5, 0, 360 } }, Cutter = { { 15, -4, 0, 0, 90 } } },
})
def("RabbitShow", {
	title = "Rabbit Takeover", mood = "Laughter", rarity = "Uncommon", universe = "ToonTown", district = "ToonTown",
	spot = { x = -590, z = 100, yaw = 0 }, warning = "The hat on the magic table is wiggling...",
	caption = "Show's mine now 🐇", subjects = { "Rabbit", "Magician" },
	looks = { Rabbit = { "animal", 250, 250, 250, 0.8 }, Magician = { "toon", 60, 40, 120 }, MagicHat = { "box", 25, 25, 30, 1.2 } },
	actors = {
		MagicHat = at(0, 0), Magician = { { 0, 4, 0, 0, 0 } },
		Rabbit = { { 0, 0, -3, 0, 0 }, { 6, 0, 0, 0, 0 }, { 7, 0, 3, 0, 180 }, { 8, 0, 1, 0, 360 }, { 10, -4, 0, -2, 60 } },
	},
	A = { Rabbit = { { 13, 4, 5, 0, 360 }, { 17, 4, 4, 0, 720 } }, Magician = { { 16, 4, -1, 0, 30 } } },
	B = { Rabbit = { { 14, -8, 0, 4, 120 }, { 18, -2, 0, 10, 240 } }, Magician = { { 14, -4, 0, 1, 120 }, { 18, 0, 0, 7, 240 } } },
})
def("GoosePhotobomb", {
	title = "Goose News", mood = "Laughter", rarity = "Common", universe = "Street", district = "Harbor",
	spot = { x = -120, z = 540, yaw = 0 }, warning = "A reporter goes live. A goose is watching...",
	caption = "Breaking news: GOOSE 🪿", subjects = { "Goose", "Reporter" },
	looks = { Goose = { "bird", 235, 235, 225, 1.3 }, Reporter = { "person", 180, 40, 60 }, CameraCrew = { "person", 60, 60, 60 } },
	actors = {
		Reporter = at(0, 0), CameraCrew = at(0, -9, 180),
		Goose = { { 0, 14, 0, 3, 90 }, { 6, 4, 0, 1, 90 }, { 7, 1, 5, 1, 0 }, { 9, 1.5, 3, -1, 0 } },
	},
	A = { Goose = { { 14, 0, 4.8, 0, 0 }, { 21, 0, 4.8, 0, 360 } }, Reporter = { { 14, 0, -1, 0, 0 } } },
	B = { Goose = { { 13, -1, 3, -3, -90 }, { 21, -16, 0, -6, -90 } }, Reporter = { { 13, -2, 0, -1, 90 }, { 21, -14, 0, -5, 90 } } },
})

-- Chain reactions players (and NPCs) trigger with harmless tools. `tool` keeps them out of the schedule.
def("BananaSlip", {
	title = "Banana Slip", mood = "Laughter", rarity = "Common", universe = "Street", district = "Downtown", tool = true,
	spot = { x = 0, z = 0 }, warning = "Banana peel!", caption = "Physics 1, Human 0 🍌", subjects = { "Victim" },
	duration = 10, hook = 1, payoff = 3,
	looks = { Victim = { "person", 100, 160, 220 }, BananaPeel = { "box", 255, 220, 50, 0.5 } },
	actors = { BananaPeel = at(0, 0), Victim = { { 0, 0, 0, 4, 0 }, { 1, 0, 0, 0, 0 }, { 2, 0, 4, -2, 180 }, { 3, 0, -0.5, -4, 360 } } },
	A = { Victim = { { 6, 0, -0.5, -4, 360 }, { 7, 0, 0, -4, 360 } } },
	B = { Victim = { { 4, 0, 3, -6, 720 }, { 5, 0, 0, -7, 720 } }, BananaPeel = { { 5, 4, 3, 0, 360 }, { 6, 7, 0, 0, 720 } } },
})
def("PigeonStorm", {
	title = "Pigeon Storm", mood = "Surprise", rarity = "Uncommon", universe = "Street", district = "Downtown", tool = true,
	spot = { x = 0, z = 0 }, warning = "Coo... coo...", caption = "Pigeon government meeting 🐦", subjects = { "Pigeon", "Pigeon2", "Pigeon3" },
	duration = 11, hook = 2, payoff = 6,
	looks = { Pigeon = { "bird", 140, 140, 160, 0.6 }, Pigeon2 = { "bird", 110, 110, 130, 0.6 }, Pigeon3 = { "bird", 170, 170, 185, 0.6 } },
	actors = {
		Pigeon = { { 0, -12, 14, 0, -90 }, { 2, -1, 0, 0, -90 } }, Pigeon2 = { { 0, 12, 16, 4, 90 }, { 2.5, 1, 0, 1, 90 } },
		Pigeon3 = { { 0, 0, 18, -12, 180 }, { 3, 0, 0, -1.5, 180 } },
	},
	A = { Pigeon = { { 8, -10, 16, -8, 45 } }, Pigeon2 = { { 8, 10, 14, -10, -45 } }, Pigeon3 = { { 8, 0, 20, 10, 0 } } },
	B = { Pigeon = { { 7, 0, 5, 0, 270 }, { 9, -2, 0, 3, 450 } }, Pigeon2 = { { 7, 2, 7, 0, 450 }, { 9, 2, 0, -3, 630 } }, Pigeon3 = { { 7, -2, 6, 0, 630 }, { 9, 4, 0, 2, 810 } } },
})
def("HornScare", {
	title = "HONK!", mood = "Fear", rarity = "Common", universe = "Street", district = "Downtown", tool = true,
	spot = { x = 0, z = 0 }, warning = "Somebody has an air horn...", caption = "Soul left the body 📢", subjects = { "Scared" },
	duration = 8, hook = 1, payoff = 2.5,
	looks = { Scared = { "person", 190, 150, 90 }, Papers = { "box", 250, 250, 250, 0.7 } },
	actors = { Scared = { { 0, 0, 0, 0, 0 }, { 1, 0, 0, 0, 0 }, { 1.5, 0, 5, 0, 180 }, { 2.2, 0, 0, 0, 360 } }, Papers = { { 0, 0.8, 2.5, 0, 0 } } },
	A = { Papers = { { 3.5, 2, 9, -2, 360 }, { 6, 5, 0, -3, 720 } } },
	B = { Scared = { { 4, -6, 0, 3, 400 }, { 6, -14, 0, 8, 420 } } },
})

return list

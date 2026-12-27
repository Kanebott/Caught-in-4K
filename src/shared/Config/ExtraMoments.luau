--[[
More moments in the style of the brief: two or more per mood, street and multiverse.
Each one: warning (0..hook), action, then ending A or B from `payoff`. No gore;
scary and sad ones stay gentle.
]]
local Kit = require(script.Parent.MomentKit)
local at, go, hop, spin, shake, circle, join = Kit.at, Kit.go, Kit.hop, Kit.spin, Kit.shake, Kit.circle, Kit.join

local list = {}

-- head: id, title, mood, rarity, universe, district, x, z, warning, caption
local function def(head, info)
	local id, title, mood, rarity, universe, district, x, z, warning, caption = table.unpack(head)
	info.title, info.mood, info.rarity, info.universe, info.district = title, mood, rarity, universe, district
	info.spot = { x = x, z = z, yaw = 0 }
	info.warning, info.caption = warning, caption
	info.duration, info.hook, info.payoff = info.duration or 21, info.hook or 6, info.payoff or 12
	info.endings = { A = info.A or {}, B = info.B or {} }
	info.A, info.B = nil, nil
	list[id] = info
end

-- ── Joy ──────────────────────────────────────────────
def({ "LotteryWin", "Jackpot!", "Joy", "Uncommon", "Street", "Downtown", -100, 100, "Someone is scratching a ticket very carefully...", "Rich for exactly one day 💰" }, {
	subjects = { "Winner", "Coins" }, looks = { Winner = { "person", 70, 200, 150 }, Coins = { "orb", 255, 210, 60, 1.5 }, Kiosk = { "box", 90, 140, 220, 4 } },
	actors = { Kiosk = at(5, 0), Winner = join(at(0, 0), shake(6, 0, 0, 0.3, 4), hop(8, 0, 0, 3, 3)), Coins = join(at(0, 0, 0, -6), go(7.9, 0, 0, 9, 0, 0, -6, 7)) },
	A = { Winner = join(spin(12, 16, 0, 0, 4)), Coins = { { 14, 0, 1, 0, 0 }, { 16, 0, 0, 0, 0 } } },
	B = { Winner = join(go(12, 0, 0, 15, -12, 8), at(-12, 8)), Coins = go(12, 0, 0, 14, 14, -4, 7, 2) },
})
def({ "PuppyParade", "Puppy Parade", "Joy", "Common", "Street", "Downtown", 150, -150, "Tiny barking from around the corner...", "Daily dose of puppies 🐶" }, {
	subjects = { "Puppy", "Puppy2", "Walker" }, looks = { Puppy = { "animal", 230, 200, 150, 0.6 }, Puppy2 = { "animal", 90, 70, 60, 0.6 }, Puppy3 = { "animal", 245, 245, 240, 0.6 }, Walker = { "person", 255, 130, 170 } },
	actors = { Walker = go(0, -20, 0, 12, 0, 0), Puppy = go(0, -15, 2, 12, 5, 2), Puppy2 = go(0, -16, -2, 12, 4, -2), Puppy3 = go(0, -14, 0, 12, 6, 0) },
	A = { Walker = hop(12, 0, 0, 2, 2), Puppy = circle(12, 18, 0, 0, 5, 0, 2), Puppy2 = circle(12.5, 18, 0, 0, 3, 0, 2), Puppy3 = hop(13, 6, 0, 3, 3) },
	B = { Puppy = go(12, 5, 2, 16, 18, 14), Puppy2 = go(12, 4, -2, 16, 18, -14), Puppy3 = go(12, 6, 0, 16, -16, 12), Walker = join(shake(12, 0, 0, 1.5, 4), go(14, 0, 0, 19, 12, 8)) },
})
def({ "NeonBlockParty", "Hologram Block Party", "Joy", "Rare", "NeonFuture", "NeonFuture", 650, -650, "Bass is rising from nowhere...", "The future knows how to party 🪩" }, {
	subjects = { "Dj", "Holo", "Bot" }, looks = { Dj = { "person", 255, 60, 200 }, Holo = { "toon", 60, 240, 255 }, Bot = { "person", 180, 190, 200 }, Deck = { "box", 40, 40, 70, 3 } },
	actors = { Deck = at(0, -4), Dj = join(at(0, -7, 180), hop(6, 0, -7, 1, 6, 180)), Holo = join(at(-6, 0), hop(6, -6, 0, 3, 6)), Bot = join(at(6, 0), spin(6, 12, 6, 0, 4)) },
	A = { Holo = circle(12, 18, 0, 0, 8, 4, 2), Bot = hop(12, 6, 0, 6, 4), Dj = spin(12, 18, 0, -7, 6, 3) },
	B = { Holo = go(12, -6, 0, 14, -6, 0, 0, -8), Bot = shake(12, 6, 0, 0.6, 6), Dj = at(0, -7, 0) },
})

-- ── Laughter ─────────────────────────────────────────
def({ "UmbrellaTakeoff", "Umbrella Liftoff", "Laughter", "Uncommon", "Street", "Harbor", 60, 600, "The wind is picking up...", "Mary Poppins who? ☂️" }, {
	subjects = { "Victim", "Umbrella" }, looks = { Victim = { "person", 90, 90, 120 }, Umbrella = { "orb", 230, 60, 80, 3 } },
	actors = { Victim = join(at(0, 0), shake(6, 0, 0, 0.5, 6), go(9, 0, 0, 12, 6, 0, 0, 9)), Umbrella = join(at(0, 0, 0, 5), shake(6, 0, 0, 1, 6, 5), go(9, 0, 0, 12, 6, 0, 5, 14)) },
	A = { Victim = go(12, 6, 0, 18, 30, -8, 9, 22), Umbrella = go(12, 6, 0, 18, 30, -8, 14, 27) },
	B = { Victim = go(12, 6, 0, 13.5, 9, 0, 9, 0), Umbrella = go(12, 6, 0, 18, 24, 10, 14, 30) },
})
def({ "FrozenMascot", "Mascot Meltdown", "Laughter", "Common", "Street", "Downtown", 40, 110, "A giant hot dog mascot is waving...", "He is not paid enough 🌭" }, {
	subjects = { "Mascot" }, looks = { Mascot = { "toon", 210, 90, 60 }, Signpost = { "box", 250, 220, 60, 2 } },
	actors = { Signpost = at(8, 0), Mascot = join(hop(0, 0, 0, 1, 6), go(6, 0, 0, 9, 7, 0), shake(9, 7, 0, 0.8, 6)) },
	A = { Mascot = join(go(12, 7, 0, 13, 3, 0), { { 14, 3, -0.5, 0, 900 }, { 18, -8, -0.5, 0, 2400 } }) },
	B = { Mascot = join(spin(12, 15, 7, 0, 3), hop(15, 7, 0, 4, 3)), Signpost = { { 12.5, 8, 0, 0, 0 }, { 13.5, 11, -1, 0, 270 } } },
})
def({ "KnightAtTheATM", "Knight vs Cash Machine", "Laughter", "Uncommon", "HauntedSide", "Downtown", -160, -60, "Clanking steps approach the cash machine...", "Sir, that is not a dragon 🏧" }, {
	subjects = { "Knight", "Atm" }, looks = { Knight = { "person", 170, 180, 195 }, Atm = { "box", 60, 120, 90, 3 }, Sword = { "box", 210, 215, 230, 0.6 } },
	actors = { Atm = at(6, 0), Knight = join(go(0, -12, 0, 6, 1, 0), hop(6, 2, 0, 1, 4, -90)), Sword = join(go(0, -11, 1, 6, 2, 1, 3, 3), shake(6, 3, 1, 1, 8, 4)) },
	A = { Atm = shake(12, 6, 0, 1, 8), Knight = join(go(13, 2, 0, 18, -20, 6), at(-20, 6)), Sword = go(12, 3, 1, 18, -19, 6, 4, 4) },
	B = { Knight = { { 13, 2, -1.2, 0, -90 }, { 19, 2, -1.2, 0, -90 } }, Sword = go(12, 3, 1, 14, 0, 4, 4, 0) },
})

-- ── Surprise ─────────────────────────────────────────
def({ "FlashMob", "Flash Mob", "Surprise", "Rare", "Street", "Downtown", -30, -140, "Strangers keep checking their watches...", "Did everyone know but me?! 💃" }, {
	subjects = { "Lead", "Dancer1", "Dancer2", "Dancer3" }, looks = { Lead = { "person", 255, 80, 80 }, Dancer1 = { "person", 80, 140, 255 }, Dancer2 = { "person", 90, 200, 110 }, Dancer3 = { "person", 250, 190, 60 } },
	actors = { Lead = join(go(0, -14, 8, 6, 0, -3), hop(6, 0, -3, 3, 5, 180)), Dancer1 = join(go(0, 14, 8, 7, -6, 2), hop(7, -6, 2, 2, 4, 180)), Dancer2 = join(go(0, -16, -6, 8, 6, 2), hop(8, 6, 2, 2, 3, 180)), Dancer3 = join(go(0, 16, -8, 9, 0, 6), hop(9, 0, 6, 2, 2, 180)) },
	A = { Lead = spin(12, 17, 0, -3, 5, 4), Dancer1 = circle(12, 18, 0, 0, 8, 0, 1), Dancer2 = circle(12, 18, 0, 0, 6, 0, 1), Dancer3 = hop(12, 0, 6, 4, 4) },
	B = { Lead = hop(12, 0, -3, 2, 2), Dancer1 = go(13, -6, 2, 18, -24, 2), Dancer2 = go(13, 6, 2, 18, 24, 2), Dancer3 = go(13, 0, 6, 18, 0, 24) },
})
def({ "VendingJackpot", "Vending Machine Overload", "Surprise", "Common", "Street", "Downtown", 110, -90, "The vending machine is rumbling...", "Paid for one, got fifty 🥤" }, {
	subjects = { "Buyer", "Machine" }, looks = { Buyer = { "person", 120, 120, 200 }, Machine = { "box", 220, 50, 60, 4 }, Cans = { "orb", 80, 200, 240, 2 } },
	actors = { Machine = join(at(0, -3), shake(6, 0, -3, 0.6, 12)), Buyer = join(go(0, -10, 2, 5, 0, 2), at(0, 2)), Cans = at(0, -3, 0, -5) },
	A = { Cans = join(go(12, 0, -2, 13, 0, 3, 2, 0), go(13.5, 0, 3, 17, 4, 8)), Buyer = hop(12.5, -4, 3, 3, 3) },
	B = { Cans = go(12, 0, -2, 12.6, 0, 2, 3, 4), Buyer = { { 13, 0, 0, 5, 0 }, { 14, 0, -1.2, 8, 0 } } },
})
def({ "UfoHello", "Tiny Visitor", "Surprise", "Legendary", "NeonFuture", "Downtown", 60, 160, "🚨 Something is coming down from the sky!", "First contact and I got it 🛸" }, {
	duration = 30, hook = 10, payoff = 19, subjects = { "Saucer", "Alien" }, looks = { Saucer = { "box", 180, 190, 210, 6 }, Alien = { "toon", 110, 240, 120 }, Beam = { "box", 120, 255, 220, 2 } },
	actors = { Saucer = join({ { 0, 40, 90, -20, 0 }, { 10, 0, 26, 0, 360 }, { 19, 0, 24, 0, 900 } }), Beam = join(at(0, 0, 0, -12), { { 12, 0, -12, 0, 0 }, { 13, 0, 10, 0, 180 } }), Alien = join(at(0, 0, 0, -12), { { 13, 0, 22, 0, 0 }, { 16, 0, 0, 0, 360 } }) },
	A = { Alien = join(shake(19, 0, 0, 1.2, 8), hop(23, 0, 0, 4, 3)), Saucer = circle(20, 30, 0, 0, 10, 24, 2) },
	B = { Alien = { { 21, 0, 0, 0, 0 }, { 23, 0, 24, 0, 720 } }, Saucer = { { 23, 0, 24, 0, 900 }, { 26, -60, 90, -40, 1600 } }, Beam = { { 20, 0, -12, 0, 0 } } },
})

-- ── Awe ──────────────────────────────────────────────
def({ "SkyWhale", "The Sky Whale", "Awe", "Legendary", "MonsterWilds", "MonsterWilds", -80, -640, "🚨 A shadow as big as a street is drifting in!", "Sky puppy the size of a mall 🐋" }, {
	duration = 32, hook = 10, payoff = 20, subjects = { "Whale" }, looks = { Whale = { "animal", 80, 130, 210, 10 } },
	actors = { Whale = { { 0, -140, 70, 0, -90 }, { 10, -50, 35, 0, -90 }, { 20, 0, 24, 0, -90 } } },
	A = { Whale = { { 23, 0, 45, 0, 180 }, { 26, 0, 24, 0, 270 }, { 32, 110, 80, 0, -90 } } },
	B = { Whale = { { 24, 10, 10, 0, -90 }, { 27, 20, 10, 0, -90 }, { 32, 130, 60, -30, -110 } } },
})
def({ "HeroLanding", "Superhero Landing", "Awe", "Rare", "CapeCity", "CapeCity", 700, 80, "A streak of light is circling overhead...", "The landing though 💥" }, {
	hook = 7, payoff = 11, subjects = { "Hero" }, looks = { Hero = { "hero", 230, 180, 40 }, Dust = { "orb", 190, 170, 150, 6 } },
	actors = { Hero = join(circle(0, 7, 0, 0, 30, 45, 1.5), { { 9, 0, 0, 0, 0 } }), Dust = join(at(0, 0, 0, -8), { { 8.9, 0, -8, 0, 0 }, { 9.3, 0, 0, 0, 90 } }) },
	A = { Hero = { { 13, 0, 0, 0, 180 }, { 14, 0, 12, 0, 540 }, { 18, 0, 80, -30, 900 } }, Dust = { { 14, 0, -8, 0, 0 } } },
	B = { Hero = join(shake(12, 0, 0, 0.6, 6), hop(16, 0, 0, 2, 2)), Dust = { { 14, 0, -8, 0, 0 } } },
})
def({ "FireworkShow", "Harbor Fireworks", "Awe", "Uncommon", "Street", "Harbor", -220, 650, "A boat is loading long tubes...", "Sound on 🎆" }, {
	subjects = { "Rocket", "Rocket2" }, looks = { Rocket = { "orb", 255, 90, 90, 4 }, Rocket2 = { "orb", 90, 170, 255, 4 }, Boat = { "box", 150, 90, 60, 6 } },
	actors = { Boat = go(0, -24, 0, 5, 0, 0), Rocket = join(at(0, 0, 0, 2), go(6, 0, 0, 9, -8, -10, 2, 40)), Rocket2 = join(at(0, 0, 0, 2), go(8, 0, 0, 11, 9, -10, 2, 46)) },
	A = { Rocket = circle(12, 18, -8, -10, 10, 40, 2), Rocket2 = circle(12, 18, 9, -10, 10, 46, 2) },
	B = { Rocket = go(12, -8, -10, 14, -8, -10, 40, 2), Rocket2 = spin(12, 18, 9, -10, 8, 46) },
})

-- ── Heartwarming ─────────────────────────────────────
def({ "UmbrellaShare", "Shared Umbrella", "Heartwarming", "Common", "Street", "Downtown", -60, 140, "A small cloud is following one person...", "Faith restored ☔" }, {
	subjects = { "Soaked", "Kind" }, looks = { Soaked = { "person", 100, 110, 160 }, Kind = { "person", 250, 170, 80 }, Cloud = { "orb", 120, 130, 150, 4 }, Brolly = { "orb", 90, 200, 120, 3 } },
	actors = { Soaked = at(0, 0), Cloud = join(go(0, 14, -10, 6, 0, 0, 12, 9)), Kind = join(go(0, -18, 4, 11, -2.2, 0), at(-2.2, 0)), Brolly = go(0, -18, 4, 11, -1.1, 0, 5, 5.5) },
	A = { Cloud = go(13, 0, 0, 17, 20, -12, 9, 14), Soaked = hop(14, 0, 0, 2, 2), Kind = hop(14.5, -2.2, 0, 2, 2) },
	B = { Soaked = go(13, 0, 0, 20, 16, 6), Kind = go(13, -2.2, 0, 20, 13.8, 6), Brolly = go(13, -1.1, 0, 20, 14.9, 6, 5.5, 5.5), Cloud = go(13, 0, 0, 20, 15, 6, 9, 9) },
})
def({ "MonsterReunion", "Lost Little Monster", "Heartwarming", "Rare", "MonsterWilds", "MonsterWilds", 120, -620, "A tiny roar, then another, very far away...", "Big guy found their baby 🥹" }, {
	subjects = { "Baby", "Parent" }, looks = { Baby = { "animal", 150, 220, 120, 0.8 }, Parent = { "animal", 90, 170, 80, 4 } },
	actors = { Baby = join(at(0, 0), hop(3, 0, 0, 1, 3)), Parent = join(go(0, -50, 0, 12, -9, 0), at(-9, 0, -90)) },
	A = { Baby = join(go(12, 0, 0, 14, -5, 0), hop(14, -5, 0, 5, 3)), Parent = spin(15, 19, -9, 0, 1) },
	B = { Baby = join(go(12, 0, 0, 13.5, 6, 6), at(6, 6)), Parent = { { 14, -9, 0, 0, -90 }, { 17, 1, 0, 5, -110 } } },
})

-- ── Sadness (gentle) ─────────────────────────────────
def({ "LostBalloon", "The Lost Balloon", "Sadness", "Common", "Street", "Downtown", 140, 140, "A kid is holding a balloon very loosely...", "Nobody talk to me 🎈" }, {
	subjects = { "Kid", "Balloon" }, looks = { Kid = { "person", 90, 180, 230, 0.6 }, Balloon = { "orb", 240, 60, 70, 2 }, Grown = { "person", 150, 110, 80 } },
	actors = { Kid = join(go(0, -10, 0, 5, 0, 0), at(0, 0)), Balloon = join(go(0, -10, 0, 5, 0, 0, 5, 5), shake(5, 0, 0, 0.4, 2, 5), go(7, 0, 0, 12, 3, -4, 5, 22)), Grown = at(12, 2, 90) },
	A = { Balloon = go(12, 3, -4, 20, 14, -16, 22, 55), Kid = { { 13, 0, -0.8, 0, 0 } } },
	B = { Grown = go(12, 12, 2, 14, 2, 0), Balloon = go(12, 3, -4, 16, 0, 0, 22, 5), Kid = hop(16, 0, 0, 2, 3) },
})
def({ "MeltedSculpture", "Melting Masterpiece", "Sadness", "Uncommon", "Street", "Harbor", -60, 560, "An artist is finishing an ice sculpture at noon...", "Hours of work, gone 🧊" }, {
	subjects = { "Artist", "Sculpture" }, looks = { Artist = { "person", 60, 60, 70 }, Sculpture = { "animal", 190, 235, 255, 3 }, Puddle = { "box", 140, 200, 255, 4 } },
	actors = { Sculpture = join(at(0, 0), { { 6, 0, 0, 0, 0 }, { 12, 0, -2.5, 0, 8 } }), Puddle = join(at(0, 0, 0, -4), { { 6, 0, -4, 0, 0 }, { 12, 0, -3, 0, 0 } }), Artist = join(at(5, 0, 90), shake(7, 5, 0, 0.3, 4)) },
	A = { Sculpture = { { 17, 0, -8, 0, 20 } }, Artist = { { 14, 5, -1.3, 0, 90 } } },
	B = { Artist = join(go(12, 5, 0, 13, 2, 3), hop(15, 2, 3, 2, 2, 45)), Sculpture = { { 13, 0, -2.5, 0, 190 } } },
})

-- ── Fear (gentle) ────────────────────────────────────
def({ "PeekingPumpkin", "The Pumpkin Follows", "Fear", "Uncommon", "HauntedSide", "HauntedSide", -580, -700, "A pumpkin was not there a second ago...", "It moved. IT MOVED. 🎃" }, {
	subjects = { "Pumpkin", "Passer" }, looks = { Pumpkin = { "orb", 255, 140, 30, 2.5 }, Passer = { "person", 80, 160, 150 } },
	actors = { Passer = join(go(0, -18, 0, 6, -4, 0), go(6, -4, 0, 7, -4, 0.1), go(8, -4, 0, 12, 8, 0)), Pumpkin = { { 0, -24, 0, 0, 0 }, { 6, -24, 0, 0, 0 }, { 6.2, -10, 0, 0, 0 }, { 8, -10, 0, 0, 0 }, { 8.2, -2, 0, 0, 0 }, { 10, -2, 0, 0, 0 }, { 10.2, 4, 0, 0, 0 } } },
	A = { Passer = go(12, 8, 0, 16, 34, 0), Pumpkin = hop(12, 4, 0, 4, 5) },
	B = { Passer = { { 13, 8, 0, 0, 90 }, { 19, 8, 0, 0, 90 } }, Pumpkin = join(go(12, 4, 0, 14, 6.5, 0), spin(14, 19, 6.5, 0, 2)) },
})
def({ "ElevatorDrones", "Drone Swarm", "Fear", "Rare", "NeonFuture", "NeonFuture", 580, -580, "Red lights are blinking in formation...", "I for one welcome them 🤖" }, {
	subjects = { "DroneA", "DroneB", "Citizen" }, looks = { DroneA = { "orb", 230, 50, 60, 2 }, DroneB = { "orb", 230, 50, 60, 2 }, DroneC = { "orb", 230, 50, 60, 2 }, Citizen = { "person", 100, 90, 180 } },
	actors = { Citizen = join(at(0, 0), shake(8, 0, 0, 0.3, 8)), DroneA = join(go(0, -30, -20, 6, -10, 0, 25, 8), circle(6, 12, 0, 0, 10, 7, 1)), DroneB = join(go(0, 30, -20, 6, 10, 0, 25, 8), circle(6, 12, 0, 0, 10, 9, 1.2)), DroneC = join(go(0, 0, 30, 6, 0, 10, 25, 8), circle(6, 12, 0, 0, 8, 5, 1.5)) },
	A = { DroneA = go(14, 0, -6, 17, -3, -2, 8, 6), DroneB = go(14, 0, -6, 17, 3, -2, 8, 6), Citizen = hop(16, 0, 0, 3, 3) },
	B = { Citizen = go(12, 0, 0, 17, 0, 26), DroneA = go(12, 0, -6, 18, -4, 22, 8, 8), DroneB = go(12, 0, -6, 18, 4, 22, 8, 8), DroneC = go(12, 0, -6, 18, 0, 20, 8, 10) },
})

-- ── Suspense ─────────────────────────────────────────
def({ "WindowCleaner", "Window Washer Wobble", "Suspense", "Uncommon", "Street", "Downtown", -170, -150, "A window cleaner's platform just creaked...", "Held my breath the whole time 😬" }, {
	payoff = 13, subjects = { "Cleaner" }, looks = { Cleaner = { "person", 250, 210, 50 }, Platform = { "box", 130, 130, 140, 4 } },
	actors = { Platform = { { 0, 0, 24, 0, 0 }, { 6, 0, 24, 0, 0 }, { 8, 1, 22, 0, 25 }, { 10, -1, 21, 0, -25 }, { 12, 0, 20, 0, 30 } }, Cleaner = { { 0, 0, 28, 0, 0 }, { 6, 0, 28, 0, 0 }, { 8, 3, 25, 0, 40 }, { 10, -3, 24, 0, -40 }, { 12, 2, 23, 0, 40 } } },
	A = { Platform = { { 15, 0, 1, 0, 0 } }, Cleaner = { { 15, 0, 5, 0, 0 }, { 16, -5, 0, 0, -90 } } },
	B = { Platform = { { 14, 0, 24, 0, 0 } }, Cleaner = { { 14, 0, 28, 0, 0 }, { 15, 0, 29, 0, 360 } } },
})
def({ "DominoRun", "Domino Masterpiece", "Suspense", "Rare", "ToonTown", "ToonTown", -640, 180, "A toon is placing the very last domino...", "ONE SHOT 🁫" }, {
	payoff = 13, subjects = { "Builder", "Domino", "LastDomino" }, looks = { Builder = { "toon", 90, 220, 180 }, Domino = { "box", 250, 250, 250, 1.5 }, LastDomino = { "box", 40, 40, 50, 3 } },
	actors = { Builder = join(at(-8, 2), shake(3, -8, 2, 0.15, 10)), Domino = join(at(-6, 0), { { 9, -6, 0, 0, 0 }, { 13, 6, 0, 0, 720 } }), LastDomino = at(9, 0) },
	A = { LastDomino = { { 14, 10, 0, 0, 90 } }, Builder = hop(14, -8, 2, 4, 4), Domino = { { 15, 8, 0, 0, 720 } } },
	B = { Domino = { { 14, 7, 0, 3, 900 } }, Builder = { { 14, -8, 0, 2, 0 }, { 15, -8, -1.4, 2, 0 } }, LastDomino = shake(13.5, 9, 0, 0.3, 6) },
})

-- ── Anger ────────────────────────────────────────────
def({ "ChessRage", "Board Flip", "Anger", "Common", "Street", "Downtown", -110, -10, "That chess game has been tense for an hour...", "Sore loser speedrun ♟️" }, {
	subjects = { "Loser", "Winner2", "Board" }, looks = { Loser = { "person", 190, 60, 60 }, Winner2 = { "person", 70, 130, 90 }, Board = { "box", 60, 50, 40, 2 } },
	actors = { Loser = join(at(-3, 0, -90), shake(6, -3, 0, 0.4, 8)), Winner2 = at(3, 0, 90), Board = join(at(0, 0, 0, 2), { { 8, 0, 2, 0, 0 }, { 9.5, -1, 8, -2, 360 }, { 11, -2, 0, -5, 540 } }) },
	A = { Loser = join(go(12, -3, 0, 18, -22, 4), at(-22, 4)), Winner2 = hop(12.5, 3, 0, 2, 3) },
	B = { Loser = { { 13, -3, -1.4, -3, 200 } }, Winner2 = go(12, 3, 0, 14, -1, -4), Board = { { 16, 0, 2, 0, 720 } } },
})
def({ "SeagullMob", "Seagulls vs Fish Stand", "Anger", "Uncommon", "Street", "Harbor", 120, 540, "The gulls are lining up on the rail...", "They unionized 🐟" }, {
	subjects = { "Vendor", "GullA", "GullB" }, looks = { Vendor = { "person", 60, 110, 170 }, GullA = { "bird", 245, 245, 250 }, GullB = { "bird", 230, 230, 240 }, FishStand = { "box", 170, 110, 70, 4 } },
	actors = { FishStand = at(0, 0), Vendor = join(at(0, 4), shake(7, 0, 4, 2, 8)), GullA = join(at(-10, -4, -90, 5), go(6, -10, -4, 8, 0, 0, 5, 5), circle(8, 12, 0, 0, 5, 6, 1)), GullB = join(at(10, -4, 90, 5), go(6, 10, -4, 9, 0, 0, 5, 6), circle(9, 12, 0, 0, 6, 7, 1)) },
	A = { Vendor = go(12, 0, 4, 18, 0, 22), GullA = go(12, 5, 0, 14, 0, 0, 6, 4), GullB = go(12, 6, 0, 14, 1, 1, 7, 4) },
	B = { GullA = go(12, 5, 0, 17, 36, -10, 6, 20), GullB = go(12, 6, 0, 17, -36, -10, 7, 20), Vendor = hop(13, 0, 4, 2, 4) },
})

-- ── Gross-out (cartoon) ──────────────────────────────
def({ "PieContest", "Pie Contest Splat", "Gross-out", "Uncommon", "ToonTown", "ToonTown", -700, -120, "The pie eating contest is down to two...", "Seconds? Absolutely not 🥧" }, {
	subjects = { "EaterA", "EaterB", "Pie" }, looks = { EaterA = { "toon", 250, 120, 120 }, EaterB = { "toon", 120, 160, 250 }, Pie = { "box", 240, 190, 110, 1.5 }, Bench = { "box", 150, 100, 60, 4 } },
	actors = { Bench = at(0, -2), EaterA = join(at(-4, 1), hop(6, -4, 1, 0.5, 6)), EaterB = join(at(4, 1), hop(6, 4, 1, 0.5, 6)), Pie = join(at(0, -2, 0, 4), { { 10, 0, 4, -2, 0 }, { 12, 0, 12, -2, 720 } }) },
	A = { Pie = { { 13, -4, 5, 1, 900 } }, EaterB = hop(13, 4, 1, 3, 3) },
	B = { Pie = { { 13, 4, 5, 1, 900 } }, EaterA = hop(13, -4, 1, 3, 3) },
})
def({ "SewerBurp", "Manhole Burp", "Gross-out", "Common", "Street", "Downtown", 20, -100, "The manhole cover is wobbling...", "The city said excuse me 🕳️" }, {
	subjects = { "Cover", "Unlucky" }, looks = { Cover = { "box", 90, 90, 95, 2 }, Gas = { "orb", 160, 210, 70, 4 }, Unlucky = { "person", 240, 240, 245 } },
	actors = { Cover = join(at(0, 0), shake(6, 0, 0, 0.3, 12)), Gas = at(0, 0, 0, -8), Unlucky = join(go(0, -14, 0, 11, -1, 0), at(-1, 0)) },
	A = { Cover = { { 13, 0, 14, 0, 540 }, { 14, 0, 0, 0, 720 } }, Gas = { { 12.5, 0, 1, 0, 0 }, { 14, 0, 6, 0, 180 } }, Unlucky = { { 13.5, -1, 8, 0, 360 }, { 15, -7, 0, 0, 720 } } },
	B = { Gas = { { 13, 0, 0, 0, 0 }, { 16, 0, 10, 0, 360 } }, Unlucky = join(go(12.5, -1, 0, 15, -16, 4), shake(15, -16, 4, 0.4, 6)) },
})

-- ── Embarrassment ────────────────────────────────────
def({ "LiveMicFail", "Hot Mic Singer", "Embarrassment", "Uncommon", "Street", "Downtown", -20, 90, "Someone thinks the street mic is off...", "The mic was ON 🎤" }, {
	subjects = { "Singer" }, looks = { Singer = { "person", 180, 80, 200 }, Mic = { "box", 30, 30, 30, 0.5 }, Crowd1 = { "person", 90, 140, 200 }, Crowd2 = { "person", 200, 140, 90 } },
	actors = { Mic = at(0, -1, 0, 3), Singer = join(at(0, 0), hop(6, 0, 0, 1, 6)), Crowd1 = go(4, -20, -10, 12, -5, -8), Crowd2 = go(5, 20, -10, 12, 5, -8) },
	A = { Singer = join({ { 13, 0, 0, 0, 180 } }, go(13, 0, 0, 16, 0, 20)) },
	B = { Singer = spin(12, 16, 0, 0, 3), Crowd1 = hop(13, -5, -8, 2, 4, 180), Crowd2 = hop(13.5, 5, -8, 2, 4, 180) },
})
def({ "RobotWrongGuest", "Butler Bot Mix-Up", "Embarrassment", "Common", "NeonFuture", "Downtown", 160, 40, "A butler robot is scanning faces...", "Happy birthday, stranger 🎂" }, {
	subjects = { "Butler", "Stranger" }, looks = { Butler = { "person", 200, 205, 215 }, Stranger = { "person", 90, 100, 110 }, Gift = { "box", 255, 90, 160, 1.5 } },
	actors = { Stranger = at(0, 0), Butler = join(go(0, -16, 0, 8, -3, 0), at(-3, 0, -90)), Gift = join(go(0, -15, 0, 8, -1.8, 0, 3, 3)) },
	A = { Stranger = join(shake(12, 0, 0, 0.5, 4), go(14, 0, 0, 19, 20, 0)), Butler = go(14, -3, 0, 20, 17, 0), Gift = go(14, -1.8, 0, 20, 18.2, 0, 3, 3) },
	B = { Gift = { { 13, 0, 3, 0, 0 } }, Stranger = hop(14, 0, 0, 2, 3, 90), Butler = { { 14, -3, 0, 0, -90 }, { 15, -3, -1.4, 0, -90 } } },
})

-- ── Nostalgia ────────────────────────────────────────
def({ "IceCreamTruck", "The Old Ice Cream Truck", "Nostalgia", "Common", "Street", "Homes", -540, 640, "A familiar jingle, very faint...", "Childhood just drove by 🍦" }, {
	subjects = { "Truck", "Grown1", "Grown2" }, looks = { Truck = { "bus", 250, 190, 210 }, Grown1 = { "person", 100, 120, 90 }, Grown2 = { "person", 140, 90, 110 } },
	actors = { Truck = join(go(0, -50, 0, 8, 0, 0), at(0, 0, -90)), Grown1 = join(go(0, 20, 8, 11, 2, 6), at(2, 6)), Grown2 = join(go(0, -20, 10, 11, -4, 6), at(-4, 6)) },
	A = { Grown1 = hop(12, 2, 6, 2, 4), Grown2 = hop(12.5, -4, 6, 2, 4) },
	B = { Truck = go(12, 0, 0, 17, 45, 0), Grown1 = go(12.5, 2, 6, 19, 34, 4), Grown2 = go(12.5, -4, 6, 19, 28, 6) },
})
def({ "ArcadeChampion", "The Champion Returns", "Nostalgia", "Rare", "Street", "Downtown", -190, 70, "An old player cracks their knuckles at the cabinet...", "Still holds the high score 🕹️" }, {
	subjects = { "Veteran", "Cabinet" }, looks = { Veteran = { "person", 110, 100, 130 }, Cabinet = { "box", 130, 70, 220, 4 }, Kid1 = { "person", 250, 200, 80, 0.7 }, Kid2 = { "person", 90, 210, 200, 0.7 } },
	actors = { Cabinet = at(0, -3), Veteran = join(go(0, -12, 2, 5, 0, 0), shake(6, 0, 0, 0.3, 12)), Kid1 = join(go(3, -20, 8, 11, -5, 2), at(-5, 2)), Kid2 = join(go(3, 20, 8, 11, 5, 2), at(5, 2)) },
	A = { Veteran = hop(12, 0, 0, 3, 3), Kid1 = hop(12.5, -5, 2, 3, 4), Kid2 = hop(13, 5, 2, 3, 4) },
	B = { Veteran = { { 13, 0, -1, 0, 0 } }, Kid1 = go(14, -5, 2, 16, -1.5, 1), Cabinet = shake(12, 0, -3, 0.2, 6) },
})

-- ── Hope ─────────────────────────────────────────────
def({ "FirstFlight", "First Flight", "Hope", "Uncommon", "CapeCity", "CapeCity", 640, -140, "A kid in a homemade cape is staring at the sky...", "Never stop trying 🦸" }, {
	subjects = { "Junior", "Mentor" }, looks = { Junior = { "hero", 250, 140, 40 }, Mentor = { "hero", 60, 110, 220 } },
	actors = { Mentor = at(6, 0, 90), Junior = join(at(0, 0), go(6, 0, 0, 8, -6, 0), go(8, -6, 0, 10, 2, 0, 0, 5), go(10, 2, 0, 11.5, 5, 0, 5, 0)) },
	A = { Junior = join(go(12, 5, 0, 14, -5, 0), { { 16, 0, 10, 0, 0 }, { 19, 6, 16, -6, 180 } }), Mentor = hop(16, 6, 0, 3, 4, 90) },
	B = { Mentor = { { 13, 3, 0, 0, 90 } }, Junior = join({ { 13, 5, 0, 0, -90 } }, hop(14, 3, 0, 2, 4, -90)) },
})
def({ "FirstSprout", "Garden in the Cracks", "Hope", "Common", "Street", "Homes", -660, 560, "Neighbors are carrying watering cans...", "It started with one seed 🌱" }, {
	subjects = { "Gardener", "Sprout" }, looks = { Gardener = { "person", 80, 170, 90 }, Helper = { "person", 230, 130, 70 }, Sprout = { "animal", 90, 200, 80, 2 } },
	actors = { Sprout = join(at(0, 0, 0, -5), { { 6, 0, -5, 0, 0 }, { 12, 0, -2, 0, 40 } }), Gardener = join(go(0, -12, 0, 5, -3, 0), shake(6, -3, 0, 0.3, 8)), Helper = join(go(0, 12, 4, 9, 3, 0), at(3, 0, 90)) },
	A = { Sprout = { { 16, 0, 1, 0, 180 } }, Gardener = hop(15, -3, 0, 2, 3, -90), Helper = hop(15.5, 3, 0, 2, 3, 90) },
	B = { Sprout = { { 13, 0, -1, 0, 60 }, { 18, 0, 0, 0, 200 } }, Helper = go(12, 3, 0, 15, 1, 4) },
})

return list

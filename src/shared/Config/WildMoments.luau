--[[
The over-the-top ones, and more for every corner of the map. `wild` moments are the
announced ones: countdown, map pin, alerts. Each happens either where an older
moment does (`share`) or on one of the map's free circles (`site`, CityInfo.Spots).
`fx` is a timeline of effects { t, effect, x, y, z, shake?, ending? }.
]]
local Kit = require(script.Parent.MomentKit)
local at, go, hop, spin, shake, circle, join = Kit.at, Kit.go, Kit.hop, Kit.spin, Kit.shake, Kit.circle, Kit.join

local list = {}

local HIDDEN = -60 -- under the ground, until its moment comes

-- not there until t, then at (x, y, z); add more keys after it with join
local function appear(t: number, x: number, y: number, z: number, yaw: number?)
	return { { 0, x, HIDDEN, z, yaw or 0 }, { t - 0.05, x, HIDDEN, z, yaw or 0 }, { t, x, y, z, yaw or 0 } }
end

local function key(t: number, x: number, y: number, z: number, yaw: number?)
	return { { t, x, y, z, yaw or 0 } }
end

-- there until t, then gone
local function vanish(t: number, x: number, y: number, z: number, yaw: number?)
	return { { t, x, y, z, yaw or 0 }, { t + 0.05, x, HIDDEN, z, yaw or 0 } }
end

local function person(n: number, r: number, g: number, b: number, scale: number?)
	return { "person", r, g, b, scale, model = string.format("Person_%02d", n) }
end

-- head: id, title, mood, rarity, universe, district, warning, caption
local function def(head, info)
	local id, title, mood, rarity, universe, district, warning, caption = table.unpack(head)
	info.title, info.mood, info.rarity, info.universe, info.district = title, mood, rarity, universe, district
	info.warning, info.caption = warning, caption
	info.duration, info.hook, info.payoff = info.duration or 22, info.hook or 6, info.payoff or 13
	info.endings = { A = info.A or {}, B = info.B or {} }
	info.A, info.B = nil, nil
	-- split the short form into the shared rows: effects (each ending has its own) and shakes
	info.effects, info.shake = {}, {}
	for _, row in info.fx or {} do
		local into = if row.ending then info.endings[row.ending] else info
		into.effects = into.effects or {}
		table.insert(into.effects, { row[1], row[2], row[3], row[4], row[5] })
		if row.shake then
			into.shake = into.shake or {}
			table.insert(into.shake, { row[1], row.shake, 0.5 })
		end
	end
	info.fx = nil
	list[id] = info
end

-- ── Homes ────────────────────────────────────────────
def({ "UfoAbduction", "UFO Takes a Kid!", "Awe", "Legendary", "Street", "Homes", "The porch lights are flickering and something is humming...", "Best sleepover story EVER 🛸" }, {
	wild = true, share = "SoldierHome",
	subjects = { "Kid", "Ship" },
	looks = { Kid = { "person", 255, 200, 70, 0.7 }, Ship = { "saucer", 170, 185, 205 }, Ray = { "ray", 120, 255, 170 }, Parent = person(4, 190, 110, 200), House = { "house", 240, 215, 180 } },
	actors = {
		House = at(0, -16),
		Ship = join(appear(2, 40, 34, -30), key(6, 0, 20, 0), key(22, 0, 20, 0)),
		Ray = join(appear(6.5, 0, 0, 0)),
		Kid = join(at(0, 0), key(7, 0, 0, 0), key(12.5, 0, 16, 0, 720)),
		Parent = join(at(-12, -8, 90), key(7, -12, 0, -8, 90), go(7.1, -12, -8, 10, -4, -1)),
	},
	A = { -- beamed back down, waving
		Kid = { { 15, 0, 17, 0, 0 }, { 18, 0, 0, 0, 0 }, { 18.5, 0, 3, 0, 0 }, { 19, 0, 0, 0, 0 } },
		Ship = { { 18.5, 0, 20, 0, 0 }, { 20, 0, 24, 0, 0 }, { 22, -50, 70, -40, 0 } },
		Ray = vanish(18.5, 0, 0, 0),
		Parent = hop(18, -4, -1, 2, 3, 90),
	},
	B = { -- off to see space
		Kid = vanish(14, 0, 17, 0),
		Ray = vanish(14, 0, 0, 0),
		Ship = { { 15, 0, 20, 0, 0 }, { 16, 0, 16, 0, 0 }, { 17.5, 30, 90, -40, 0 } },
		Parent = shake(14, -4, -1, 1, 8),
	},
	fx = { { 6.5, "VFX_Electric", 0, 2, 0, shake = 0.3 }, { 13, "VFX_Sparkle", 0, 17, 0 }, { 16.5, "VFX_Shock", 0, 18, 0, shake = 0.6, ending = "B" }, { 18, "VFX_Hearts", 0, 3, 0, ending = "A" } },
})

def({ "WallPunch", "He Punched Through the House!", "Surprise", "Rare", "Street", "Homes", "The neighbour is stretching and glaring at a wall...", "Who needs a front door? 👊" }, {
	wild = true, share = "IceCreamTruck",
	subjects = { "Puncher", "Wall" },
	looks = { House = { "house", 235, 160, 130 }, Wall = { "panel", 235, 160, 130 }, Hole = { "hole", 25, 22, 28 }, Rubble = { "rubble", 200, 140, 115 }, Puncher = person(9, 230, 70, 60, 1.5), Owner = person(14, 80, 170, 200), Sofa = { "box", 90, 60, 140, 3.5 } },
	actors = {
		House = at(0, -10, 180),
		Wall = at(0, -3.6, 180),
		Hole = join(at(0, -3.9, 180, HIDDEN), appear(9, 0, 0.5, -3.9, 180)),
		Rubble = join(appear(9, 0, 0, 0)),
		Puncher = join(at(0, 16), go(3, 0, 16, 6, 0, 6), shake(6.1, 0, 6, 0.3, 4), go(8.4, 0, 6, 9, 0, -2), key(13, 0, 0, -1.5, 180)),
		Owner = join(at(8, 2, 90), go(10, 8, 2, 11.5, 3, 2)),
		Sofa = join(appear(9, 0, 0, -5)),
	},
	A = { -- poses like a champion
		Puncher = join(hop(13, 0, -1.5, 3, 3, 180), spin(16.5, 19, 0, -1.5, 2)),
		Owner = shake(13, 3, 2, 0.8, 8),
		Wall = { { 13, 0, 0, -3.6, 180 } },
	},
	B = { -- the roof gives up
		House = { { 13.2, 0, 0, -10, 180 }, { 14, 0.6, -2, -10, 186 }, { 15, -0.6, -4.5, -10, 176 }, { 22, 0, -5, -10, 180 } },
		Puncher = join(go(13.1, 0, -1.5, 16, -14, 12), shake(16, -14, 12, 0.4, 8)),
		Sofa = { { 13, 0, 0, -5, 0 }, { 15, 2, 4, 6, 200 }, { 16, 3, 0, 9, 300 } },
	},
	fx = { { 9, "VFX_Crash", 0, 4, -3, shake = 1 }, { 9.1, "VFX_Slam", 0, 1, 0 }, { 14, "VFX_Crash", 0, 3, -8, shake = 0.8, ending = "B" }, { 16.5, "VFX_Confetti", 0, 8, -1, ending = "A" } },
})
-- the wall section is the one that flies
list.WallPunch.actors.Wall = { { 0, 0, 0, -3.6, 180 }, { 9, 0, 0, -3.6, 180 }, { 10.2, -4, 5, 9, 300 }, { 11.2, -6, 0.2, 13, 420 } }
list.WallPunch.endings.A.Wall, list.WallPunch.endings.B.Wall = nil, nil

def({ "HouseLiftoff", "The House Takes Off", "Hope", "Legendary", "Street", "Homes", "An old inventor is taping rockets to their walls...", "Moving day, but make it vertical 🚀" }, {
	wild = true, share = "FirstSprout",
	subjects = { "House", "Inventor" },
	looks = { House = { "house", 170, 200, 240 }, Thrust = { "flames", 255, 140, 40 }, Inventor = person(21, 245, 245, 245) },
	actors = {
		House = join(at(0, -4), shake(6, 0, -4, 0.6, 12), key(9.5, 0, 0, -4), key(13, 0, 14, -4)),
		Thrust = join(appear(7, 0, -1, -4), key(9.5, 0, -1, -4), key(13, 0, 10, -4)),
		Inventor = join(at(9, 6, 180), hop(7, 9, 6, 2, 5, 180)),
	},
	A = { -- to the moon
		House = { { 17, 8, 40, -10, 90 }, { 22, 30, 90, -30, 250 } },
		Thrust = { { 17, 8, 36, -10, 0 }, { 22, 30, 86, -30, 0 } },
		Inventor = hop(13.5, 9, 6, 4, 6, 180),
	},
	B = { -- out of fuel: a perfect (loud) landing
		House = { { 15, 0, 18, -4, 30 }, { 16.5, 0, 0, -4, 0 } },
		Thrust = vanish(14.5, 0, 12, -4),
		Inventor = go(16.6, 9, 6, 19, 3, 4),
	},
	fx = { { 7, "VFX_Fire", 0, 0, -4, shake = 0.5 }, { 9.5, "VFX_Slam", 0, 1, -4, shake = 0.9 }, { 16.5, "VFX_Crash", 0, 2, -4, shake = 1, ending = "B" }, { 18, "VFX_Firework", 10, 46, -12, ending = "A" } },
})

-- ── Downtown ─────────────────────────────────────────
def({ "MeteorStrike", "METEOR!", "Fear", "Legendary", "Street", "Downtown", "One very bright star is getting bigger...", "Space delivery, no signature needed ☄️" }, {
	wild = true, share = "BrokenBus",
	subjects = { "Meteor", "Reporter" },
	looks = { Meteor = { "meteor", 90, 60, 55 }, Crater = { "rubble", 70, 55, 50, 2.2 }, Reporter = person(7, 60, 110, 220), Egg = { "orb", 120, 255, 190, 4 }, Baby = { "person", 110, 230, 120, 0.8 } },
	actors = {
		Meteor = join(at(36, -30, 0, 80), key(6, 24, 55, -20), key(10, 0, 0, 0, 500)),
		Crater = join(appear(10, 0, 0, 0)),
		Reporter = join(at(-9, 6, -90), go(10.2, -9, 6, 12, -16, 10)),
		Egg = join(appear(10.1, 0, 0, 0)),
		Baby = join(at(0, 0, 0, HIDDEN)),
	},
	A = { -- it was an egg: something hatches and waves
		Meteor = vanish(13, 0, 0, 0),
		Egg = vanish(14.5, 0, 0, 0),
		Baby = join(appear(14.5, 0, 0, 0, 180), hop(15, 0, 0, 3, 6, 180)),
		Reporter = go(15, -16, 10, 18, -6, 5),
	},
	B = { -- and here comes a second one
		Meteor = { { 14, 0, 0, 0, 500 }, { 15, 3, 2, 3, 700 }, { 18, 30, 1, 26, 1600 } },
		Egg = { { 14, 0, 0, 0, 0 }, { 18, 0, 12, 0, 720 } },
		Reporter = go(14, -16, 10, 20, 30, 34),
	},
	fx = { { 6, "VFX_Fire", 24, 55, -20 }, { 10, "VFX_Crash", 0, 2, 0, shake = 1.6 }, { 10, "VFX_Fire", 0, 2, 0 }, { 10.4, "VFX_Slam", 0, 1, 0, shake = 0.8 }, { 14.5, "VFX_Sparkle", 0, 3, 0, ending = "A" } },
})

def({ "TRexShopping", "A T-Rex Goes Shopping", "Fear", "Legendary", "MonsterWilds", "Downtown", "The puddles are shaking. THUD. THUD...", "Sir, this is a corner shop 🦖" }, {
	wild = true, share = "FallingTray",
	subjects = { "Rex", "Vendor" },
	looks = { Rex = { "trex", 90, 160, 80 }, Vendor = person(2, 250, 160, 60), Stall = { "box", 220, 80, 70, 4 }, Loot = { "money", 255, 210, 60 } },
	actors = {
		Stall = at(0, 4),
		Vendor = join(at(5, 4, -90), shake(7, 5, 4, 0.5, 8)),
		Rex = join(at(-40, -6, -90), go(3, -40, -6, 10, -8, -2), key(13, -6, 0, -1, -90)),
		Loot = join(at(0, 0, 0, HIDDEN)),
	},
	A = { -- pays, politely, then leaves
		Loot = appear(14, 1, 4, 4),
		Vendor = hop(15, 5, 4, 3, 5, -90),
		Rex = { { 16, -6, 2, -1, -90 }, { 17, -6, 0, -1, 90 }, { 22, -36, 0, -6, 90 } },
	},
	B = { -- eats the whole stall
		Rex = { { 14, -2, 3, 3, -90 }, { 16, -6, 0, -1, -90 }, { 18, -6, 6, -1, -90 }, { 19, -6, 0, -1, -90 } },
		Stall = vanish(14, 0, 0, 4),
		Vendor = go(14, 5, 4, 19, 30, 14),
	},
	fx = { { 4, "VFX_Slam", -28, 0, -5, shake = 0.5 }, { 6, "VFX_Slam", -18, 0, -4, shake = 0.7 }, { 10, "VFX_Shock", -6, 10, -1, shake = 1 }, { 14, "VFX_Crash", 0, 3, 4, shake = 0.9, ending = "B" }, { 14, "VFX_Coins", 1, 6, 4, ending = "A" } },
})

def({ "GiantBaby", "Giant Baby Rampage", "Laughter", "Rare", "ToonTown", "Downtown", "A rattle the size of a van just rolled past...", "Somebody missed nap time 🍼" }, {
	wild = true, share = "ParkingFight",
	subjects = { "Tot", "Toycar" },
	looks = { Tot = { "person", 255, 180, 205, 6 }, Toycar = { "car", 70, 190, 255 }, Driver = person(11, 250, 200, 60), Bottle = { "bottle", 245, 245, 250 } },
	actors = {
		Tot = join(at(0, -34), go(3, 0, -34, 10, 0, -9), key(13, 0, 0, -9, 180)),
		Toycar = join(at(0, 2, 90), key(9.5, 0, 0, 2, 90), key(11.5, 0, 14, -3, 200)),
		Driver = join(at(7, 4), shake(9.5, 7, 4, 1, 10)),
		Bottle = join(at(0, -18, 0, HIDDEN)),
	},
	A = { -- nap time: the bottle arrives
		Bottle = join(appear(14, 16, 30, -9), key(16, 3, 8, -6)),
		Toycar = { { 15.5, 0, 14, -3, 180 }, { 17, 0, 0, 3, 90 } },
		Tot = { { 17, 0, 0, -9, 180 }, { 20, 0, -12, -9, 180 } },
	},
	B = { -- throws the toy
		Toycar = { { 14, -3, 20, -6, 300 }, { 16, 14, 26, 8, 700 }, { 18, 30, 0, 22, 900 } },
		Tot = hop(14, 0, -9, 5, 6, 180),
		Driver = go(15, 7, 4, 20, 26, 24),
	},
	fx = { { 4, "VFX_Slam", 0, 0, -28, shake = 0.6 }, { 8, "VFX_Slam", 0, 0, -13, shake = 0.9 }, { 18, "VFX_Crash", 30, 2, 22, shake = 1, ending = "B" }, { 17, "VFX_Hearts", 0, 14, -9, ending = "A" } },
})

def({ "TornadoCow", "Tornado With a Cow In It", "Suspense", "Rare", "Street", "Downtown", "The wind picked up, and was that a moo?", "The cow has seen things 🌪️" }, {
	wild = true, share = "LiveMicFail",
	subjects = { "Twister", "Cow" },
	looks = { Twister = { "tornado", 185, 190, 205 }, Cow = { "animal", 245, 245, 240, 2.4 }, Farmer = person(16, 120, 160, 90), Stuff = { "car", 250, 90, 90 } },
	actors = {
		Twister = join(at(-45, -12), go(2, -45, -12, 12, 0, 0), spin(12, 22, 0, 0, 14)),
		Cow = join(at(14, 6), key(9, 14, 0, 6), circle(10, 20, 0, 0, 9, 12, 3)),
		Stuff = join(at(-14, 8), key(10, -14, 0, 8), circle(11, 20, 0, 0, 13, 20, 2)),
		Farmer = join(at(20, 10, 90), hop(8, 20, 10, 2, 10, 90)),
	},
	A = { -- sets the cow down like nothing happened
		Cow = { { 20, 8, 6, 4, 0 }, { 21, 8, 0, 4, 0 } },
		Twister = { { 18, 0, 0, 0, 0 }, { 22, 40, 0, -30, 2000 } },
		Stuff = { { 20, 0, 0, 14, 0 } },
	},
	B = { -- takes the farmer too
		Farmer = circle(14, 22, 0, 0, 6, 16, 4),
		Cow = circle(20, 22, 0, 0, 11, 24, 1),
	},
	fx = { { 6, "VFX_Leaves", -22, 3, -6 }, { 10, "VFX_Shock", 0, 4, 0, shake = 0.7 }, { 14, "VFX_UpRain", 0, 2, 0, shake = 0.5 }, { 21, "VFX_Hearts", 8, 4, 4, ending = "A" } },
})

-- ── Harbor ───────────────────────────────────────────
def({ "KrakenAttack", "The Kraken Wants a Boat", "Fear", "Legendary", "MonsterWilds", "Harbor", "Huge bubbles, and the gulls are all leaving...", "Release the clip 🐙" }, {
	wild = true, share = "SeagullMob",
	subjects = { "Arm", "Boat" },
	looks = { Arm = { "tentacle", 160, 70, 170 }, Arm2 = { "tentacle", 140, 60, 160 }, Arm3 = { "tentacle", 180, 85, 190 }, Boat = { "boat", 230, 235, 240 }, Captain = person(23, 40, 60, 130) },
	actors = {
		Boat = join(at(0, 0, 90), shake(6, 0, 0, 0.5, 10), key(9, 0, 0, 0, 90), key(12, 0, 14, -2, 100)),
		Arm = join(at(7, -3, 0, HIDDEN), key(6, 7, HIDDEN, -3), key(8, 7, 0, -3), shake(9, 7, -3, 1, 8)),
		Arm2 = join(appear(7, -9, -12, -2), key(9, -9, 0, -2), shake(10, -9, -2, 1.5, 6)),
		Arm3 = join(appear(8, 0, -14, -12), key(10, 0, 0, -12)),
		Captain = join(at(12, 8, 90), shake(8, 12, 8, 1, 12)),
	},
	A = { -- only wanted a look; puts it back
		Boat = { { 17, 0, 0, 0, 90 } },
		Arm = { { 17, 7, 0, -3, 0 }, { 20, 7, -30, -3, 0 } },
		Arm2 = { { 17, -9, 0, -2, 0 }, { 20, -9, -30, -2, 0 } },
		Arm3 = { { 17, 0, 0, -12, 0 }, { 19, 0, -30, -12, 0 } },
		Captain = hop(18, 12, 8, 3, 3, 90),
	},
	B = { -- takes it home
		Boat = { { 15, 0, 20, -4, 200 }, { 18, 4, -30, -8, 420 } },
		Arm = { { 15, 7, 2, -3, 0 }, { 18, 6, -36, -8, 0 } },
		Arm2 = { { 15, -9, 2, -2, 0 }, { 18, -8, -36, -8, 0 } },
		Captain = go(15, 12, 8, 21, 28, 20),
	},
	fx = { { 6, "VFX_Splash", 7, 1, -3, shake = 0.8 }, { 7, "VFX_Splash", -9, 1, -2, shake = 0.8 }, { 12, "VFX_Shock", 0, 16, -2, shake = 1 }, { 17, "VFX_Splash", 0, 2, -4, shake = 1.2, ending = "B" } },
})

def({ "SharkBite", "Shark vs Ice Cream Stand", "Surprise", "Rare", "Street", "Harbor", "A fin is circling very close to the pier...", "He only wanted vanilla 🦈" }, {
	wild = true, share = "MeltedSculpture",
	subjects = { "Shark", "Seller" },
	looks = { Shark = { "shark", 110, 140, 170 }, Seller = person(5, 250, 250, 250), Stand = { "box", 255, 140, 180, 3 } },
	actors = {
		Stand = at(0, 0),
		Seller = at(3.5, 0, -90),
		Shark = join(at(-30, 8, -90, HIDDEN), key(3, -30, -3, 8, -90), circle(3.1, 9, -14, 8, 10, -3, 1), key(9.5, -14, -3, 0, -90), key(11, -4, 12, 0, -90)),
	},
	A = { -- gets a cone and leaves happy
		Shark = { { 13, -5, 3, 0, -90 }, { 17, -5, 3, 0, -90 }, { 19, -26, -30, 0, -90 } },
		Seller = hop(15, 3.5, 0, 1.5, 2, -90),
	},
	B = { -- takes the whole stand
		Shark = { { 14, 0, 6, 0, -90 }, { 16, 16, 14, 0, -90 }, { 18, 30, -30, 0, -90 } },
		Stand = { { 14, 0, 2, 0, 0 }, { 16, 16, 14, 0, 0 }, { 18, 30, -30, 0, 0 } },
		Seller = shake(14, 3.5, 0, 1, 10),
	},
	fx = { { 9.6, "VFX_Splash", -14, 1, 0, shake = 0.9 }, { 13, "VFX_FoodSplat", -2, 4, 0, shake = 0.5 }, { 17.5, "VFX_Splash", 28, 1, 0, ending = "B" } },
})

def({ "ColossusWades", "A Colossus Walks By", "Awe", "Legendary", "Street", "Harbor", "The tide just went OUT. All of it...", "Is this thing on a map? 🗿" }, {
	wild = true, share = "UmbrellaTakeoff",
	subjects = { "Giant", "Watcher" },
	looks = { Giant = { "person", 130, 150, 160, 11 }, Watcher = person(18, 250, 120, 60), Boat = { "boat", 240, 90, 80 } },
	actors = {
		Giant = join(at(-70, -30, -90), go(2, -70, -30, 12, -10, -26), key(13, -8, 0, -26, -90)),
		Watcher = join(at(4, 4), shake(8, 4, 4, 0.3, 10)),
		Boat = at(14, -10),
	},
	A = { -- bends down and waves
		Giant = { { 14, -8, 0, -26, 180 }, { 15, -8, -8, -26, 180 }, { 18, -8, -8, -26, 180 }, { 20, -8, 0, -26, 180 } },
		Watcher = hop(15, 4, 4, 3, 4),
	},
	B = { -- picks up a boat to play with
		Giant = { { 15, 6, 0, -18, -90 }, { 22, 60, 0, -30, -90 } },
		Boat = { { 15, 14, 0, -10, 0 }, { 17, 10, 40, -18, 180 }, { 22, 62, 42, -30, 400 } },
	},
	fx = { { 4, "VFX_Splash", -56, 1, -30, shake = 0.7 }, { 7, "VFX_Splash", -38, 1, -28, shake = 0.9 }, { 10, "VFX_Splash", -20, 1, -27, shake = 1.1 }, { 15, "VFX_Shock", -8, 8, -26, shake = 0.6 } },
})

-- ── The other universes ──────────────────────────────
def({ "ApeVsHelicopter", "Giant Ape Swats a Chopper", "Fear", "Legendary", "MonsterWilds", "MonsterWilds", "Trees are toppling and something is beating its chest...", "Personal space, please 🦍" }, {
	wild = true, share = "MonsterReunion",
	subjects = { "Ape", "Chopper" },
	looks = { Ape = { "ape", 70, 55, 50 }, Chopper = { "heli", 230, 70, 60 }, Ranger = person(12, 110, 150, 70) },
	actors = {
		Ape = join(at(0, -26, 180), key(2, 0, -34, -26, 180), key(6, 0, 0, -26, 180), hop(6.2, 0, -26, 4, 4, 180)),
		Chopper = join(at(40, -8, 90, 30), circle(4, 12, 0, -20, 20, 28, 1)),
		Ranger = join(at(8, 8), shake(7, 8, 8, 0.6, 10)),
	},
	A = { -- catches it gently, puts it down
		Chopper = { { 15, 6, 22, -18, 200 }, { 19, 12, 0, -2, 360 } },
		Ape = hop(17, 0, -26, 3, 4, 180),
	},
	B = { -- home run
		Chopper = { { 13.6, 0, 26, -18, 200 }, { 15, 40, 60, -40, 900 }, { 18, 80, 0, -60, 2000 } },
		Ape = spin(14, 18, 0, -26, 2),
	},
	fx = { { 6, "VFX_Shock", 0, 24, -24, shake = 1 }, { 8, "VFX_Slam", 0, 0, -26, shake = 1 }, { 13.6, "VFX_Crash", 0, 28, -18, shake = 1.2, ending = "B" }, { 18, "VFX_Fire", 60, 4, -52, ending = "B" } },
})

def({ "HeroThroughWall", "Hero Punched Through a Tower", "Surprise", "Rare", "CapeCity", "CapeCity", "Two capes are arguing about who parked badly...", "Insurance does not cover this 💥" }, {
	wild = true, share = "VillainHelps",
	subjects = { "Cape", "Tower" },
	looks = { Tower = { "house", 120, 160, 220, 1.6 }, Hole = { "hole", 20, 20, 30, 1.4 }, Cape = { "hero", 230, 60, 50, 1.3 }, Rival = { "hero", 90, 50, 160, 1.6 }, Rubble = { "rubble", 150, 170, 210, 1.5 } },
	actors = {
		Tower = at(0, -20, 180),
		Hole = join(at(0, -9, 180, HIDDEN), appear(10, 0, 4, -9.6, 180)),
		Rubble = join(appear(10, 0, 0, -6)),
		Rival = join(at(0, 14, 0, 0), key(6, 0, 0, 14), key(9, 0, 3, 8), hop(10, 0, 8, 2, 3)),
		Cape = join(at(0, 2), key(9, 0, 0, 2), key(10, 0, 6, -12, 720), key(10.1, 0, 6, -16)),
	},
	A = { -- flies right back out for round two
		Cape = { { 14, 0, 8, -16, 0 }, { 15, 0, 6, 6, 0 }, { 16, 0, 5, 10, 0 } },
		Rival = { { 15, 0, 0, 8, 0 }, { 16, 0, 10, 30, 1080 }, { 18, 0, 0, 40, 1800 } },
	},
	B = { -- the tower gives up
		Tower = { { 14, 0.8, -3, -20, 186 }, { 16, -0.8, -10, -20, 172 }, { 22, 0, -12, -20, 180 } },
		Hole = vanish(14, 0, 4, -9.6, 180),
		Rival = go(15, 0, 8, 20, 18, 22),
		Cape = { { 16, 0, 0, -6, 0 }, { 18, 0, 0, 0, 180 } },
	},
	fx = { { 10, "VFX_Crash", 0, 8, -9, shake = 1.4 }, { 10, "VFX_Shock", 0, 6, 2 }, { 15, "VFX_Slam", 0, 4, 8, shake = 0.9, ending = "A" }, { 15, "VFX_Crash", 0, 3, -14, shake = 1, ending = "B" } },
})

def({ "AnvilDrop", "Flattened by a Giant Anvil", "Laughter", "Rare", "ToonTown", "ToonTown", "A round shadow is growing under somebody...", "He's fine. He's a cartoon 🔨" }, {
	wild = true, share = "DominoRun",
	subjects = { "Toon", "Anvil" },
	looks = { Toon = { "toon", 255, 90, 160, 1.4 }, Anvil = { "anvil", 60, 62, 75 }, Pal = { "toon", 90, 210, 255 } },
	actors = {
		Toon = at(0, 0, 180),
		Anvil = join(at(0, 0, 0, 90), key(6, 0, 60, 0), key(9.5, 0, 14, 0), shake(9.6, 0, 0, 0.3, 4, 14), key(12, 0, 14, 0), key(12.6, 0, 0, 0)),
		Pal = join(at(9, 3, 90), hop(7, 9, 3, 2, 4, 90)),
	},
	A = { -- pops back up like a spring
		Anvil = { { 15, 0, 0, 0, 0 }, { 16, -16, 20, -6, 400 }, { 18, -30, 0, -10, 720 } },
		Toon = { { 15, 0, -8, 0, 180 }, { 16, 0, 16, 0, 900 }, { 17.5, 0, 0, 0, 900 } },
		Pal = hop(17, 9, 3, 3, 4, 90),
	},
	B = { -- the pal gets the second one
		Pal = { { 14, 9, 0, 3, 90 }, { 15.5, 9, -7, 3, 90 } },
		Anvil = { { 14, 0, 0, 0, 0 }, { 14.8, 9, 40, 3, 0 }, { 15.5, 9, 0, 3, 0 } },
		Toon = { { 14, 0, -8, 0, 180 }, { 17, 0, 0, 0, 540 } },
	},
	fx = { { 12.6, "VFX_Slam", 0, 1, 0, shake = 1.3 }, { 12.7, "VFX_Dizzy", 0, 3, 0 }, { 15.5, "VFX_Slam", 9, 1, 3, shake = 1.1, ending = "B" }, { 16, "VFX_Confetti", 0, 14, 0, ending = "A" } },
})

def({ "HouseStandsUp", "The Haunted House Stands Up", "Fear", "Legendary", "HauntedSide", "HauntedSide", "The floorboards are sighing and the windows just blinked...", "It was tired of sitting 🏚️" }, {
	wild = true, share = "CopySteps",
	subjects = { "Manor", "Ghost" },
	looks = { Manor = { "house", 95, 80, 120, 1.7 }, LegL = { "leg", 70, 55, 90 }, LegR = { "leg", 70, 55, 90 }, Ghost = { "orb", 210, 240, 255, 3 } },
	actors = {
		Manor = join(at(0, -16), shake(6, 0, -16, 0.6, 8), key(9, 0, 0, -16), key(12.5, 0, 15, -16)),
		LegL = join(appear(8.9, -7, -15, -16), key(12.5, -7, 0, -16)),
		LegR = join(appear(8.9, 7, -15, -16), key(12.5, 7, 0, -16)),
		Ghost = join(at(9, 4, 0, 3), circle(8, 22, 0, -4, 14, 5, 2)),
	},
	A = { -- dances
		Manor = { { 14, -4, 16, -16, 12 }, { 15.5, 4, 15, -16, -12 }, { 17, -4, 16, -16, 12 }, { 18.5, 4, 15, -16, -12 }, { 20, 0, 15, -16, 0 } },
		LegL = hop(14, -7, -16, 4, 3),
		LegR = hop(14.5, 7, -16, 4, 3),
	},
	B = { -- walks off to find a nicer street
		Manor = { { 22, -55, 15, -30, 60 } },
		LegL = { { 15, -20, 4, -20, 0 }, { 17, -30, 0, -22, 0 }, { 22, -62, 0, -30, 0 } },
		LegR = { { 16, -6, 0, -18, 0 }, { 19, -36, 4, -24, 0 }, { 22, -48, 0, -30, 0 } },
	},
	fx = { { 6, "VFX_Shock", 0, 4, -16, shake = 0.6 }, { 9, "VFX_Slam", 0, 1, -16, shake = 1 }, { 12.5, "VFX_Slam", 0, 1, -16, shake = 1.2 }, { 15.5, "VFX_Notes", 0, 24, -16, ending = "A" } },
})

def({ "MechThrowsCar", "Rogue Mech Juggles Cars", "Suspense", "Legendary", "NeonFuture", "NeonFuture", "Something big just rebooted with red eyes...", "Valet parking, year 3000 🤖" }, {
	wild = true, share = "ElevatorDrones",
	subjects = { "Titan", "Taxi1" },
	looks = { Titan = { "person", 150, 160, 190, 5 }, Taxi1 = { "car", 255, 205, 40 }, Taxi2 = { "car", 60, 230, 255 }, Cop = person(26, 40, 70, 160) },
	actors = {
		Titan = join(at(0, -18, 180), shake(6, 0, -18, 0.5, 8), key(9, 0, 0, -18, 180)),
		Taxi1 = join(at(-10, -6, 90), key(8, -10, 0, -6, 90), key(9.5, -9, 24, -12, 300), key(11, 0, 38, -14, 500), key(12.5, 9, 24, -12, 700)),
		Taxi2 = join(at(10, -6, 90), key(9, 10, 0, -6, 90), key(10.5, 9, 24, -12, 300), key(12, -9, 24, -12, 700)),
		Cop = join(at(14, 6, 45), shake(9, 14, 6, 0.6, 10)),
	},
	A = { -- reboots into a polite valet
		Taxi1 = { { 14, 16, 0, -4, 810 } },
		Taxi2 = { { 15, -16, 0, -4, 810 } },
		Titan = { { 16, 0, 0, -18, 180 }, { 17, 0, -7, -18, 180 }, { 19, 0, -7, -18, 180 } },
	},
	B = { -- launches one into the night
		Taxi1 = { { 14, 0, 30, -16, 720 }, { 17, -40, 90, -60, 2000 }, { 20, -80, 0, -90, 3000 } },
		Taxi2 = { { 15, -12, 0, -4, 810 } },
		Titan = spin(14, 17, 0, -18, 3),
		Cop = go(14, 14, 6, 19, 30, 26),
	},
	fx = { { 6, "VFX_Electric", 0, 16, -18, shake = 0.6 }, { 9.5, "VFX_Shock", 0, 10, -16, shake = 0.9 }, { 14, "VFX_Sparkle", 16, 3, -4, ending = "A" }, { 17, "VFX_Electric", -40, 90, -60, ending = "B" }, { 14, "VFX_Shock", 0, 28, -18, shake = 1, ending = "B" } },
})

-- ── The new country: coast, snow, desert ─────────────
def({ "SeaSerpent", "Sea Serpent at the Beach", "Awe", "Legendary", "Street", "Coast", "The surfers are all paddling in very fast...", "Nessie's holiday pics 🐍" }, {
	wild = true, site = 1,
	subjects = { "Serpent", "Surfer" },
	looks = { Serpent = { "serpent", 60, 190, 150 }, Surfer = person(30, 255, 120, 60), Board = { "board", 250, 240, 90 } },
	actors = {
		Serpent = join(at(-40, -12, -90, HIDDEN), key(3, -40, -16, -12, -90), key(6, -20, -6, -12, -90), key(10, -2, 0, -10, -90)),
		Surfer = join(at(0, 0, 180), key(10, 0, 0, 0, 180), key(12, 0, 13, -8, 540)),
		Board = at(3, 2),
	},
	A = { -- surfs down its neck
		Surfer = { { 14, -4, 12, -9, 540 }, { 16, 6, 6, -10, 720 }, { 18, 12, 0, 2, 900 } },
		Serpent = { { 18, -2, 0, -10, -90 }, { 22, 20, -18, -14, -90 } },
	},
	B = { -- gets worn as a hat
		Surfer = { { 15, -2, 15, -10, 540 }, { 19, 18, 15, -20, 900 } },
		Serpent = { { 16, -2, 0, -10, -90 }, { 19, 18, 0, -20, -90 }, { 22, 40, -20, -30, -90 } },
	},
	fx = { { 6, "VFX_Splash", -20, 1, -12, shake = 0.8 }, { 10, "VFX_Splash", -2, 1, -10, shake = 1.2 }, { 12, "VFX_Shock", 0, 14, -8 }, { 18, "VFX_Splash", 12, 1, 2, ending = "A" } },
})

def({ "YetiSkiLift", "Yeti Steals a Skier", "Surprise", "Legendary", "Street", "SnowPeaks", "Giant footprints, and they are very fresh...", "He just wanted a ski buddy ❄️" }, {
	wild = true, site = 1,
	subjects = { "Yeti", "Skier" },
	looks = { Yeti = { "ape", 235, 245, 255, 0.55 }, Skier = person(8, 230, 40, 90), Friend = person(19, 60, 160, 230), Snow = { "rubble", 240, 250, 255, 2 } },
	actors = {
		Yeti = join(at(-30, -8, -90), appear(6, -12, 0, -6, -90), go(6.1, -12, -6, 10, -3, 0), key(13, -3, 0, 0, -90)),
		Skier = join(at(0, 0, 90), key(10, 0, 0, 0, 90), key(11, -3, 10, 0, 90)),
		Friend = join(at(7, 5, 90), shake(10, 7, 5, 0.8, 8)),
		Snow = join(appear(6, -12, 0, -6)),
	},
	A = { -- hands over a hot chocolate, everyone friends
		Skier = { { 15, -1, 0, 1, 90 }, { 16, -1, 3, 1, 90 }, { 17, -1, 0, 1, 90 } },
		Friend = hop(16, 7, 5, 2, 4, 90),
		Yeti = hop(16.5, -3, 0, 3, 4, -90),
	},
	B = { -- runs off uphill with the skier overhead
		Yeti = { { 14, -3, 0, 0, 90 }, { 21, -34, 6, -14, 90 } },
		Skier = { { 14, -3, 10, 0, 90 }, { 21, -34, 16, -14, 450 } },
		Friend = go(14, 7, 5, 21, -24, -8),
	},
	fx = { { 6, "VFX_Slam", -12, 1, -6, shake = 1 }, { 10.5, "VFX_Shock", -3, 9, 0, shake = 0.8 }, { 16, "VFX_Hearts", -2, 6, 0, ending = "A" } },
})

def({ "SnowballDoom", "The Snowball Got Too Big", "Suspense", "Rare", "Street", "SnowPeaks", "Someone started rolling a tiny snowball up there...", "Physics said yes ⛄" }, {
	wild = true, site = 2,
	subjects = { "Ball", "Picnic" },
	looks = { Ball = { "snowball", 242, 248, 255 }, Picnic = person(13, 255, 170, 40), Cabin = { "house", 150, 100, 70 } },
	actors = {
		Ball = join(at(-55, -10, 0, 18), key(3, -55, 18, -10), key(12, -8, 0, 0, 1600)),
		Picnic = join(at(0, 0, -90), hop(7, 0, 0, 2, 3, -90), shake(10, 0, 0, 0.6, 6)),
		Cabin = at(18, -4, 90),
	},
	A = { -- stops one step short, sighs, keeps going
		Ball = { { 16, -8, 0, 0, 1600 }, { 18, -6, 0, 0, 1660 }, { 20, 18, 0, -4, 2400 } },
		Cabin = { { 19, 18, 0, -4, 90 }, { 20, 22, -6, -4, 60 } },
		Picnic = hop(16.5, 0, 0, 3, 2, -90),
	},
	B = { -- picks up the camper and rolls on
		Ball = { { 16, 12, 0, 0, 2400 }, { 20, 40, 0, 4, 3600 } },
		Picnic = { { 13, 0, 8, 0, 0 }, { 14, 4, 16, 0, 360 }, { 16, 12, 17, 0, 1440 }, { 20, 40, 17, 4, 2900 } },
	},
	fx = { { 6, "VFX_Sparkle", -40, 14, -8 }, { 9, "VFX_Slam", -24, 2, -4, shake = 0.8 }, { 12, "VFX_Shock", -8, 4, 0, shake = 1 }, { 19.5, "VFX_Crash", 18, 4, -4, shake = 1.2, ending = "A" } },
})

def({ "SandwormGulp", "Sandworm Eats a Truck", "Fear", "Legendary", "MonsterWilds", "SunsetDesert", "The sand is moving in a straight line toward the road...", "Delivery delayed: worm 🪱" }, {
	wild = true, site = 1,
	subjects = { "Worm", "Rig" },
	looks = { Worm = { "worm", 200, 130, 90 }, Rig = { "car", 230, 200, 60 }, Trucker = person(24, 180, 90, 50) },
	actors = {
		Rig = join(at(0, 0, 90), shake(6, 0, 0, 0.5, 8), key(10, 0, 0, 0, 90), key(12, 0, 30, 0, 250)),
		Worm = join(at(0, 0, 0, HIDDEN), key(9.5, 0, -40, 0), key(12, 0, -4, 0)),
		Trucker = join(at(9, 6, 90), shake(10, 9, 6, 1, 8)),
	},
	A = { -- spits it out, it was not tasty
		Worm = { { 15, 0, -4, 0, 0 }, { 19, 0, -42, 0, 180 } },
		Rig = { { 14, 0, 26, 0, 250 }, { 16, 16, 34, 10, 800 }, { 18, 24, 0, 16, 1170 } },
		Trucker = go(17, 9, 6, 21, 20, 14),
	},
	B = { -- swallowed whole
		Worm = { { 14, 0, 2, 0, 0 }, { 18, 0, -42, 0, 720 } },
		Rig = { { 14, 0, 24, 0, 300 }, { 18, 0, -20, 0, 900 } },
		Trucker = hop(16, 9, 6, 3, 4, 90),
	},
	fx = { { 6, "VFX_Shock", -14, 1, 0, shake = 0.4 }, { 10, "VFX_Crash", 0, 3, 0, shake = 1.5 }, { 12, "VFX_Slam", 0, 1, 0, shake = 1 }, { 18, "VFX_Crash", 24, 2, 16, shake = 0.9, ending = "A" } },
})

def({ "RocketSideways", "The Rocket Went Sideways", "Surprise", "Legendary", "NeonFuture", "SunsetDesert", "A countdown is echoing across the dunes...", "Mission control has left the chat 🚀" }, {
	wild = true, site = 2,
	subjects = { "Rocket", "Boss" },
	looks = { Rocket = { "rocket", 240, 242, 248 }, Thrust = { "flames", 255, 150, 40 }, Boss = person(27, 250, 250, 250) },
	actors = {
		Rocket = join(at(0, -8), shake(6, 0, -8, 0.5, 8), key(9, 0, 0, -8), key(11.5, 0, 22, -8)),
		Thrust = join(appear(7, 0, -1, -8), key(9, 0, -1, -8), key(11.5, 0, 16, -8)),
		Boss = join(at(10, 8, 45), hop(7, 10, 8, 2, 4, 45)),
	},
	A = { -- loops the loop, then makes it
		Rocket = { { 14, -18, 30, -8, 0 }, { 16, 0, 16, -8, 0 }, { 18, 16, 34, -8, 0 }, { 21, 0, 110, -8, 0 } },
		Thrust = { { 14, -18, 24, -8, 0 }, { 16, 0, 10, -8, 0 }, { 18, 16, 28, -8, 0 }, { 21, 0, 104, -8, 0 } },
		Boss = hop(19, 10, 8, 4, 3, 45),
	},
	B = { -- chases the boss
		Rocket = { { 14, -10, 6, 4, 90 }, { 17, 14, 4, 10, 270 }, { 20, 36, 6, 24, 450 } },
		Thrust = { { 14, -10, 0, 4, 0 }, { 17, 14, -1, 10, 0 }, { 20, 36, 1, 24, 0 } },
		Boss = go(13.2, 10, 8, 20, 44, 30),
	},
	fx = { { 7, "VFX_Fire", 0, 1, -8, shake = 0.8 }, { 9, "VFX_Slam", 0, 1, -8, shake = 1.4 }, { 20, "VFX_Crash", 36, 6, 24, shake = 1.2, ending = "B" }, { 20, "VFX_Firework", 0, 90, -8, ending = "A" } },
})

-- quieter things to film out there
def({ "SnowmanRevenge", "The Snowman Threw Back", "Laughter", "Common", "Street", "SnowPeaks", "That snowman was NOT facing this way before...", "Never start with a snowman ☃️" }, {
	site = 3,
	subjects = { "Snowman", "Kid" },
	looks = { Snowman = { "orb", 245, 250, 255, 4 }, Kid = { "person", 255, 90, 90, 0.7 }, Throw = { "snowball", 255, 255, 255, 0.12 } },
	actors = {
		Snowman = at(0, -6, 180), Kid = at(0, 5),
		Throw = join(at(0, 4, 0, HIDDEN), appear(7, 0, 3, 4), key(8, 0, 4, -5), vanish(8.1, 0, 4, -5)),
	},
	A = { Throw = join(appear(13, 0, 4, -4), key(14, 0, 3, 5)), Kid = spin(14, 16, 0, 5, 2), Snowman = hop(14.5, 0, -6, 2, 3, 180) },
	B = { Snowman = go(13, 0, -6, 18, 0, 1), Kid = go(13.5, 0, 5, 19, 0, 20) },
	fx = { { 8, "VFX_Sparkle", 0, 4, -6 } },
})
def({ "IceFishingSurprise", "Ice Fishing Got a Big One", "Joy", "Uncommon", "Street", "SnowPeaks", "A fishing line just went VERY tight...", "Dinner for the whole mountain 🎣" }, {
	site = 4,
	subjects = { "Angler", "Fish" },
	looks = { Angler = person(15, 70, 120, 180), Fish = { "shark", 255, 160, 90, 0.5 } },
	actors = { Angler = join(at(0, 4), shake(6, 0, 4, 0.5, 10)), Fish = join(at(0, -3, 180, HIDDEN), appear(10, 0, 0, -3, 180), key(11, 0, 9, -3, 180), key(12, 0, 2, -3, 180)) },
	A = { Angler = hop(13, 0, 4, 3, 4), Fish = hop(13, 0, -3, 3, 4, 180) },
	B = { Fish = { { 14, 0, 6, 3, 0 }, { 15, 0, 0, 8, 0 } }, Angler = go(13.5, 0, 4, 18, -16, 6) },
	fx = { { 10, "VFX_Splash", 0, 1, -3, shake = 0.4 } },
})
def({ "CactusHug", "Hugged a Cactus", "Gross-out", "Common", "Street", "SunsetDesert", "Someone very sunburnt thinks that is their friend...", "Heatstroke is real, folks 🌵" }, {
	site = 3,
	subjects = { "Walker", "Cactus" },
	looks = { Walker = person(10, 240, 190, 120), Cactus = { "cactus", 70, 160, 80 } },
	actors = { Cactus = at(0, 0), Walker = join(at(-18, 0, -90), go(4, -18, 0, 11, -2, 0)) },
	A = { Walker = join(hop(13, -2, 0, 6, 2, -90), go(15, -2, 0, 19, -18, 8)) },
	B = { Walker = shake(13, -2, 0, 0.3, 14), Cactus = shake(14, 0, 0, 0.5, 8) },
	fx = { { 11.5, "VFX_Dizzy", -2, 5, 0 } },
})
def({ "BuriedTreasure", "Buried Treasure!", "Hope", "Uncommon", "Street", "SunsetDesert", "A metal detector is going absolutely wild...", "Finders keepers 💰" }, {
	site = 4,
	subjects = { "Digger", "Chest" },
	looks = { Digger = person(22, 180, 140, 90), Chest = { "box", 150, 95, 45, 3 }, Gold = { "money", 255, 210, 60 } },
	actors = { Digger = join(at(3, 0, -90), hop(6, 3, 0, 1, 5, -90)), Chest = join(at(0, 0, 0, -6), key(8, 0, -6, 0), key(12, 0, 0, 0)), Gold = join(at(0, 0, 0, HIDDEN)) },
	A = { Gold = appear(13.5, 0, 3, 0), Digger = hop(14, 3, 0, 3, 5, -90) },
	B = { Gold = join(at(0, 0, 0, HIDDEN)), Chest = shake(13, 0, 0, 0.3, 6), Digger = go(15, 3, 0, 20, 20, 8) },
	fx = { { 13.5, "VFX_Coins", 0, 4, 0, ending = "A" }, { 14, "VFX_Stink", 0, 3, 0, ending = "B" } },
})
def({ "SandCastleWave", "Sandcastle vs The Wave", "Sadness", "Common", "Street", "Coast", "Four hours of building, and the tide is turning...", "Gone but not forgotten 🏰" }, {
	site = 2,
	subjects = { "Builder", "Castle" },
	looks = { Builder = { "person", 90, 180, 250, 0.7 }, Castle = { "castle", 235, 205, 140 }, Wave = { "wave", 70, 170, 230 } },
	actors = { Castle = at(0, 0), Builder = at(3.5, 0, -90), Wave = join(at(0, -30, 180, HIDDEN), appear(6, 0, -2, -30, 180), key(12, 0, 0, -5, 180)) },
	A = { Wave = { { 14, 0, -6, 2, 180 } }, Castle = vanish(13.3, 0, 0, 0), Builder = shake(14, 3.5, 0, 0.2, 10) },
	B = { Wave = { { 16, 0, -6, -12, 180 } }, Builder = hop(13.5, 3.5, 0, 3, 5, -90) },
	fx = { { 13, "VFX_Splash", 0, 2, -1 } },
})
def({ "CrabChase", "Crab Stole the Phone", "Embarrassment", "Common", "Street", "Coast", "A very confident crab is eyeing a beach towel...", "Text me back, crab 🦀" }, {
	site = 3,
	subjects = { "Crab", "Tourist" },
	looks = { Crab = { "animal", 235, 80, 60, 0.7 }, Tourist = person(17, 250, 220, 90) },
	actors = { Tourist = join(at(4, 2, 90), go(8, 4, 2, 12, 2, 0)), Crab = join(at(-10, 0, -90), go(2, -10, 0, 7, 0, 0), go(8, 0, 0, 12, -5, 3)) },
	A = { Crab = circle(13, 20, 0, 0, 8, 0, 2), Tourist = circle(13.5, 20, 0, 0, 8, 0, 2) },
	B = { Crab = hop(13, -5, 3, 1.5, 5), Tourist = shake(13, 2, 0, 0.5, 10) },
})

return list

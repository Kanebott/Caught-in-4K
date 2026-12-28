--[[
Pets, eggs, variants and pet levels. Numbers only.
power = extra Clicks per upload (0.10 = +10 %), speed = extra walk speed in percent.
]]
local Pets = {}

Pets.Rarities = {
	{ id = "Common", color = { 60, 200, 70 } },
	{ id = "Rare", color = { 40, 140, 245 } },
	{ id = "Epic", color = { 150, 70, 235 } },
	{ id = "Legendary", color = { 245, 180, 20 } },
	{ id = "Secret", color = { 70, 40, 30 } },
}
local STATS = {
	Common = { power = 0.05, speed = 2 },
	Rare = { power = 0.12, speed = 4 },
	Epic = { power = 0.3, speed = 6 },
	Legendary = { power = 0.8, speed = 10 },
	Secret = { power = 2.5, speed = 15 },
}

-- id, name, rarity, emoji (until portraits exist), colour
local list = {
	{ "Pigeon", "Pigeon", "Common", "🐦", { 150, 155, 170 } }, { "StreetCat", "Street Cat", "Common", "🐈", { 240, 160, 70 } },
	{ "Corgi", "Corgi", "Rare", "🐕", { 235, 170, 80 } }, { "Raccoon", "Raccoon", "Rare", "🦝", { 120, 120, 135 } },
	{ "PaparazziPug", "Paparazzi Pug", "Epic", "🐶", { 200, 160, 110 } }, { "GoldenGoose", "Golden Goose", "Legendary", "🪿", { 255, 200, 40 } },
	{ "RoboPup", "Robo Pup", "Common", "🤖", { 180, 190, 210 } }, { "PixelCat", "Pixel Cat", "Rare", "👾", { 130, 90, 240 } },
	{ "DroneBee", "Drone Bee", "Rare", "🐝", { 250, 205, 40 } }, { "HoloOwl", "Holo Owl", "Epic", "🦉", { 60, 220, 240 } },
	{ "CyberDragon", "Cyber Dragon", "Legendary", "🐉", { 40, 240, 180 } }, { "GlitchPhoenix", "Glitch Phoenix", "Secret", "🔥", { 255, 60, 200 } },
	{ "SlimeBlob", "Slime Blob", "Common", "🟢", { 110, 220, 90 } }, { "BabyTroll", "Baby Troll", "Rare", "🧌", { 90, 160, 90 } },
	{ "YetiCub", "Yeti Cub", "Epic", "⛄", { 225, 240, 255 } }, { "KrakenKid", "Kraken Kid", "Legendary", "🐙", { 170, 80, 200 } },
	{ "SkyWhale", "Sky Whale", "Secret", "🐳", { 90, 160, 255 } },
	{ "Camel", "Camel", "Common", "🐫", { 215, 170, 100 } }, { "Scorpion", "Scorpion", "Rare", "🦂", { 190, 90, 50 } },
	{ "SandWorm", "Sand Worm", "Epic", "🪱", { 200, 130, 100 } }, { "Sphinx", "Sphinx", "Legendary", "🦁", { 230, 190, 90 } },
	{ "MirageGenie", "Mirage Genie", "Secret", "🧞", { 80, 210, 255 } },
	{ "Penguin", "Penguin", "Common", "🐧", { 40, 50, 70 } }, { "SnowFox", "Snow Fox", "Rare", "🦊", { 235, 245, 255 } },
	{ "Mammoth", "Mammoth", "Epic", "🦣", { 130, 90, 60 } }, { "FrostDragon", "Frost Dragon", "Legendary", "🐲", { 140, 210, 255 } },
	{ "AuroraSpirit", "Aurora Spirit", "Secret", "✨", { 140, 255, 200 } },
	{ "DiscoBall", "Disco Buddy", "Epic", "🪩", { 220, 220, 240 } }, { "Firefly", "Festival Firefly", "Rare", "🪲", { 220, 255, 100 } },
	{ "MoonUnicorn", "Moon Unicorn", "Legendary", "🦄", { 190, 170, 255 } },
}

Pets.List = {}
Pets.ById = {}
for _, row in list do
	local stats = STATS[row[3]]
	local pet = { id = row[1], title = row[2], rarity = row[3], icon = row[4], color = row[5], power = stats.power, speed = stats.speed }
	table.insert(Pets.List, pet)
	Pets.ById[pet.id] = pet
end

--[[ `weights` are the odds (they are shown to players). `rebirths` locks an egg.
`event` limits it in time: { weekends = true } or { from = os.time, to = os.time }; its pets
get a serial number and can never be hatched again once the window closes. ]]
Pets.Eggs = {
	{ id = "Street", title = "Street Egg", cost = 500, rebirths = 0, weights = { Pigeon = 45, StreetCat = 30, Corgi = 14, Raccoon = 8, PaparazziPug = 2.6, GoldenGoose = 0.4 } },
	{ id = "Neon", title = "Neon Egg", cost = 5000, rebirths = 0, weights = { RoboPup = 50, PixelCat = 24, DroneBee = 18, HoloOwl = 6.5, CyberDragon = 1.4, GlitchPhoenix = 0.1 } },
	{ id = "Monster", title = "Monster Egg", cost = 25000, rebirths = 0, weights = { SlimeBlob = 55, BabyTroll = 30, YetiCub = 12, KrakenKid = 2.9, SkyWhale = 0.1 } },
	{ id = "Desert", title = "Desert Egg", cost = 100000, rebirths = 1, weights = { Camel = 52, Scorpion = 32, SandWorm = 13, Sphinx = 2.85, MirageGenie = 0.15 } },
	{ id = "Snow", title = "Snow Egg", cost = 400000, rebirths = 2, weights = { Penguin = 52, SnowFox = 31, Mammoth = 14, FrostDragon = 2.8, AuroraSpirit = 0.2 } },
	{ id = "Weekend", title = "Weekend Egg", cost = 20000, rebirths = 0, event = { weekends = true }, weights = { Firefly = 70, DiscoBall = 26, MoonUnicorn = 4 } },
}

-- fusion: this many of the same pet and variant become one of the next
Pets.FuseCount = 3
Pets.Variants = { { id = "", mult = 1 }, { id = "Golden", mult = 2.2 }, { id = "Rainbow", mult = 5 }, { id = "Shiny", mult = 12 } }

Pets.MaxLevel = 25
Pets.LevelBonus = 0.08 -- per level above 1
Pets.LevelBase, Pets.LevelGrowth = 250, 1.25
Pets.EquipSlots = 3
Pets.Storage = 60
Pets.MaxWalkBonus = 0.5

return Pets

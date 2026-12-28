-- Art-thread model if present, otherwise a readable block placeholder. Pivot = bottom centre.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ActorModels = {}

local rgb = Color3.fromRGB
local SKIN, DARK, WHITE = rgb(255, 205, 160), rgb(30, 30, 40), rgb(245, 245, 250)

-- block = { sizeX, sizeY, sizeZ, x, bottomY, z, color }
local kinds: { [string]: (Color3) -> { { any } } } = {
	person = function(c)
		return {
			{ 1.6, 2, 1, 0, 0, 0, rgb(50, 60, 90) }, { 2, 2, 1.2, 0, 2, 0, c },
			{ 1.4, 1.4, 1.4, 0, 4, 0, SKIN }, { 0.9, 0.2, 0.1, 0, 4.8, -0.75, DARK },
		}
	end,
	toon = function(c)
		return {
			{ 0.7, 2.4, 0.7, -0.5, 0, 0, DARK }, { 0.7, 2.4, 0.7, 0.5, 0, 0, DARK }, { 2.4, 1.8, 1.4, 0, 2.4, 0, c },
			{ 2.4, 2.2, 2.2, 0, 4.2, 0, SKIN }, { 0.5, 0.7, 0.1, -0.5, 5.3, -1.15, DARK }, { 0.5, 0.7, 0.1, 0.5, 5.3, -1.15, DARK },
		}
	end,
	hero = function(c)
		return {
			{ 1.6, 2, 1, 0, 0, 0, c }, { 2.4, 2.2, 1.4, 0, 2, 0, c }, { 1.4, 1.4, 1.4, 0, 4.2, 0, SKIN },
			{ 2.4, 3.4, 0.2, 0, 0.8, 0.9, rgb(225, 40, 40) }, { 0.9, 0.9, 0.2, 0, 2.8, -0.8, rgb(255, 215, 70) },
		}
	end,
	animal = function(c)
		return {
			{ 1.4, 1.2, 2.2, 0, 0.6, 0, c }, { 1.2, 1.1, 1.1, 0, 1.4, -1.4, c },
			{ 0.4, 0.6, 0.4, -0.5, 0, -0.8, DARK }, { 0.4, 0.6, 0.4, 0.5, 0, -0.8, DARK },
			{ 0.4, 0.6, 0.4, -0.5, 0, 0.8, DARK }, { 0.4, 0.6, 0.4, 0.5, 0, 0.8, DARK },
			{ 0.3, 0.3, 1.2, 0, 1.4, 1.6, c }, { 0.8, 0.2, 0.1, 0, 2.1, -1.98, DARK },
		}
	end,
	bird = function(c)
		return {
			{ 1.2, 1, 2, 0, 0.3, 0, c }, { 3.6, 0.2, 0.9, 0, 1.1, 0.2, rgb(180, 190, 205) },
			{ 0.8, 0.9, 0.8, 0, 1.1, -1.2, c }, { 0.3, 0.3, 0.7, 0, 1.3, -1.9, rgb(255, 170, 40) },
		}
	end,
	car = function(c)
		return {
			{ 5, 1.6, 9, 0, 0.8, 0, c }, { 4.4, 1.6, 4.4, 0, 2.4, 0.6, rgb(180, 225, 250) },
			{ 1, 1.6, 1.6, -2.6, 0, -3, DARK }, { 1, 1.6, 1.6, 2.6, 0, -3, DARK },
			{ 1, 1.6, 1.6, -2.6, 0, 3, DARK }, { 1, 1.6, 1.6, 2.6, 0, 3, DARK },
		}
	end,
	bus = function(c)
		return {
			{ 7, 6, 18, 0, 1.2, 0, c }, { 7.2, 2, 15, 0, 4, 0, rgb(180, 225, 250) },
			{ 1, 2, 2, -3.5, 0, -6, DARK }, { 1, 2, 2, 3.5, 0, -6, DARK }, { 1, 2, 2, -3.5, 0, 6, DARK }, { 1, 2, 2, 3.5, 0, 6, DARK },
		}
	end,
	-- big set pieces; a part may add a shape ("Ball"/"Cylinder"), a material and see-through
	saucer = function(c)
		local blocks = {
			{ 18, 1.6, 18, 0, 1, 0, c, "Cylinder", "Metal" }, { 10, 1.2, 10, 0, 0, 0, DARK, "Cylinder" },
			{ 12, 1, 12, 0, 2.6, 0, c, "Cylinder", "Metal" }, { 7, 6, 7, 0, 1, 0, rgb(140, 230, 255), "Ball", "Glass", 0.3 },
		}
		for i = 0, 9 do
			local a = i / 10 * math.pi * 2
			table.insert(blocks, { 1.3, 1.3, 1.3, math.cos(a) * 8.6, 1.1, math.sin(a) * 8.6, if i % 2 == 0 then rgb(120, 255, 170) else rgb(255, 90, 200), "Ball", "Neon" })
		end
		return blocks
	end,
	ray = function(c)
		return { { 6, 20, 6, 0, 0, 0, c, "Cylinder", "Neon", 0.65 }, { 3.4, 20, 3.4, 0, 0, 0, WHITE, "Cylinder", "Neon", 0.75 } }
	end,
	house = function(c)
		local roof = rgb(150, 60, 55)
		return {
			{ 14, 9, 11, 0, 0, 0, c }, { 14.6, 0.8, 11.6, 0, 0, 0, rgb(120, 120, 130) },
			{ 15.4, 1.2, 12.4, 0, 9, 0, roof }, { 12, 1.2, 12.4, 0, 10.2, 0, roof }, { 8.4, 1.2, 12.4, 0, 11.4, 0, roof },
			{ 4.6, 1.2, 12.4, 0, 12.6, 0, roof }, { 1.6, 2.8, 1.6, 4.4, 11.4, -2, rgb(110, 70, 60) },
			{ 2.4, 4.6, 0.3, -4.4, 0.8, -5.6, rgb(90, 55, 40) }, { 2.6, 2.4, 0.3, 4, 4.6, -5.6, rgb(160, 220, 255), nil, "Glass" },
			{ 2.6, 2.4, 0.3, -4.4, 5.8, -5.6, rgb(160, 220, 255), nil, "Glass" }, { 3, 0.3, 0.6, 4, 4.3, -5.8, WHITE },
			{ 2.6, 2.4, 0.3, 4, 4.6, 5.6, rgb(255, 225, 140), nil, "Neon" }, { 2.6, 2.4, 0.3, -4, 4.6, 5.6, rgb(255, 225, 140), nil, "Neon" },
		}
	end,
	panel = function(c)
		return { { 5.4, 6.4, 0.6, 0, 0.6, 0, c }, { 2.6, 2.4, 0.2, 0, 2.8, -0.4, rgb(160, 220, 255), nil, "Glass" }, { 3, 0.3, 0.3, 0, 2.5, -0.5, WHITE } }
	end,
	hole = function(c)
		return {
			{ 4.6, 5.4, 0.3, 0, 0.8, 0, c }, { 2, 1.4, 0.35, -2.4, 5.4, 0, c }, { 1.6, 1.8, 0.35, 2.5, 4.2, 0, c },
			{ 1.4, 1.4, 0.35, -2.8, 1.6, 0, c }, { 2.4, 1, 0.35, 1.4, 6, 0, c }, { 1.2, 1.2, 0.35, 2.7, 0.9, 0, c },
		}
	end,
	rubble = function(c)
		local blocks = {}
		local random = Random.new(7)
		for _ = 1, 18 do
			local size = random:NextNumber(0.5, 1.8)
			table.insert(blocks, { size, size * 0.6, size * 0.8, random:NextNumber(-6, 6), 0, random:NextNumber(-4, 4), c })
		end
		return blocks
	end,
	meteor = function(c)
		return {
			{ 9, 9, 9, 0, 0, 0, c, "Ball", "Slate" }, { 5, 5, 5, 2.6, 4, 1, c, "Ball", "Slate" },
			{ 4, 4, 4, -3, 1, -2, rgb(255, 120, 30), "Ball", "Neon" }, { 3, 3, 3, 3.5, 2, -3, rgb(255, 200, 60), "Ball", "Neon" },
			{ 7, 7, 7, 3.5, 4, 3, rgb(255, 130, 40), "Ball", "Neon", 0.5 }, { 5, 5, 5, 6.5, 7, 5.5, rgb(255, 180, 60), "Ball", "Neon", 0.65 },
		}
	end,
	flames = function(c)
		local blocks = {}
		for _, x in { -3.4, 3.4 } do
			table.insert(blocks, { 3, 3, 3, x, -1.6, 0, c, "Ball", "Neon" })
			table.insert(blocks, { 2, 2, 2, x, -3.4, 0, rgb(255, 215, 80), "Ball", "Neon", 0.2 })
			table.insert(blocks, { 1.2, 1.2, 1.2, x, -4.6, 0, rgb(255, 240, 170), "Ball", "Neon", 0.4 })
		end
		return blocks
	end,
	trex = function(c)
		local belly = c:Lerp(WHITE, 0.45)
		return {
			{ 2.6, 7, 3, -2.4, 0, 1, c }, { 2.6, 7, 3, 2.4, 0, 1, c }, { 6, 6, 10, 0, 6, 1, c }, { 5, 3, 8, 0, 5.4, 0, belly },
			{ 4, 4, 4, 0, 10.5, -4, c }, { 5, 3.4, 7, 0, 13, -7, c }, { 4.4, 1.2, 5.6, 0, 11, -7.4, belly },
			{ 4.6, 0.6, 0.2, 0, 13, -10.55, WHITE }, { 0.9, 0.9, 0.3, -1.9, 15, -10.4, rgb(255, 220, 40), nil, "Neon" },
			{ 0.9, 0.9, 0.3, 1.9, 15, -10.4, rgb(255, 220, 40), nil, "Neon" }, { 1, 1, 3, -3.2, 9, -4.6, c }, { 1, 1, 3, 3.2, 9, -4.6, c },
			{ 4, 4, 6, 0, 7, 8.6, c }, { 2.4, 2.4, 6, 0, 7.6, 14, c },
		}
	end,
	tornado = function(c)
		local blocks = {}
		for i = 0, 8 do
			local wide = 4 + i * 2.6
			table.insert(blocks, { wide, 3.4, wide, math.sin(i * 1.7) * 1.6, i * 3.2, math.cos(i * 1.3) * 1.6, c, "Cylinder", nil, 0.35 + i * 0.03 })
		end
		return blocks
	end,
	tentacle = function(c)
		local blocks = {}
		for i = 0, 9 do
			local wide = 5 - i * 0.38
			local x, y = math.sin(i * 0.55) * 4, i * 2.4
			table.insert(blocks, { wide, wide, wide, x, y, 0, c, "Ball" })
			table.insert(blocks, { wide * 0.35, wide * 0.35, wide * 0.35, x - wide * 0.45, y + wide * 0.3, -wide * 0.25, rgb(245, 170, 200), "Ball" })
		end
		return blocks
	end,
	boat = function(c)
		return {
			{ 6, 2.4, 14, 0, 0, 0, c }, { 4, 2.4, 3, 0, 0, -8, c }, { 6.4, 0.6, 14.4, 0, 2.4, 0, rgb(200, 60, 60) },
			{ 4.4, 3, 5, 0, 3, 2.5, WHITE }, { 4.6, 1, 0.2, 0, 4.4, -0.1, rgb(120, 200, 255) }, { 0.4, 9, 0.4, 0, 3, -3, DARK },
			{ 0.2, 4, 3.6, 0, 7.5, -1.2, rgb(255, 230, 90) },
		}
	end,
	shark = function(c)
		return {
			{ 5, 5, 11, 0, 0, 0, c }, { 4, 3.6, 4, 0, 0.4, -7, c }, { 4.4, 2, 9, 0, -0.4, -1, WHITE },
			{ 3.6, 0.7, 0.3, 0, 1, -9, rgb(190, 40, 50) }, { 3.4, 0.4, 0.4, 0, 1.6, -9.1, WHITE }, { 0.5, 4, 3, 0, 4.8, 0.5, c },
			{ 3, 0.5, 2, -3.6, 1, -1, c }, { 3, 0.5, 2, 3.6, 1, -1, c }, { 3, 3, 3, 0, 1, 6.6, c }, { 0.5, 6, 2.4, 0, 0.4, 8.8, c },
			{ 0.7, 0.7, 0.3, -1.6, 3, -9.1, DARK }, { 0.7, 0.7, 0.3, 1.6, 3, -9.1, DARK },
		}
	end,
	serpent = function(c)
		local blocks = {}
		for i = 0, 8 do
			local wide = 5.4 - i * 0.35
			table.insert(blocks, { wide, wide, wide, 0, math.abs(math.sin(i * 0.9)) * 5, 4 + i * 3.6, c, "Ball" })
		end
		for i = 0, 4 do
			table.insert(blocks, { 3.6, 3.6, 3.6, 0, i * 2.6, 2 - i * 0.6, c, "Ball" })
		end
		table.insert(blocks, { 5, 4, 7, 0, 12, -3, c })
		table.insert(blocks, { 1, 1, 0.4, -1.6, 14.4, -6.6, rgb(255, 230, 60), nil, "Neon" })
		table.insert(blocks, { 1, 1, 0.4, 1.6, 14.4, -6.6, rgb(255, 230, 60), nil, "Neon" })
		table.insert(blocks, { 0.5, 2.6, 3, 0, 16, -2, rgb(240, 90, 120) })
		return blocks
	end,
	ape = function(c)
		local face = rgb(190, 150, 120)
		return {
			{ 5, 8, 5, -4, 0, 0, c }, { 5, 8, 5, 4, 0, 0, c }, { 14, 11, 8, 0, 8, 0, c }, { 8, 6, 0.5, 0, 10, -4.2, face },
			{ 7, 7, 7, 0, 19, -1, c }, { 5, 4, 0.6, 0, 19.6, -4.7, face }, { 1, 1, 0.4, -1.3, 22.4, -5.1, DARK }, { 1, 1, 0.4, 1.3, 22.4, -5.1, DARK },
			{ 3, 0.6, 0.3, 0, 20.4, -5.1, DARK }, { 4.4, 14, 4.4, -9.4, 4, 0, c }, { 4.4, 14, 4.4, 9.4, 4, 0, c },
			{ 5, 4, 5, -9.4, 1, -1, face }, { 5, 4, 5, 9.4, 1, -1, face },
		}
	end,
	heli = function(c)
		return {
			{ 4.6, 4, 7, 0, 1, 0, c }, { 4, 2.6, 0.4, 0, 2.2, -3.6, rgb(150, 220, 255), nil, "Glass" }, { 1.2, 1.2, 8, 0, 3, 7, c },
			{ 0.4, 3.6, 1.2, 0, 2.4, 11, WHITE }, { 18, 0.25, 1.2, 0, 5.8, 0, DARK }, { 1.2, 0.25, 18, 0, 5.8, 0, DARK },
			{ 0.6, 0.9, 0.6, 0, 5, 0, DARK }, { 0.5, 0.5, 8, -2.4, 0, 0, DARK }, { 0.5, 0.5, 8, 2.4, 0, 0, DARK },
		}
	end,
	anvil = function(c)
		return {
			{ 9, 2, 6, 0, 0, 0, c, nil, "Metal" }, { 4, 3, 4, 0, 2, 0, c, nil, "Metal" }, { 12, 3.6, 6, 0, 5, 0, c, nil, "Metal" },
			{ 4, 2, 3, -7.6, 6, 0, c, nil, "Metal" }, { 5, 1.6, 0.2, 0, 6, -3.1, WHITE },
		}
	end,
	leg = function(c)
		return { { 3, 15, 3, 0, 0, 0, c }, { 5, 2, 7, 0, 0, -1.6, c }, { 4, 3, 4, 0, 7, 0, c } }
	end,
	worm = function(c)
		local blocks = {}
		for i = 0, 11 do
			local wide = 11 - (i % 2) * 1.4
			table.insert(blocks, { wide, 3.2, wide, 0, i * 3, 0, if i % 2 == 0 then c else c:Lerp(DARK, 0.25), "Cylinder" })
		end
		table.insert(blocks, { 8, 0.8, 8, 0, 36, 0, rgb(120, 30, 40), "Cylinder" })
		for i = 0, 9 do
			local a = i / 10 * math.pi * 2
			table.insert(blocks, { 1, 2.4, 1, math.cos(a) * 4.4, 36, math.sin(a) * 4.4, WHITE })
		end
		return blocks
	end,
	rocket = function(c)
		local red = rgb(235, 60, 60)
		return {
			{ 6, 18, 6, 0, 2, 0, c, "Cylinder", "Metal" }, { 6, 6, 6, 0, 17, 0, red, "Ball" }, { 1, 6, 5, -4, 0, 0, red },
			{ 1, 6, 5, 4, 0, 0, red }, { 5, 6, 1, 0, 0, 4, red }, { 3, 3, 0.4, 0, 12, -3.1, rgb(120, 210, 255), nil, "Glass" },
			{ 3.6, 2, 3.6, 0, 0, 0, DARK, "Cylinder" },
		}
	end,
	snowball = function(c)
		return { { 16, 16, 16, 0, 0, 0, c, "Ball" }, { 4, 4, 4, 5, 10, -4, rgb(200, 220, 240), "Ball" }, { 3, 3, 3, -6, 5, -4, rgb(150, 110, 80) } }
	end,
	money = function(c)
		local blocks = {}
		local random = Random.new(3)
		for i = 1, 24 do
			local note = i % 2 == 0
			table.insert(blocks, {
				if note then 1.6 else 0.8, if note then 0.15 else 0.8, 0.8, random:NextNumber(-4, 4), random:NextNumber(0, 6),
				random:NextNumber(-4, 4), if note then rgb(120, 220, 120) else c, nil, if note then nil else "Neon",
			})
		end
		return blocks
	end,
	bottle = function(c)
		return { { 4, 8, 4, 0, 0, 0, c, "Cylinder", "Glass", 0.15 }, { 3.6, 5, 3.6, 0, 0.3, 0, WHITE, "Cylinder" }, { 4.4, 1.2, 4.4, 0, 8, 0, rgb(90, 170, 255), "Cylinder" }, { 1.6, 2, 1.6, 0, 9.2, 0, rgb(255, 200, 150), "Ball" } }
	end,
	board = function(c)
		return { { 2, 0.3, 6, 0, 0, 0, c }, { 0.4, 0.34, 6, 0, 0, 0, rgb(240, 90, 90) } }
	end,
	cactus = function(c)
		return { { 2.4, 10, 2.4, 0, 0, 0, c }, { 3, 1.4, 1.4, -2.4, 5, 0, c }, { 1.4, 4, 1.4, -3.4, 5, 0, c }, { 3, 1.4, 1.4, 2.4, 3.4, 0, c }, { 1.4, 3.6, 1.4, 3.4, 3.4, 0, c }, { 1, 0.8, 1, 0, 10, 0, rgb(255, 120, 170), "Ball" } }
	end,
	castle = function(c)
		local blocks = { { 4, 1.6, 3, 0, 0, 0, c, nil, "Sand" }, { 1.4, 2.4, 1.4, 0, 1.6, 0, c, nil, "Sand" } }
		for _, x in { -2, 2 } do
			for _, z in { -1.5, 1.5 } do
				table.insert(blocks, { 1.1, 2.4, 1.1, x, 0, z, c, nil, "Sand" })
			end
		end
		table.insert(blocks, { 0.1, 1.2, 0.1, 0, 4, 0, DARK })
		table.insert(blocks, { 0.9, 0.5, 0.05, 0.45, 4.7, 0, rgb(235, 60, 60) })
		return blocks
	end,
	wave = function(c)
		return { { 16, 4, 3, 0, 0, 0, c, nil, "Glass", 0.25 }, { 14, 2, 3, 0, 4, -0.8, c, nil, "Glass", 0.25 }, { 16, 0.9, 1.4, 0, 5.8, -2, WHITE } }
	end,
	box = function(c)
		return { { 1.2, 1, 1.2, 0, 0, 0, c }, { 1.3, 0.2, 1.3, 0, 1, 0, WHITE } }
	end,
	orb = function(c)
		return { { 1, 0.8, 1, 0, 0, 0, c }, { 0.6, 0.6, 0.6, 0.3, 0.7, -0.2, c } }
	end,
	rainbow = function(_)
		local bands = { rgb(255, 80, 80), rgb(255, 165, 60), rgb(255, 230, 80), rgb(90, 210, 90), rgb(70, 160, 255), rgb(160, 100, 230) }
		local blocks = {}
		for i, color in bands do
			local radius = 46 - i * 2.4
			for step = 0, 16 do
				local angle = math.pi * step / 16
				table.insert(blocks, { 2.4, 2.4, 2, math.cos(angle) * radius, math.sin(angle) * radius, 0, color })
			end
		end
		return blocks
	end,
}

-- looks of the first five moments' actors
local defaults = {
	OfficeWorker = { "person", 90, 150, 220 }, Proposer = { "person", 60, 60, 70 }, Partner = { "person", 235, 90, 130 },
	Chef = { "person", 245, 245, 245 }, Hero = { "hero", 40, 80, 220 }, Seagull = { "bird", 245, 245, 250 },
	Sandwich = { "box", 220, 180, 120, 0.8 }, ParkBench = { "box", 150, 100, 60, 3 }, RingBox = { "box", 180, 30, 50, 0.6 },
	RevolvingDoor = { "box", 150, 215, 245, 6 }, Raccoon = { "animal", 130, 130, 140 }, CakeTable = { "box", 250, 250, 250, 2.6 },
	PrizeCake = { "box", 255, 150, 190, 1.6 }, Robot = { "person", 180, 190, 200 }, Portal = { "box", 150, 90, 230, 6 },
}

local function prepare(model: Model)
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") then
			item.CanCollide = false
			item.CanQuery = false
			item.CanTouch = false
		end
	end
	local root = model.PrimaryPart
	if root then
		root.Anchored = true
	end
end

local function placeholder(look: any): Model
	local model = Instance.new("Model")
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.new(0.2, 0.2, 0.2)
	root.Transparency = 1
	root.Anchored = true
	root.Parent = model
	model.PrimaryPart = root
	local scale = look[5] or 1
	for _, block in kinds[look[1]](rgb(look[2], look[3], look[4])) do
		local part = Instance.new("Part")
		local size = Vector3.new(block[1], block[2], block[3]) * scale
		local position = Vector3.new(block[4], block[5] + block[2] / 2, block[6]) * scale
		if block[8] == "Cylinder" then -- a cylinder lies along X, so stand it up
			part.Shape = Enum.PartType.Cylinder
			part.Size = Vector3.new(size.Y, size.X, size.Z)
			part.CFrame = CFrame.new(position) * CFrame.Angles(0, 0, math.pi / 2)
		else
			if block[8] == "Ball" then
				part.Shape = Enum.PartType.Ball
			end
			part.Size = size
			part.Position = position
		end
		part.Color = block[7]
		part.Material = (Enum.Material :: any)[block[9] or "SmoothPlastic"]
		part.Transparency = block[10] or 0
		part.Anchored = true
		part.Parent = model
	end
	return model
end

-- `look` is used only when the art thread has not delivered a model of this name
-- the art's Assets.Casts may list other people for the same parts: { [momentId] = { { actor = model } } }
local casts: any
local function castModel(momentId: string, name: string, cast: number): string?
	if casts == nil then
		local assets = ReplicatedStorage:FindFirstChild("Assets")
		local module = assets and assets:FindFirstChild("Casts")
		local ok, result = false, nil
		if module then
			ok, result = pcall(require, module)
		end
		casts = if ok then result else false
	end
	local list = casts and casts[momentId]
	return list and #list > 0 and list[cast % #list + 1][name] or nil
end

function ActorModels.create(name: string, look: any, momentId: string?, cast: number?): Model
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local models = assets and assets:FindFirstChild("Models")
	-- "<MomentId>_<name>" wins where two moments use the same actor name
	local template = models and ((momentId and models:FindFirstChild(momentId .. "_" .. name)) or models:FindFirstChild(name))
	local model
	local role = if template then template.Name else name -- clips are looked up by this
	local stand = momentId and cast and castModel(momentId, name, cast)
	if stand and models then
		template = models:FindFirstChild(stand) or template
	end
	-- a set person can be asked for by name, and made any size
	if not template and look and look.model and models then
		template = models:FindFirstChild(look.model)
	end
	if template and template:IsA("ModuleScript") then
		local ok, built = pcall(function()
			return (require(template) :: any)()
		end)
		model = ok and built or nil
		if not ok then
			warn("Model builder " .. name .. " failed: " .. tostring(built))
		end
	elseif template and template:IsA("Model") then
		model = template:Clone()
	end
	if not model or not model.PrimaryPart then
		model = placeholder(look or defaults[name] or { "person", 160, 160, 170 })
	end
	model.Name = if stand then role elseif template then template.Name else name
	if stand then
		model:SetAttribute("CastModel", stand)
	end
	if look and look.model and look[5] and template then
		model:ScaleTo(look[5])
	end
	prepare(model)
	return model
end

local GOLD = Color3.fromRGB(255, 196, 30)

--[[ Makes each showing look like itself: everybody gets other clothes (a hue turn picked
by `seed`; skin tones stay), golden runs are gold all over and rainbow runs cycle colours. ]]
function ActorModels.dress(model: Model, variant: string?, seed: number)
	local random = Random.new(math.floor(seed))
	local turn = random:NextNumber()
	for _, part in model:GetDescendants() do
		if not part:IsA("BasePart") or part.Transparency >= 1 then
			continue
		end
		local hue, saturation, value = part.Color:ToHSV()
		if variant == "Golden" then
			part.Color = GOLD:Lerp(Color3.new(), (1 - value) * 0.45)
			part.Material = Enum.Material.Metal
		elseif variant == "Rainbow" then
			part.Color = Color3.fromHSV((hue + part.Position.Y * 0.11) % 1, math.max(saturation, 0.75), math.max(value, 0.85))
		else
			local skin = hue > 0.02 and hue < 0.12 and saturation > 0.2 and saturation < 0.65
			if not skin and saturation > 0.3 and value > 0.2 then
				part.Color = Color3.fromHSV((hue + turn) % 1, saturation, value)
			end
		end
	end
	if variant == "Golden" or variant == "Rainbow" then
		local sparkle = Instance.new("Sparkles")
		sparkle.SparkleColor = if variant == "Golden" then GOLD else Color3.fromRGB(255, 120, 230)
		sparkle.Parent = model.PrimaryPart
	end
end

return ActorModels

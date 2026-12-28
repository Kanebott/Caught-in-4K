--[[
A true top-down picture of the city for the map screen, painted once from the parts
themselves: the highest part wins each pixel, shaded by height so roofs stand out.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Config.World)
local Net = require(ReplicatedStorage.Shared.Net)

local World = require(script.Parent.World)

local MapRaster = {}

local WIDTH = 660
local WATER = -5 -- ground below this is sea bed, under the terrain water
local SKY = 90 -- parts that start above this hang in the air and would hide the ground
local SEA = Color3.fromRGB(46, 120, 170)

local picture: any
local ready = false

local function bounds(): (number, number, number, number)
	local b = Layout.info and Layout.info.Bounds
	if b then
		return b.x0, b.x1, b.z0, b.z1
	end
	return -1050, 1050, -900, 1200
end

local function paint()
	local x0, x1, z0, z1 = bounds()
	local scale = WIDTH / (x1 - x0)
	local height = math.floor((z1 - z0) * scale + 0.5)
	local tops = table.create(WIDTH * height, -math.huge)
	local colours: { Color3 } = table.create(WIDTH * height, SEA)

	for i, part in (World.folder :: Folder):GetDescendants() do
		if i % 4000 == 0 then
			task.wait()
		end
		if not part:IsA("BasePart") or part.Transparency > 0.6 then
			continue
		end
		-- the box around the part as it is turned
		local cf, size = part.CFrame, part.Size / 2
		local right, up, look = cf.RightVector * size.X, cf.UpVector * size.Y, cf.LookVector * size.Z
		local hx = math.abs(right.X) + math.abs(up.X) + math.abs(look.X)
		local hy = math.abs(right.Y) + math.abs(up.Y) + math.abs(look.Y)
		local hz = math.abs(right.Z) + math.abs(up.Z) + math.abs(look.Z)
		local top, bottom = cf.Y + hy, cf.Y - hy
		if bottom > SKY or hx * hz < 0.6 then
			continue
		end
		local left = math.max(math.floor((cf.X - hx - x0) * scale + 0.5), 0)
		local stop = math.min(math.floor((cf.X + hx - x0) * scale + 0.5), WIDTH - 1)
		local near = math.max(math.floor((cf.Z - hz - z0) * scale + 0.5), 0)
		local far = math.min(math.floor((cf.Z + hz - z0) * scale + 0.5), height - 1)
		for row = near, far do
			for column = left, stop do
				local at = row * WIDTH + column + 1
				if top > tops[at] then
					tops[at], colours[at] = top, part.Color
				end
			end
		end
	end

	-- runs of one colour as { length u16, r, g, b }: flat ground and roads shrink a lot
	local runs = buffer.create(WIDTH * height * 5)
	local used, length, last = 0, 0, -1
	local function flush()
		if length > 0 then
			buffer.writeu16(runs, used, length)
			buffer.writeu8(runs, used + 2, bit32.rshift(last, 16))
			buffer.writeu8(runs, used + 3, bit32.band(bit32.rshift(last, 8), 255))
			buffer.writeu8(runs, used + 4, bit32.band(last, 255))
			used += 5
		end
	end
	for row = 0, height - 1 do
		if row % 60 == 0 then
			task.wait()
		end
		for column = 0, WIDTH - 1 do
			local at = row * WIDTH + column + 1
			local top, colour = tops[at], colours[at]
			-- light from the north-west: edges facing it shine, edges away cast shade
			local before = if row > 1 and column > 1 then tops[at - 2 * WIDTH - 2] else top
			local shade = 1
			if top < WATER then
				colour = SEA
			elseif before > WATER then
				shade = 1 + math.clamp((top - before) / 40, -0.4, 0.3) + math.clamp(top / 260, 0, 0.18)
			end
			-- steps of four: invisible to the eye, much longer runs
			local function channel(value: number): number
				return math.floor(math.clamp(value * 255 * shade, 0, 255) / 4) * 4
			end
			local packed = channel(colour.R) * 65536 + channel(colour.G) * 256 + channel(colour.B)
			if packed == last and length < 65535 then
				length += 1
			else
				flush()
				last, length = packed, 1
			end
		end
	end
	flush()
	local packed = buffer.create(used)
	buffer.copy(packed, 0, runs, 0, used)
	return { w = WIDTH, h = height, x0 = x0, x1 = x1, z0 = z0, z1 = z1, runs = packed }
end

function MapRaster.start()
	local sent: { [Player]: boolean } = {}
	Net.get("MapImage").OnServerInvoke = function(player: Player)
		if sent[player] then
			return nil -- one copy each is plenty
		end
		sent[player] = true
		while not ready do
			task.wait(0.5)
		end
		return picture
	end
	game:GetService("Players").PlayerRemoving:Connect(function(player)
		sent[player] = nil
	end)
	task.spawn(function()
		picture = paint()
		ready = true
	end)
end

return MapRaster

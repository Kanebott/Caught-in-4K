--[[
Short motions for writing moments. A motion is a list of keys { t, x, y, z, yaw };
`join` strings motions together in time order.
]]
local Kit = {}

function Kit.at(x: number, z: number, yaw: number?, y: number?)
	return { { 0, x, y or 0, z, yaw or 0 } }
end

-- facing the way of travel (yaw 0 = -Z)
local function heading(x0, z0, x1, z1): number
	return math.deg(math.atan2(-(x1 - x0), -(z1 - z0)))
end

function Kit.go(t0: number, x0: number, z0: number, t1: number, x1: number, z1: number, y0: number?, y1: number?)
	local yaw = heading(x0, z0, x1, z1)
	return { { t0, x0, y0 or 0, z0, yaw }, { t1, x1, y1 or y0 or 0, z1, yaw } }
end

function Kit.hop(t0: number, x: number, z: number, height: number, times: number, yaw: number?)
	local keys = {}
	for i = 0, times - 1 do
		table.insert(keys, { t0 + i, x, 0, z, yaw or 0 })
		table.insert(keys, { t0 + i + 0.5, x, height, z, yaw or 0 })
	end
	table.insert(keys, { t0 + times, x, 0, z, yaw or 0 })
	return keys
end

function Kit.spin(t0: number, t1: number, x: number, z: number, turns: number, y: number?)
	return { { t0, x, y or 0, z, 0 }, { t1, x, y or 0, z, 360 * turns } }
end

function Kit.shake(t0: number, x: number, z: number, amount: number, times: number, y: number?)
	local keys = {}
	for i = 0, times * 2 do
		table.insert(keys, { t0 + i * 0.25, x + (if i % 2 == 0 then -amount else amount), y or 0, z, 0 })
	end
	return keys
end

function Kit.circle(t0: number, t1: number, x: number, z: number, radius: number, y: number, turns: number)
	local keys, steps = {}, math.ceil(12 * turns)
	for i = 0, steps do
		local angle = i / 12 * math.pi * 2
		table.insert(keys, {
			t0 + (t1 - t0) * i / steps,
			x + math.cos(angle) * radius, y, z + math.sin(angle) * radius, -math.deg(angle) + 180,
		})
	end
	return keys
end

function Kit.join(...)
	local keys = {}
	for _, motion in { ... } do
		for _, key in motion do
			-- a key that would go back in time (a trailing `at`) just means "stay there"
			local last = keys[#keys]
			if not last or key[1] >= last[1] then
				table.insert(keys, key)
			end
		end
	end
	return keys
end

return Kit

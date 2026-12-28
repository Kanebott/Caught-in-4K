--[[
Rates any scene: how wild was what stayed in the frame? Pure maths.
While recording, call `see` for everything framed in a sample; `rate` at the end.
]]
local Config = require(script.Parent.Config.Game)

local SceneJudge = {}

export type Thing = { key: string, kind: string, label: string, wild: number }
export type Seen = { [string]: { kind: string, label: string, wild: number, quality: number, frames: number } }

function SceneJudge.see(seen: Seen, thing: Thing, quality: number)
	local entry = seen[thing.key]
	if not entry then
		entry = { kind = thing.kind, label = thing.label, wild = 0, quality = 0, frames = 0 }
		seen[thing.key] = entry
	end
	if thing.wild > entry.wild then
		entry.wild, entry.label, entry.kind = thing.wild, thing.label, thing.kind
	end
	entry.quality += quality
	entry.frames += 1
end

local WEIGHTS = { 1, 0.7, 0.5, 0.35, 0.25 }

-- returns points, rating, title, the labels that counted, and a signature of what was filmed
function SceneJudge.rate(seen: Seen): (number, string, string, { string }, string)
	-- one group per kind, so a crowd of the same thing does not stack without limit
	local kinds = {}
	for _, entry in seen do
		local held = math.min(entry.frames * Config.Camera.SampleInterval / 2, 1)
		local value = entry.wild * (entry.quality / entry.frames) * held
		local group = kinds[entry.kind]
		if not group then
			group = { kind = entry.kind, values = {}, best = 0, label = entry.label }
			kinds[entry.kind] = group
		end
		table.insert(group.values, value)
		if value > group.best then
			group.best, group.label = value, entry.label
		end
	end
	local groups = {}
	for _, group in kinds do
		table.sort(group.values, function(a, b)
			return a > b
		end)
		local total = group.values[1]
		for i = 2, math.min(#group.values, 4) do
			total += group.values[i] * 0.3
		end
		group.total = total
		table.insert(groups, group)
	end
	table.sort(groups, function(a, b)
		if a.total == b.total then
			return a.kind < b.kind
		end
		return a.total > b.total
	end)

	local points, labels, names = 0, {}, {}
	for i, group in groups do
		if not WEIGHTS[i] then
			break
		end
		points += group.total * WEIGHTS[i]
		table.insert(labels, group.label)
		table.insert(names, group.kind)
	end
	points *= math.min(1 + 0.1 * math.max(#groups - 1, 0), 1.5)
	points = math.min(math.floor(points + 0.5), Config.Scene.MaxPoints)

	local rating = Config.Scene.Ratings[1][2]
	for _, step in Config.Scene.Ratings do
		if points >= step[1] then
			rating = step[2]
		end
	end
	local title = labels[1] or "Nothing much"
	if labels[2] then
		title ..= " + " .. labels[2]
	end
	table.sort(names)
	return points, rating, title, labels, table.concat(names, ",")
end

return SceneJudge

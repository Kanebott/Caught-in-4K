-- Where a car or walker is on its closed loop. Server and clients use the server clock,
-- so what a phone draws is where the server thinks it is when it rates a clip.
local LoopPath = {}

-- points: corners of a closed loop; along: studs travelled since the start
function LoopPath.at(points: { Vector3 }, along: number, y: number): (Vector3, Vector3)
	local total = 0
	for i, point in points do
		total += (points[i % #points + 1] - point).Magnitude
	end
	local left = along % total
	for i, point in points do
		local to = points[i % #points + 1]
		local length = (to - point).Magnitude
		if left <= length then
			local direction = (to - point).Unit
			return point + direction * left + Vector3.new(0, y, 0), direction
		end
		left -= length
	end
	return points[1] + Vector3.new(0, y, 0), Vector3.zAxis
end

-- how far number `i` of `count` movers has travelled at `now`
function LoopPath.along(points: { Vector3 }, speed: number, i: number, count: number, now: number): number
	local total = 0
	for k, point in points do
		total += (points[k % #points + 1] - point).Magnitude
	end
	return total * i / count + speed * now
end

return LoopPath

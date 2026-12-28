-- Shortest drive over the city's road graph. nodes = { {x, z} }, links = { {a, b} }.
local Route = {}

local function position(node: any): Vector3
	return Vector3.new(node[1] or node.x, 0, node[2] or node.z)
end

local function nearest(nodes: { any }, at: Vector3): number
	local best, distance = 1, math.huge
	for i, node in nodes do
		local d = (position(node) - at).Magnitude
		if d < distance then
			best, distance = i, d
		end
	end
	return best
end

-- the points to drive through from `from` to `to`; just { to } without roads
function Route.find(roads: any, from: Vector3, to: Vector3): { Vector3 }
	local nodes = roads and roads.nodes
	if not nodes or #nodes == 0 then
		return { to }
	end
	local next_ = {}
	for _, link in roads.links do
		local a, b = link[1], link[2]
		local length = (position(nodes[a]) - position(nodes[b])).Magnitude
		next_[a] = next_[a] or {}
		next_[b] = next_[b] or {}
		table.insert(next_[a], { b, length })
		table.insert(next_[b], { a, length })
	end
	local start, goal = nearest(nodes, from), nearest(nodes, to)
	local cost, previous, open = { [start] = 0 }, {}, { [start] = true }
	while next(open) do
		local at, best = nil, math.huge
		for node in open do
			if cost[node] < best then
				at, best = node, cost[node]
			end
		end
		open[at] = nil
		if at == goal then
			break
		end
		for _, edge in next_[at] or {} do
			local total = best + edge[2]
			if total < (cost[edge[1]] or math.huge) then
				cost[edge[1]], previous[edge[1]], open[edge[1]] = total, at, true
			end
		end
	end
	if not cost[goal] then
		return { to }
	end
	local path = { to }
	local at = goal
	while at do
		table.insert(path, 1, position(nodes[at]))
		at = previous[at]
	end
	return path
end

return Route

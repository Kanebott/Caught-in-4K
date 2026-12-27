-- How well a world point sits in the viewfinder, 0..1. Pure maths; visibility is passed in.
local Config = require(script.Parent.Config.Game)

local Framing = {}

local tanVertical = math.tan(math.rad(Config.Camera.FieldOfView) / 2) * Config.Camera.FrameHeight
local tanHorizontal = tanVertical * Config.Camera.FrameAspect

function Framing.pointQuality(camera: CFrame, point: Vector3): number
	local relative = camera:PointToObjectSpace(point)
	local depth = -relative.Z
	if depth < 1 then
		return 0
	end
	local nx = math.abs(relative.X) / (depth * tanHorizontal)
	local ny = math.abs(relative.Y) / (depth * tanVertical)
	local edge = math.max(nx, ny)
	if edge > 1 then
		return 0
	end
	local full, zero = Config.Framing.FullQualityDistance, Config.Framing.ZeroQualityDistance
	local closeness = math.clamp((zero - relative.Magnitude) / (zero - full), 0, 1)
	return (1 - 0.4 * edge) * closeness
end

return Framing

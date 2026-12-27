-- How well a world point sits in the viewfinder, 0..1. Pure maths; visibility is passed in.
local Config = require(script.Parent.Config.Game)

local Framing = {}

-- fov is the equipped lens; a zoom lens (smaller fov) also reaches farther.
function Framing.pointQuality(camera: CFrame, point: Vector3, fov: number?): number
	local lens = math.tan(math.rad(fov or Config.Camera.FieldOfView) / 2)
	local tanVertical = lens * Config.Camera.FrameHeight
	local tanHorizontal = tanVertical * Config.Camera.FrameAspect
	local reach = math.tan(math.rad(Config.Camera.FieldOfView) / 2) / lens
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
	local full = Config.Framing.FullQualityDistance * reach
	local zero = Config.Framing.ZeroQualityDistance * reach
	local closeness = math.clamp((zero - relative.Magnitude) / (zero - full), 0, 1)
	return (1 - 0.4 * edge) * closeness
end

return Framing

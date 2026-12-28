-- No classic studs anywhere: smooth every surface and drop stud material variants, now and as things appear.
local StripStuds = {}

local FACES = { "TopSurface", "BottomSurface", "FrontSurface", "BackSurface", "LeftSurface", "RightSurface" }

function StripStuds.part(item: Instance)
	if not item:IsA("BasePart") or item:IsA("Terrain") then
		return
	end
	local part = item :: any
	for _, face in FACES do
		if part[face] ~= Enum.SurfaceType.Smooth and part[face] ~= Enum.SurfaceType.Weld then
			part[face] = Enum.SurfaceType.Smooth
		end
	end
	if string.match(part.MaterialVariant, "^Stud") then
		part.MaterialVariant = ""
		part.Material = Enum.Material.SmoothPlastic
	end
end

function StripStuds.watch(root: Instance)
	root.DescendantAdded:Connect(StripStuds.part)
	for _, item in root:GetDescendants() do
		StripStuds.part(item)
	end
end

return StripStuds

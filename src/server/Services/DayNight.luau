-- 30 minutes of golden hour, 30 of dusk-lit night, on the real clock so every server agrees.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Economy = require(ReplicatedStorage.Shared.Logic.Economy)
local World = require(script.Parent.World)

local DayNight = {}

local DAY = { Clock = 17.4, Brightness = 2.4, Ambient = Color3.fromRGB(96, 82, 92), OutdoorAmbient = Color3.fromRGB(150, 128, 136), Exposure = 0.05 }
local NIGHT = { Clock = 20.4, Brightness = 1.3, Ambient = Color3.fromRGB(78, 68, 108), OutdoorAmbient = Color3.fromRGB(90, 82, 130), Exposure = 0.2 }


-- porch lamps and warm windows glow all the time, as in the reference pictures
local function light(item: Instance)
	if item.Name ~= "NightLight" then
		return
	end
	if item:IsA("Light") then
		item.Enabled = true
	elseif item:IsA("BasePart") then
		item.Material = Enum.Material.Neon
		for _, child in item:GetChildren() do
			if child:IsA("Light") then
				child.Enabled = true
			end
		end
	end
end

local function apply()
	local night = Economy.night(os.time())
	Lighting.ClockTime = DAY.Clock + (NIGHT.Clock - DAY.Clock) * night
	Lighting.Brightness = DAY.Brightness + (NIGHT.Brightness - DAY.Brightness) * night
	Lighting.Ambient = DAY.Ambient:Lerp(NIGHT.Ambient, night)
	Lighting.OutdoorAmbient = DAY.OutdoorAmbient:Lerp(NIGHT.OutdoorAmbient, night)
	Lighting.ExposureCompensation = DAY.Exposure + (NIGHT.Exposure - DAY.Exposure) * night
	ReplicatedStorage:SetAttribute("Night", night > 0.5)
end

function DayNight.start()
	-- full environment reflections: glass and wet asphalt pick up the sky
	Lighting.EnvironmentDiffuseScale = 0.8
	Lighting.EnvironmentSpecularScale = 1
	Lighting.ColorShift_Top = Color3.fromRGB(255, 186, 130)
	Lighting.ShadowSoftness = 0.25
	Lighting.GlobalShadows = true
	local bloom = Instance.new("BloomEffect")
	bloom.Intensity, bloom.Size, bloom.Threshold = 0.45, 28, 1.5
	bloom.Parent = Lighting
	local rays = Instance.new("SunRaysEffect")
	rays.Intensity, rays.Spread = 0.05, 0.6
	rays.Parent = Lighting
	-- the art side's sky, when it has one
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local module = assets and assets:FindFirstChild("Sky")
	if module and module:IsA("ModuleScript") then
		local sky = Instance.new("Sky")
		for property, id in require(module) :: any do
			(sky :: any)[property] = id
		end
		sky.Parent = Lighting
	end
	for _, item in (World.folder :: Folder):GetDescendants() do
		light(item)
	end
	workspace.DescendantAdded:Connect(light)
	task.spawn(function()
		while true do
			apply()
			task.wait(1)
		end
	end)
end

return DayNight

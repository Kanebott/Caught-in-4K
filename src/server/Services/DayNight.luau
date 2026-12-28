-- 30 minutes of day, 30 of night, on the real clock so every server agrees.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Economy = require(ReplicatedStorage.Shared.Logic.Economy)
local World = require(script.Parent.World)

local DayNight = {}

local DAY = { Brightness = 2.4, Ambient = Color3.fromRGB(125, 122, 130), OutdoorAmbient = Color3.fromRGB(150, 150, 165), Exposure = 0 }
local NIGHT = { Brightness = 1.2, Ambient = Color3.fromRGB(70, 74, 110), OutdoorAmbient = Color3.fromRGB(80, 88, 135), Exposure = 0.15 }

local lamps: { Instance } = {}
local lit: boolean?

local function collect(item: Instance)
	if item.Name == "NightLight" and (item:IsA("Light") or item:IsA("BasePart")) then
		table.insert(lamps, item)
		lit = nil
	end
end

local function switch(on: boolean)
	for _, lamp in lamps do
		if lamp:IsA("Light") then
			lamp.Enabled = on
		elseif lamp:IsA("BasePart") then
			lamp.Material = if on then Enum.Material.Neon else Enum.Material.SmoothPlastic
			for _, child in lamp:GetChildren() do
				if child:IsA("Light") then
					child.Enabled = on
				end
			end
		end
	end
end

local function apply()
	local night = Economy.night(os.time())
	-- the sun goes 14:00 -> 24:00 at dusk and on to 14:00 again at dawn
	local rising = os.time() % 3600 < 1800
	Lighting.ClockTime = if rising then (14 + 10 * (2 - night)) % 24 else 14 + 10 * night
	Lighting.Brightness = DAY.Brightness + (NIGHT.Brightness - DAY.Brightness) * night
	Lighting.Ambient = DAY.Ambient:Lerp(NIGHT.Ambient, night)
	Lighting.OutdoorAmbient = DAY.OutdoorAmbient:Lerp(NIGHT.OutdoorAmbient, night)
	Lighting.ExposureCompensation = DAY.Exposure + (NIGHT.Exposure - DAY.Exposure) * night
	ReplicatedStorage:SetAttribute("Night", night > 0.5)
	if lit ~= (night > 0.5) then
		lit = night > 0.5
		switch(lit :: boolean)
	end
end

function DayNight.start()
	Lighting.EnvironmentDiffuseScale = 0.6
	Lighting.EnvironmentSpecularScale = 0.6
	Lighting.GlobalShadows = true
	local bloom = Instance.new("BloomEffect")
	bloom.Intensity, bloom.Size, bloom.Threshold = 0.5, 24, 1.6
	bloom.Parent = Lighting
	for _, item in (World.folder :: Folder):GetDescendants() do
		collect(item)
	end
	workspace.DescendantAdded:Connect(collect)
	task.spawn(function()
		while true do
			apply()
			task.wait(1)
		end
	end)
end

return DayNight

local Controllers = script.Parent.Controllers
local Hud = require(Controllers.Hud)
local MomentRenderer = require(Controllers.MomentRenderer)
local CameraController = require(Controllers.CameraController)
local UploadPanel = require(Controllers.UploadPanel)
local Guide = require(Controllers.Guide)
local State = require(Controllers.State)

State.start()
Hud.start()
MomentRenderer.start()
CameraController.start()
UploadPanel.start()
Guide.start()
require(Controllers.NpcRenderer).start()
require(Controllers.Menu).start()
require(Controllers.PetRenderer).start()
require(Controllers.PetData).start() -- after its listeners
require(Controllers.VehicleController).start()
require(Controllers.Ambience).start()
require(Controllers.CityLife).start()

-- near-camera street detail from the art, once it ships
local assets = game:GetService("ReplicatedStorage"):WaitForChild("Assets")
local models = assets:WaitForChild("Models")
local detail = models:FindFirstChild("CityDetail")
if detail and detail:IsA("ModuleScript") then
	task.spawn(function()
		(require(detail) :: any).start()
	end)
end

require(Controllers.SkyMarkers).start()
require(game:GetService("ReplicatedStorage").Shared.StripStuds).watch(workspace)

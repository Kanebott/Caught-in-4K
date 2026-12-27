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

-- Optional hook for the art thread's Animator: Assets.Anims.Animator.play(model, clips, clipName).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Animations = {}

-- built standing straight on the shared skeleton, so the shared clips drive them as they are
local PERSON = { Rest = {}, Clips = {}, Move = true }

local function find(name: string): any
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local folder = assets and assets:FindFirstChild("Anims")
	local module = folder and folder:FindFirstChild(name)
	if not module or not module:IsA("ModuleScript") then
		return nil
	end
	local ok, result = pcall(require, module)
	return ok and result or nil
end

-- clip names used: "idle" (warning), "action" (hook), "payoffA" / "payoffB"
function Animations.play(model: Model, clipName: string)
	local animator = find("Animator")
	local clips = find(model.Name .. "Clips")
	if not clips and string.match(model.Name, "^Person_") then
		clips = PERSON
	end
	if not animator or not clips then
		return
	end
	local ok, err = pcall(animator.play, model, clips, clipName)
	if not ok then
		warn("Animator: " .. tostring(err))
	end
end

return Animations

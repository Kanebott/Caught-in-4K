-- Plays Assets.VFX.<name> at a position, if the art thread has delivered it.
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

return function(name: string, position: Vector3)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local folder = assets and assets:FindFirstChild("VFX")
	local template = folder and folder:FindFirstChild(name)
	if not template then
		return
	end
	local holder = Instance.new("Part")
	holder.Anchored = true
	holder.CanCollide = false
	holder.CanQuery = false
	holder.Transparency = 1
	holder.Size = Vector3.one
	holder.Position = position
	local effect
	if template:IsA("ModuleScript") then
		local ok, built = pcall(function()
			return (require(template) :: any)()
		end)
		effect = ok and built or nil
	else
		effect = template:Clone()
	end
	if not effect then
		return
	end
	if effect:IsA("BasePart") then
		effect.Anchored = true
		effect.CanCollide = false
		effect.CanQuery = false
		effect.Position = position
	end
	effect.Parent = holder
	holder.Parent = workspace
	for _, item in holder:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item.Enabled = false
			item:Emit(item:GetAttribute("EmitCount") or 15)
		end
	end
	Debris:AddItem(holder, 4)
end

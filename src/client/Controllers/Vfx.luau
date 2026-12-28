-- Plays Assets.VFX.<name> at a position, if the art thread has delivered it.
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local sound = require(script.Parent.Sound)

return function(name: string, position: Vector3, scale: number?)
	sound((string.gsub(name, "^VFX_", "")), position)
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
	if effect:IsA("Model") then
		effect:PivotTo(CFrame.new(position))
	end
	effect.Parent = holder
	holder.Parent = workspace
	if scale and scale ~= 1 then
		for _, item in holder:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				local keys = {}
				for _, k in item.Size.Keypoints do
					table.insert(keys, NumberSequenceKeypoint.new(k.Time, k.Value * scale, k.Envelope * scale))
				end
				item.Size = NumberSequence.new(keys)
				item.Speed = NumberRange.new(item.Speed.Min * scale, item.Speed.Max * scale)
			end
		end
	end
	for _, item in holder:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item.Enabled = false
			local delay = item:GetAttribute("EmitDelay") or 0
			local count = item:GetAttribute("EmitCount") or 15
			if delay > 0 then
				task.delay(delay, item.Emit, item, count)
			else
				item:Emit(count)
			end
		end
	end
	Debris:AddItem(holder, 4)
end

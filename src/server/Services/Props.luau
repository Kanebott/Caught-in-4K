-- Art-thread props: find a template, stand it somewhere, or weld it onto something that moves.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Props = {}

local function template(name: string): Instance?
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local models = assets and assets:FindFirstChild("Models")
	return ServerStorage:FindFirstChild(name) or (models and models:FindFirstChild(name))
end

-- nil when the art is missing, so callers can keep their placeholder
function Props.create(name: string): Model?
	local found = template(name)
	if not found or not found:IsA("Model") or not found.PrimaryPart then
		return nil
	end
	return found:Clone()
end

function Props.place(name: string, cframe: CFrame, parent: Instance): Model?
	local model = Props.create(name)
	if model then
		model:PivotTo(cframe)
		for _, part in model:GetDescendants() do
			if part:IsA("BasePart") then
				part.Anchored = true
			end
		end
		model.Parent = parent
	end
	return model
end

function Props.weld(name: string, base: BasePart, offset: CFrame, parent: Instance): Model?
	local model = Props.create(name)
	if not model then
		return nil
	end
	model:PivotTo(base.CFrame * offset)
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			local weld = Instance.new("WeldConstraint")
			weld.Part0, weld.Part1 = base, part
			weld.Parent = part
			part.Anchored = false
			part.Massless = true
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
		end
	end
	model.Parent = parent
	return model
end

-- held in the right hand; replaces whatever this slot held before
function Props.hold(character: Model?, name: string?, slot: string): Model?
	if not character then
		return nil
	end
	local old = character:FindFirstChild(slot)
	if old then
		old:Destroy()
	end
	local hand = character:FindFirstChild("RightHand") or character:FindFirstChild("Right Arm")
	if not name or not hand then
		return nil
	end
	local model = Props.weld(name, hand :: BasePart, CFrame.new(0, -0.3, -0.5), character)
	if model then
		model.Name = slot
	end
	return model
end

return Props

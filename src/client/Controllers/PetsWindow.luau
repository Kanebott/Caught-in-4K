--[[
The pet windows: the collection (grid and detail panel), eggs with their odds, the
completion index, rebirth, the trade lobby and an open trade, plus the hatch reveal.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config.Pets)
local Progression = require(ReplicatedStorage.Shared.Config.Progression)
local PetMath = require(ReplicatedStorage.Shared.Logic.Pets)
local ProgressMath = require(ReplicatedStorage.Shared.Logic.Progression)
local Net = require(ReplicatedStorage.Shared.Net)
local Kit = require(script.Parent.Parent.UI.Kit)
local Window = require(script.Parent.Parent.UI.Window)
local PetData = require(script.Parent.PetData)
local Vfx = require(script.Parent.Vfx)
local sound = require(script.Parent.Sound)
local Juice = require(script.Parent.Juice)

local PetsWindow = {}
PetsWindow.onShow = nil :: (() -> ())?
local make = Kit.make
local player = Players.LocalPlayer

local SIZE = Vector2.new(900, 560)
local TABS = { { "Pets", "pink" }, { "Eggs", "gold" }, { "Index", "blue" }, { "Rebirth", "purple" }, { "Trade", "teal" } }

local token = 0
local tab = "Pets"
local selected: string?
local trade: any
local scrolled = Vector2.zero

local render: () -> ()

local FEEL = { petUpgrade = "LevelUp", petEquip = "PetPop", petBest = "PetPop", petRelease = "DustWave" }

local function act(action: string, arg: any?)
	sound(FEEL[action] or "Click")
	Net.get("Action"):FireServer(action, arg)
end

local function short(n: number): string
	if n >= 1e9 then
		return string.format("%.1fB", n / 1e9)
	elseif n >= 1e6 then
		return string.format("%.1fM", n / 1e6)
	elseif n >= 1e4 then
		return string.format("%.1fK", n / 1e3)
	end
	return tostring(math.floor(n))
end
PetsWindow.short = short

local function rarityColor(id: string): Color3
	for _, rarity in Config.Rarities do
		if rarity.id == id then
			return Color3.fromRGB(rarity.color[1], rarity.color[2], rarity.color[3])
		end
	end
	return Color3.new(0.6, 0.6, 0.6)
end

local function box(parent: Instance, position: UDim2, size: UDim2, color: Color3, radius: number?): Frame
	local frame = make("Frame", { Position = position, Size = size, BackgroundColor3 = Color3.new(1, 1, 1) }, parent)
	Kit.round(frame, radius or 10)
	Kit.outline(frame, 3)
	Kit.gradient(frame, color:Lerp(Color3.new(1, 1, 1), 0.2), color:Lerp(Color3.new(), 0.12))
	return frame
end

local function scroller(parent: Instance, position: UDim2, size: UDim2): ScrollingFrame
	local scroll = make("ScrollingFrame", {
		Position = position, Size = size, BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 8,
		ScrollBarImageColor3 = Kit.Magenta, CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y,
	}, parent)
	make("UIPadding", { PaddingTop = UDim.new(0, 5), PaddingLeft = UDim.new(0, 5), PaddingRight = UDim.new(0, 10), PaddingBottom = UDim.new(0, 6) }, scroll)
	return scroll
end

-- a square pet tile in its rarity colour
local function petTile(parent: Instance, petId: string, variant: number, caption: string?, order: number, known: boolean): TextButton
	local pet = Config.ById[petId]
	local tile = make("TextButton", { Text = "", AutoButtonColor = false, LayoutOrder = order, BackgroundColor3 = Color3.new(1, 1, 1) }, parent)
	Kit.round(tile, 10)
	Kit.outline(tile, 3)
	local color = if known then rarityColor(pet.rarity) else Color3.fromRGB(90, 90, 105)
	Kit.gradient(tile, color:Lerp(Color3.new(1, 1, 1), 0.3), color:Lerp(Color3.new(), 0.1))
	local picture = Kit.icon(tile, "Pet_" .. petId, pet.icon, {
		Size = UDim2.fromScale(0.72, 0.66), Position = UDim2.fromScale(0.14, 0.08),
	})
	if not known then
		if picture:IsA("ImageLabel") then
			picture.ImageColor3 = Color3.new()
		else
			(picture :: TextLabel).Text = "❔"
		end
	end
	if caption then
		Kit.label(tile, caption, { Size = UDim2.new(1, 0, 0.3, 0), Position = UDim2.fromScale(0, 0.7), TextSize = 16 })
	end
	if variant > 1 then
		local mark = ({ "", "⭐", "🌈", "💎" })[variant]
		make("TextLabel", { BackgroundTransparency = 1, Text = mark, TextScaled = true, Size = UDim2.fromOffset(26, 26), Position = UDim2.fromOffset(2, 2) }, tile)
	end
	return tile
end

local function findPet(uid: string?): any
	for _, item in PetData.data and PetData.data.pets or {} do
		if item.uid == uid then
			return item
		end
	end
	return nil
end

local function legend(body: Frame)
	local marks = { "◆", "◆", "◆", "★", "★" }
	for i, rarity in Config.Rarities do
		local chip = box(body, UDim2.new(0, (i - 1) * 112, 1, -38), UDim2.fromOffset(104, 34), rarityColor(rarity.id), 8)
		Kit.label(chip, marks[i] .. " " .. string.upper(rarity.id), { TextSize = 15 })
	end
end

local function cheapestEgg(): any
	local cash = player:FindFirstChild("leaderstats") and (player :: any).leaderstats.Clicks.Value or 0
	local best = Config.Eggs[1]
	for _, egg in Config.Eggs do
		if egg.cost <= cash and egg.cost > best.cost and (PetData.data.rebirths >= egg.rebirths) and PetMath.available(egg, os.time()) then
			best = egg
		end
	end
	return best
end

local function detail(body: Frame, item: any)
	local side = box(body, UDim2.new(1, -262, 0, 0), UDim2.new(0, 262, 1, 0), Color3.fromRGB(135, 75, 225), 14)
	if not item then
		Kit.label(side, "Hatch your first pet in the Eggs tab!", { Size = UDim2.new(1, -20, 1, 0), Position = UDim2.fromOffset(10, 0), TextSize = 22 })
		return
	end
	local pet = Config.ById[item.pet]
	local power, speed = PetMath.stats(item)
	local topPower, topSpeed = PetMath.stats({ pet = item.pet, variant = item.variant, level = Config.MaxLevel })
	Kit.label(side, PetMath.title(item) .. (if item.serial then ` #{item.serial}` else ""), { Size = UDim2.new(1, -10, 0, 38), Position = UDim2.fromOffset(5, 6), TextSize = 25 })
	Kit.label(side, "Lv." .. item.level, { Size = UDim2.new(1, 0, 0, 24), Position = UDim2.fromOffset(0, 42), TextSize = 19 })
	Kit.icon(side, "Pet_" .. item.pet, pet.icon, { Size = UDim2.fromOffset(150, 138), Position = UDim2.new(0.5, -75, 0, 66) })
	local lines = {
		{ "Power", `{math.floor(power * 100)}/{math.floor(topPower * 100)}` },
		{ "Speed", `{speed}/{topSpeed}` },
		{ "Rarity", pet.rarity },
	}
	for i, line in lines do
		local y = 208 + (i - 1) * 30
		Kit.label(side, line[1], { Size = UDim2.new(0.5, -12, 0, 26), Position = UDim2.fromOffset(14, y), TextSize = 19, TextXAlignment = Enum.TextXAlignment.Left })
		Kit.label(side, line[2], {
			Size = UDim2.new(0.5, -12, 0, 26), Position = UDim2.new(0.5, 0, 0, y), TextSize = 19, TextXAlignment = Enum.TextXAlignment.Right,
			TextColor3 = if line[1] == "Rarity" then rarityColor(pet.rarity):Lerp(Color3.new(1, 1, 1), 0.35) else Color3.new(1, 1, 1),
		})
	end
	local function button(text: string, color: string, x: number, y: number, w: number, run: () -> ())
		Kit.button(side, { text = text, color = color, textSize = 19, size = UDim2.fromOffset(w, 44), position = UDim2.fromOffset(x, y), onClick = run })
	end
	local maxed = item.level >= Config.MaxLevel
	button(if maxed then "Max level" else `⬆ Upgrade {short(PetMath.levelCost(item))}`, if maxed then "grey" else "purple", 10, 302, 242, function()
		act("petUpgrade", item.uid)
	end)
	button("Equip", "green", 10, 354, 117, function()
		act("petEquip", item.uid)
	end)
	button("Unequip", "red", 135, 354, 117, function()
		act("petUnequip", item.uid)
	end)
	if item.variant < #Config.Variants and not item.serial then
		button(`Fuse {Config.FuseCount} → {Config.Variants[item.variant + 1].id}`, "gold", 10, 406, 180, function()
			act("petFuse", item.uid)
		end)
		button("🗑️", "grey", 198, 406, 54, function()
			act("petRelease", item.uid)
		end)
	end
end

local function petsTab(body: Frame)
	local data = PetData.data
	Kit.label(body, `🐾 {#data.pets}/{data.capacity}   ·   Team {#data.equipped}/{data.slots}   ·   x{string.format("%.2f", data.multiplier)} Clicks`, {
		Size = UDim2.fromOffset(440, 34), TextSize = 19, TextXAlignment = Enum.TextXAlignment.Left,
	})
	Kit.button(body, { text = "Equip best", color = "blue", textSize = 17, size = UDim2.fromOffset(130, 34), position = UDim2.fromOffset(460, 0), onClick = function()
		act("petBest")
	end })
	local scroll = scroller(body, UDim2.fromOffset(0, 40), UDim2.new(0, 600, 1, -86))
	make("UIGridLayout", { CellSize = UDim2.fromOffset(87, 87), CellPadding = UDim2.fromOffset(8, 8), SortOrder = Enum.SortOrder.LayoutOrder }, scroll)

	local list = table.clone(data.pets)
	table.sort(list, function(a, b)
		local ea, eb = table.find(data.equipped, a.uid) ~= nil, table.find(data.equipped, b.uid) ~= nil
		if ea ~= eb then
			return ea
		end
		local pa, pb = PetMath.stats(a), PetMath.stats(b)
		if pa ~= pb then
			return pa > pb
		end
		return a.uid < b.uid
	end)
	if not findPet(selected) then
		selected = list[1] and list[1].uid
	end
	for order, item in list do
		local tile = petTile(scroll, item.pet, item.variant, "Lv " .. item.level, order, true)
		if table.find(data.equipped, item.uid) then
			Kit.label(tile, "✔", { Size = UDim2.fromOffset(24, 24), Position = UDim2.new(1, -26, 0, 2), TextSize = 22, TextColor3 = Kit.Green })
		end
		if item.uid == selected then
			(tile:FindFirstChildOfClass("UIStroke") :: UIStroke).Color = Color3.new(1, 1, 1)
		end
		tile.Activated:Connect(function()
			sound("Click")
			selected = item.uid
			scrolled = scroll.CanvasPosition
			render()
		end)
	end
	scroll.CanvasPosition = scrolled
	legend(body)
	local egg = cheapestEgg()
	Kit.button(body, {
		text = `🥚 {short(egg.cost)}`, color = "red", textSize = 20, size = UDim2.fromOffset(150, 38),
		position = UDim2.new(1, -428, 1, -38), onClick = function()
			act("hatch", egg.id)
		end,
	}) 
	detail(body, findPet(selected))
end

local function eggsTab(body: Frame)
	local data = PetData.data
	local luck = if player:GetAttribute("Pass_Lucky") then 2 else 1
	local scroll = scroller(body, UDim2.new(), UDim2.fromScale(1, 1))
	make("UIListLayout", { Padding = UDim.new(0, 12), SortOrder = Enum.SortOrder.LayoutOrder }, scroll)
	for order, egg in Config.Eggs do
		local open = PetMath.available(egg, os.time())
		local card = box(scroll, UDim2.new(), UDim2.new(1, 0, 0, 132), Color3.fromRGB(70, 150, 245), 12)
		card.LayoutOrder = order
		Kit.icon(card, "Egg_" .. egg.id, "🥚", { Size = UDim2.fromOffset(84, 96), Position = UDim2.fromOffset(10, 18) })
		Kit.label(card, egg.title .. (if egg.event then "  ⏳ Limited" else ""), {
			Size = UDim2.fromOffset(330, 30), Position = UDim2.fromOffset(104, 6), TextSize = 23, TextXAlignment = Enum.TextXAlignment.Left,
		})
		local weights, total = PetMath.weights(egg, luck)
		for i, entry in weights do
			local pet = Config.ById[entry.id]
			local chip = box(card, UDim2.fromOffset(104 + (i - 1) % 6 * 72, 40 + (i - 1) // 6 * 84), UDim2.fromOffset(66, 84), rarityColor(pet.rarity), 8)
			Kit.icon(chip, "Pet_" .. entry.id, pet.icon, { Size = UDim2.fromOffset(44, 40), Position = UDim2.fromOffset(11, 2) })
			Kit.label(chip, pet.title, { Size = UDim2.new(1, -2, 0, 20), Position = UDim2.fromOffset(1, 42), TextSize = 11 })
			local percent = entry.weight / total * 100
			Kit.label(chip, string.format(if percent < 1 then "%.2f%%" else "%.1f%%", percent), { Size = UDim2.new(1, 0, 0, 20), Position = UDim2.fromOffset(0, 62), TextSize = 14 })
		end
		local locked = data.rebirths < egg.rebirths
		local label = if not open then "Weekends only" elseif locked then `🔒 {egg.rebirths} rebirths` else `Hatch {short(egg.cost)}`
		Kit.button(card, {
			text = label, color = if locked or not open then "grey" else "green", textSize = 19, size = UDim2.fromOffset(160, 52),
			position = UDim2.new(1, -170, 0, 18), onClick = function()
				act("hatch", egg.id)
			end,
		})
		if not locked and open then
			Kit.button(card, {
				text = if data.auto == egg.id then "Stop auto" elseif player:GetAttribute("Pass_AutoHatch") then "Auto" else "Auto 🔒",
				color = if data.auto == egg.id then "red" else "purple", textSize = 16, size = UDim2.fromOffset(160, 38),
				position = UDim2.new(1, -170, 0, 80), onClick = function()
					act("autoHatch", egg.id)
				end,
			})
		end
	end
end

local function indexTab(body: Frame)
	local data = PetData.data
	local nextNeed, nextBoost
	for number, milestone in Progression.Index do
		if not data.claimed[tostring(number)] then
			nextNeed, nextBoost = milestone.need, milestone.boost
			break
		end
	end
	local track = box(body, UDim2.new(), UDim2.new(1, 0, 0, 36), Color3.fromRGB(225, 228, 240), 10)
	local fill = box(track, UDim2.new(), UDim2.fromScale(math.clamp(data.discoveries / (nextNeed or data.discoveries), 0.02, 1), 1), Color3.fromRGB(120, 230, 40), 10)
	fill.ZIndex = 1
	Kit.label(track, if nextNeed
		then `📖 {data.discoveries}/{nextNeed} discoveries · next reward +{math.floor(nextBoost * 100)}% Clicks`
		else `📖 {data.discoveries} discoveries · every milestone claimed`, { TextSize = 19, ZIndex = 3 })
	local moments = 0
	for _ in data.moments do
		moments += 1
	end
	Kit.label(body, `Pets and moments both count. Moments filmed: {moments}. Each district visited adds +{math.floor(Progression.ZoneBoost * 100)}%.`, {
		Size = UDim2.new(1, 0, 0, 24), Position = UDim2.fromOffset(0, 40), TextSize = 15,
	})
	local scroll = scroller(body, UDim2.fromOffset(0, 68), UDim2.new(1, 0, 1, -68))
	make("UIGridLayout", { CellSize = UDim2.fromOffset(96, 96), CellPadding = UDim2.fromOffset(8, 8), SortOrder = Enum.SortOrder.LayoutOrder }, scroll)
	for order, pet in Config.List do
		local known, found = false, 0
		for variant in Config.Variants do
			if data.discovered[pet.id .. ":" .. variant] then
				known = true
				found += 1
			end
		end
		petTile(scroll, pet.id, 1, if known then `{found}/{#Config.Variants}` else "???", order, known)
	end
end

local function rebirthTab(body: Frame)
	local data = PetData.data
	local card = box(body, UDim2.new(0.5, -300, 0, 16), UDim2.fromOffset(600, 420), Color3.fromRGB(150, 80, 235), 16)
	local now, after = ProgressMath.rebirthMultiplier(data.rebirths), ProgressMath.rebirthMultiplier(data.rebirths + 1)
	Kit.label(card, `🔄 Rebirth {data.rebirths}`, { Size = UDim2.new(1, 0, 0, 60), Position = UDim2.fromOffset(0, 14), TextSize = 40 })
	Kit.label(card, `x{string.format("%.2f", now)}  ➜  x{string.format("%.2f", after)} Clicks`, { Size = UDim2.new(1, 0, 0, 44), Position = UDim2.fromOffset(0, 90), TextSize = 32, TextColor3 = Kit.Gold })
	Kit.label(card, "Resets your Clicks and Clout.\nPets, items, house, cars and gear stay.\nRebirth 1 opens the Coast and Sunset Desert and the Desert Egg.\nRebirth 2 opens Snow Peaks and the Snow Egg.", {
		Size = UDim2.new(1, -40, 0, 120), Position = UDim2.fromOffset(20, 150), TextSize = 19,
	})
	local cash = (player :: any).leaderstats.Clicks.Value
	Kit.button(card, {
		text = `Rebirth for {short(data.rebirthCost)} Clicks`, color = if cash >= data.rebirthCost then "green" else "grey", textSize = 26,
		size = UDim2.fromOffset(420, 76), position = UDim2.new(0.5, -210, 1, -100), onClick = function()
			act("rebirth")
		end,
	})
end

-- the lobby rows come from the server's trade page
local function lobby(body: Frame, mine: number)
	task.spawn(function()
		local page = Net.get("Query"):InvokeServer("trade")
		if not page or mine ~= Window.token or tab ~= "Trade" or trade then
			return
		end
		local scroll = scroller(body, UDim2.new(), UDim2.fromScale(1, 1))
		make("UIListLayout", { Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder }, scroll)
		for order, row in page.rows do
			local frame = box(scroll, UDim2.new(), UDim2.new(1, 0, 0, if row.sub then 70 else 56), Color3.fromRGB(0, 185, 200), 10)
			frame.LayoutOrder = order
			Kit.label(frame, row.text .. (if row.sub then "\n" .. row.sub else ""), { Size = UDim2.new(1, -170, 1, 0), Position = UDim2.fromOffset(14, 0), TextSize = 19, TextXAlignment = Enum.TextXAlignment.Left })
			for _, button in row.buttons or {} do
				Kit.button(frame, { text = button.label, color = button.color, textSize = 18, size = UDim2.fromOffset(130, 44), position = UDim2.new(1, -140, 0.5, -22), onClick = function()
					act(button.action, button.arg)
					task.delay(0.6, function()
						if mine == Window.token and tab == "Trade" and not trade then
							render()
						end
					end)
				end })
			end
		end
	end)
end

local function itemTile(parent: Instance, entry: any, order: number): TextButton
	if entry.pet then
		local tile = petTile(parent, entry.pet, entry.variant, if entry.serial then "#" .. entry.serial else "Lv " .. entry.level, order, true)
		return tile
	end
	local tile = make("TextButton", { Text = "", AutoButtonColor = false, LayoutOrder = order, BackgroundColor3 = Color3.fromRGB(255, 196, 40) }, parent)
	Kit.round(tile, 10)
	Kit.outline(tile, 3)
	Kit.label(tile, entry.title, { TextSize = 13 })
	return tile
end

local function tradeView(body: Frame)
	local function column(x: number, title: string, list: { any }, color: Color3, click: ((any) -> ())?)
		local panel = box(body, UDim2.fromOffset(x, 0), UDim2.new(0, 280, 1, -60), color, 12)
		Kit.label(panel, title, { Size = UDim2.new(1, 0, 0, 30), TextSize = 19 })
		local scroll = scroller(panel, UDim2.fromOffset(2, 32), UDim2.new(1, -4, 1, -36))
		make("UIGridLayout", { CellSize = UDim2.fromOffset(78, 78), CellPadding = UDim2.fromOffset(7, 7), SortOrder = Enum.SortOrder.LayoutOrder }, scroll)
		for order, entry in list do
			local tile = itemTile(scroll, entry, order)
			if entry.held then
				Kit.label(tile, "⏳", { Size = UDim2.fromOffset(24, 24), TextSize = 18 })
			end
			if click then
				tile.Activated:Connect(function()
					click(entry)
				end)
			end
		end
	end
	local function offer(entry: any)
		act("tradeOffer", entry.uid)
	end
	local offered = {}
	for _, entry in trade.give do
		offered[entry.uid] = true
	end
	local rest = {}
	for _, entry in trade.inventory do
		if not offered[entry.uid] then
			table.insert(rest, entry)
		end
	end
	column(0, "Your items (click to offer)", rest, Color3.fromRGB(105, 100, 190), offer)
	column(292, "You give", trade.give, Color3.fromRGB(240, 120, 40), offer)
	column(584, trade.partner .. " gives", trade.receive, Color3.fromRGB(60, 190, 60))
	Kit.label(body, `You {trade.stage}/2 · them {trade.theirStage}/2`, { Size = UDim2.fromOffset(280, 48), Position = UDim2.new(0, 0, 1, -50), TextSize = 20 })
	Kit.button(body, { text = if trade.stage == 0 then "Confirm" else "Confirm again", color = "green", textSize = 24, size = UDim2.fromOffset(280, 50), position = UDim2.new(0, 292, 1, -50), onClick = function()
		act("tradeConfirm")
	end })
	Kit.button(body, { text = "Cancel", color = "red", textSize = 24, size = UDim2.fromOffset(280, 50), position = UDim2.new(0, 584, 1, -50), onClick = function()
		act("tradeCancel")
	end })
end

function render()
	local tabs = {}
	local index = 1
	for i, entry in TABS do
		if entry[1] == tab then
			index = i
		end
		table.insert(tabs, { label = entry[1], color = entry[2], run = function()
			sound("Click")
			tab = entry[1]
			render()
		end })
	end
	local titles = { Pets = "MY PETS", Eggs = "EGGS", Index = "INDEX", Rebirth = "REBIRTH", Trade = "TRADING" }
	token = Window.open(titles[tab], "🐾", "pink", tabs, index, SIZE)
	if PetsWindow.onShow then
		PetsWindow.onShow()
	end
	local body = Window.clear()
	if tab == "Trade" then
		if trade then
			tradeView(body)
		else
			lobby(body, token)
		end
	elseif not PetData.data then
		Kit.label(body, "Loading your save...", { TextSize = 24 })
	elseif tab == "Pets" then
		petsTab(body)
	elseif tab == "Eggs" then
		eggsTab(body)
	elseif tab == "Index" then
		indexTab(body)
	else
		rebirthTab(body)
	end
end

local function showing(): boolean
	return Window.isOpen() and token == Window.token
end

function PetsWindow.open(name: string)
	tab = name
	scrolled = Vector2.zero
	render()
end

local function burst(name: string)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root then
		Vfx(name, (root.CFrame * CFrame.new(0, 0, -5)).Position)
	end
end

local revealing: ScreenGui?

-- the egg shakes, cracks, and the pets pop out over turning rays
local function reveal(pets: { any }, egg: string?, quick: boolean)
	if revealing then
		revealing:Destroy()
	end
	if egg then
		sound("Whoosh")
		Juice.egg(function(parent)
			return Kit.icon(parent, "Egg_" .. egg, "🥚")
		end, if quick then 0.6 else 1.5)
	else
		Juice.flash(Color3.new(1, 1, 1), 0.9)
	end
	local gui = make("ScreenGui", { Name = "CaughtReveal", DisplayOrder = 29, ResetOnSpawn = false }, player.PlayerGui)
	revealing = gui
	local best = 1
	for i, result in pets do
		local pet = Config.ById[result.pet]
		local rank = 1
		for order, rarity in Config.Rarities do
			if rarity.id == pet.rarity then
				rank = order
			end
		end
		best = math.max(best, rank)
		local color = rarityColor(pet.rarity)
		local frame = make("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, (i - (#pets + 1) / 2) * 220, 0.45, 0),
			Size = UDim2.fromOffset(190, 250), BackgroundTransparency = 1,
		}, gui)
		local scale = make("UIScale", { Scale = 0.05 }, frame)
		Juice.rays(frame, color:Lerp(Color3.new(1, 1, 1), 0.35), 300 + rank * 50, UDim2.fromOffset(95, 95))
		local tile = petTile(frame, result.pet, result.variant, nil, 1, true)
		tile.Size = UDim2.fromOffset(190, 190)
		tile.ZIndex = 2
		Kit.label(frame, PetMath.title(result) .. (if result.serial then ` #{result.serial}` else ""), {
			Size = UDim2.new(1, 60, 0, 34), Position = UDim2.fromOffset(-30, 194), TextSize = 25, ZIndex = 3,
		})
		Kit.label(frame, string.upper(pet.rarity) .. (if rank >= 4 then "!!!" elseif rank == 3 then "!" else ""), {
			Size = UDim2.new(1, 60, 0, 30), Position = UDim2.fromOffset(-30, 226), TextSize = 22, ZIndex = 3,
			TextColor3 = color:Lerp(Color3.new(1, 1, 1), 0.3),
		})
		TweenService:Create(scale, TweenInfo.new(0.45, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	end
	sound("Sparkle")
	Juice.confetti(if best >= 4 then 140 else 25 + best * 12)
	if best >= 3 then
		sound("Confetti")
		sound("LevelUp")
	end
	if best >= 4 then
		sound("BigWin")
		burst("BigWin")
		task.delay(0.3, Juice.flash, rarityColor(Config.Rarities[best].id), 0.6)
	end
	task.delay(if quick then 1 else 2.2 + (if best >= 4 then 1.2 else 0), function()
		if revealing == gui then
			revealing = nil
		end
		gui:Destroy()
	end)
end

-- the art's Assets.HatchShow when it is there
local function show(): any
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local module = assets and assets:FindFirstChild("HatchShow")
	if module then
		local ok, result = pcall(require, module)
		return ok and result or nil
	end
	return nil
end

local function described(petId: string, variant: number, new: boolean?): any
	local pet = Config.ById[petId]
	local kind = Config.Variants[variant].id
	return { id = petId, name = pet.title, rarity = pet.rarity, variant = if kind == "" then "Normal" else kind, new = new == true }
end

local function hatched(egg: string, pets: { any }, fast: boolean)
	local theirs = show()
	if theirs then
		local list = {}
		for _, result in pets do
			table.insert(list, described(result.pet, result.variant, result.new))
		end
		if pcall(theirs.play, { egg = egg, pets = list, fast = fast }) then
			return
		end
	end
	reveal(pets, egg, fast)
end

local function fused(result: any)
	local theirs = show()
	if theirs and theirs.fuse then
		local from = {}
		for _ = 1, Config.FuseCount do
			table.insert(from, described(result.pet, result.from))
		end
		if pcall(theirs.fuse, { from = from, to = described(result.pet, result.variant, true) }) then
			return
		end
	end
	reveal({ result }, nil, false)
end

function PetsWindow.start()
	PetData.changed:Connect(function()
		if showing() and tab ~= "Trade" then
			local scroll = (Window.body :: Frame):FindFirstChildOfClass("ScrollingFrame")
			scrolled = if scroll then scroll.CanvasPosition else Vector2.zero
			render()
		end
	end)
	Net.get("Trade").OnClientEvent:Connect(function(data)
		local wasOpen = trade ~= nil
		trade = data
		if data then
			if not wasOpen or (showing() and tab == "Trade") then
				tab = "Trade"
				render()
			end
		elseif wasOpen and showing() then
			render()
		end
	end)
	Net.get("Notice").OnClientEvent:Connect(function(kind, payload)
		if kind == "hatched" then
			burst("HatchCharge")
			local auto = PetData.data ~= nil and PetData.data.auto ~= nil
			task.spawn(function()
				hatched(payload.egg, payload.pets, auto)
				burst("HatchBurst")
			end)
		elseif kind == "fused" then
			burst("FuseBurst")
			sound("Fuse")
			task.spawn(fused, payload)
		elseif kind == "rebirthed" then
			burst("RebirthBurst")
			Juice.flash(Color3.fromRGB(200, 130, 255))
			Juice.confetti(160)
			sound("Rebirth")
			sound("LevelUp")
		elseif kind == "traded" then
			burst("TradeBurst")
			sound("TradeDone")
		elseif kind == "quest" then
			burst("QuestBurst")
			sound("QuestDone")
		elseif kind == "levelled" then
			burst("LevelUpBurst")
		elseif kind == "egg" then
			PetsWindow.open("Eggs")
		elseif kind == "fusion" then
			PetsWindow.open("Pets")
		end
	end)
end

return PetsWindow

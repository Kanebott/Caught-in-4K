--[[
Clips are sent from the Newsroom (queue, front page bonus, city billboards), from
a home with a PC (faster, the desk's multiplier), or from a free Wi-Fi spot
(squeezed to 480p, smaller reward). The server decides where
the player is standing, how long it takes and what it pays.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Game)
local Career = require(ReplicatedStorage.Shared.Config.Career)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Net = require(ReplicatedStorage.Shared.Net)
local Scoring = require(ReplicatedStorage.Shared.Scoring)
local EconomyMath = require(ReplicatedStorage.Shared.Logic.Economy)

local Clips = require(script.Parent.Clips)
local Data = require(script.Parent.Data)
local Stats = require(script.Parent.Stats)
local World = require(script.Parent.World)
local Progress = require(script.Parent.Progress)
local Rivals = require(script.Parent.Rivals)
local RateLimit = require(script.Parent.RateLimit)
local Inventory = require(script.Parent.Inventory)
local Homes = require(script.Parent.Homes)
local Pages = require(script.Parent.Pages)
local Collection = require(script.Parent.Collection)

local Upload = {}

local uploaders: { [number]: { [number]: boolean } } = {} -- moment uid -> userIds
local counts: { [Player]: number } = {}
local scenes: { [Player]: { [string]: number } } = {} -- what each player has already posted
local sending: { [Player]: string } = {} -- where each upload in progress comes from

local function rootOf(player: Player): BasePart?
	local character = player.Character
	return character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
end

-- "newsroom", "home" or "wifi", with the desk multiplier and whether the line is skipped
local function place(player: Player): (string?, number, boolean)
	local root = rootOf(player)
	if not root then
		return nil, 0, false
	end
	local bonus, instant = Homes.uploadDesk(player)
	if bonus then
		return "home", bonus, instant
	end
	if (root.Position - World.newsroom.Position).Magnitude <= Config.Upload.Radius then
		return "newsroom", 0, false
	end
	for _, spot in World.wifi do
		if (root.Position - spot.Position).Magnitude <= Config.Upload.Radius then
			return "wifi", 0, false
		end
	end
	return nil, 0, false
end

local function byId(list, id)
	for _, entry in list do
		if entry.id == id then
			return entry
		end
	end
	return list[1]
end

-- the best shot of each Newsroom upload goes on the city's billboards
local function billboard(player: Player, title: string, clicks: number)
	for _, board in World.billboards do
		local gui = board:FindFirstChild("FrontPage") :: SurfaceGui?
		if not gui then
			local new = Instance.new("SurfaceGui")
			new.Name = "FrontPage"
			new.Face = Enum.NormalId.Front
			new.LightInfluence = 0
			local label = Instance.new("TextLabel")
			label.Size = UDim2.fromScale(1, 1)
			label.BackgroundColor3 = Color3.fromRGB(16, 18, 26)
			label.TextColor3 = Color3.new(1, 1, 1)
			label.Font = Enum.Font.GothamBold
			label.TextScaled = true
			label.Parent = new
			new.Parent = board
			board.Transparency = 0
			gui = new
		end
		((gui :: SurfaceGui):FindFirstChildOfClass("TextLabel") :: TextLabel).Text = `📰 FRONT PAGE\n{title}\nby {player.DisplayName} · {clicks} Clicks`
	end
end

local function finish(player: Player, clipId: number, caption: string, where: string, deskBonus: number)
	local data = Data.get(player)
	local clip = data and Clips.take(player, clipId)
	if not data or not clip then
		if data then
			Clips.discard(player, clipId) -- whatever it was, it must not block the card
			Net.get("Notice"):FireClient(player, "toast", "That clip could not be sent and was removed.")
		end
		return
	end

	local moment = clip.momentId and Moments[clip.momentId]
	local trending = moment ~= nil and ReplicatedStorage:GetAttribute("TrendMood") == moment.mood
	local clicks, parts
	if moment then
		local mine = uploaders[clip.uid] or {}
		uploaders[clip.uid] = mine
		local earlier = 0
		for userId in mine do
			if userId ~= player.UserId then
				earlier += 1
			end
		end
		clicks, parts = Scoring.clicks({
			rarity = moment.rarity,
			framing = clip.framing,
			hook = clip.hook,
			payoff = clip.payoff,
			ageSeconds = workspace:GetServerTimeNow() - clip.recordedAt,
			earlierUploaders = earlier,
			ownRepeat = mine[player.UserId] == true,
			trending = trending,
			captionMatches = caption == moment.caption,
			mashup = clip.mashup,
			photobombed = clip.photobombed,
		})
		mine[player.UserId] = true
		-- whatever else was going on in the frame counts too
		if clip.points > 0 then
			local bonus = 1 + clip.points / Config.Scene.MomentBonusDivisor
			clicks = math.floor(clicks * bonus + 0.5)
			table.insert(parts, { label = "Chaos in frame", multiplier = bonus })
		end
	else
		local mine = scenes[player] or {}
		scenes[player] = mine
		local repeats = mine[clip.signature] or 0
		mine[clip.signature] = repeats + 1
		clicks, parts = Scoring.scene(clip.points, repeats, workspace:GetServerTimeNow() - clip.recordedAt)
	end

	for _, attachment in Career.Attachments do
		if data.owned[attachment.id] then
			local extra = attachment.always + (if clip.night then attachment.night else 0)
			if extra > 0 then
				clicks = math.floor(clicks * (1 + extra) + 0.5)
				table.insert(parts, { label = attachment.title, multiplier = 1 + extra })
			end
		end
	end

	local rare = ({ Golden = 2, Rainbow = 5 } :: any)[clip.variant or ""]
	if rare then
		clicks *= rare
		table.insert(parts, { label = clip.variant .. " moment", multiplier = rare })
	end

	local payout, label, multiplier = EconomyMath.payout(clicks, where, deskBonus)
	if multiplier ~= 1 then
		table.insert(parts, { label = label, multiplier = multiplier })
	end
	data.totals[if where == "newsroom" then "frontPage" else where] += 1
	clip.quality = EconomyMath.quality(where)

	local friends = Stats.friendBonus(player, Config.Social.FriendCashBonus, Config.Social.MaxFriendBonus)
	-- pets, rebirths, the index and passes
	local boost = Collection.clickMultiplier(player)
	if boost > 1.001 then
		table.insert(parts, { label = "Pets & rebirth", multiplier = boost })
	end
	local cash = math.floor(payout * Config.Score.CashPerClick * (1 + friends) * boost)
	local followers = math.floor(payout * Config.Score.FollowersPerClick * (if player:GetAttribute("Pass_DoubleClout") then 2 else 1))
	local likes = math.floor(payout * Config.Score.LikesPerClick)
	Stats.add(player, "likes", likes, "upload")
	Stats.add(player, "cash", cash, "upload")
	Stats.add(player, "followers", followers, "upload")
	Progress.uploaded(player, clip, payout, trending)
	Rivals.uploaded(player, payout)
	Homes.refresh(player)
	if where == "newsroom" then
		billboard(player, clip.title, payout)
	end

	counts[player] = (counts[player] or 0) + 1
	Stats.funnel(player, if counts[player] > 1 then 5 else 4)
	Stats.event(player, "Upload_" .. (if moment then moment.rarity else "Scene"), payout)
	Net.get("Notice"):FireClient(player, "uploaded", {
		title = clip.title,
		rating = clip.rating,
		likes = likes,
		quality = clip.quality,
		cash = cash,
		clicks = payout,
		followers = followers,
		parts = parts,
		pose = if Inventory.has(player, "PoseBackflip") then "backflip" elseif Inventory.has(player, "PoseSpin") then "spin" else "hop",
	})
end

local function onUpload(player: Player, clipId: any, caption: any)
	if type(clipId) ~= "number" or type(caption) ~= "string" or sending[player] or not RateLimit.check(player, "upload", 1) then
		return
	end
	local data = Data.get(player)
	local where, deskBonus, instant = place(player)
	if not data or not where then
		Net.get("Notice"):FireClient(player, "toast", "Upload at the 📰 Newsroom, your PC, or a 📶 free Wi-Fi spot.")
		return
	end
	local waiting = 0
	for _, other in sending do
		if other == "newsroom" then
			waiting += 1
		end
	end
	local seconds = EconomyMath.uploadSeconds(byId(Career.Uplinks, data.uplink).seconds, where, waiting)
	if where == "home" and Homes.hasDish(player) then
		seconds *= Career.DishSpeed
	end
	if player:GetAttribute("Pass_FastUpload") then
		seconds *= 0.5
	end
	seconds = if instant then 0 else seconds

	sending[player] = where
	Net.get("Notice"):FireClient(player, "uploading", seconds)
	task.delay(seconds, function()
		-- walking away cancels it
		local still = sending[player] == where and player.Parent and place(player) == where
		sending[player] = nil
		if still then
			finish(player, clipId, caption, where, deskBonus)
		elseif player.Parent then
			Net.get("Notice"):FireClient(player, "toast", "Upload cancelled. Stay put until it finishes.")
		end
	end)
end

function Upload.start()
	Pages.action("discardClip", function(player, clipId)
		if type(clipId) == "number" and not sending[player] then
			Clips.discard(player, clipId)
		end
		return nil
	end)
	Net.get("Upload").OnServerEvent:Connect(onUpload)
end

function Upload.remove(player: Player)
	counts[player] = nil
	scenes[player] = nil
	sending[player] = nil
end

return Upload

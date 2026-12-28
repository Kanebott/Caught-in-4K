local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Game)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Net = require(ReplicatedStorage.Shared.Net)
local Scoring = require(ReplicatedStorage.Shared.Scoring)

local Clips = require(script.Parent.Clips)
local Data = require(script.Parent.Data)
local Stats = require(script.Parent.Stats)
local World = require(script.Parent.World)
local Progress = require(script.Parent.Progress)
local Rivals = require(script.Parent.Rivals)
local RateLimit = require(script.Parent.RateLimit)
local Inventory = require(script.Parent.Inventory)
local Homes = require(script.Parent.Homes)

local Upload = {}

local uploaders: { [number]: { [number]: boolean } } = {} -- moment uid -> userIds
local counts: { [Player]: number } = {}
local scenes: { [Player]: { [string]: number } } = {} -- what each player has already posted

local function onUpload(player: Player, clipId: any, caption: any)
	if type(clipId) ~= "number" or type(caption) ~= "string" or not RateLimit.check(player, "upload", 1) then
		return
	end
	local rootPart = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not rootPart or not World.nearUpload(rootPart.Position, Config.Upload.Radius) then
		Net.get("Notice"):FireClient(player, "toast", "Get closer to a Wi-Fi spot.")
		return
	end
	if not Data.get(player) then
		return
	end
	local clip = Clips.take(player, clipId)
	if not clip then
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

	local friends = Stats.friendBonus(player, Config.Social.FriendCashBonus, Config.Social.MaxFriendBonus)
	local cash = math.floor(clicks * Config.Score.CashPerClick * (1 + friends))
	local followers = math.floor(clicks * Config.Score.FollowersPerClick)
	local likes = math.floor(clicks * Config.Score.LikesPerClick)
	Stats.add(player, "likes", likes, "upload")
	Stats.add(player, "clicks", clicks, "upload")
	Stats.add(player, "cash", cash, "upload")
	Stats.add(player, "followers", followers, "upload")
	Progress.uploaded(player, clip, clicks, trending)
	Rivals.uploaded(player, clicks)
	Homes.refresh(player)

	counts[player] = (counts[player] or 0) + 1
	Stats.funnel(player, if counts[player] > 1 then 5 else 4)
	Stats.event(player, "Upload_" .. (if moment then moment.rarity else "Scene"), clicks)
	Net.get("Notice"):FireClient(player, "uploaded", {
		title = clip.title,
		rating = clip.rating,
		likes = likes,
		clicks = clicks,
		cash = cash,
		followers = followers,
		parts = parts,
		pose = if Inventory.has(player, "PoseBackflip") then "backflip" elseif Inventory.has(player, "PoseSpin") then "spin" else "hop",
	})
end

function Upload.start()
	Net.get("Upload").OnServerEvent:Connect(onUpload)
end

function Upload.remove(player: Player)
	counts[player] = nil
	scenes[player] = nil
end

return Upload

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Game)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Net = require(ReplicatedStorage.Shared.Net)
local Scoring = require(ReplicatedStorage.Shared.Scoring)

local Clips = require(script.Parent.Clips)
local Stats = require(script.Parent.Stats)
local World = require(script.Parent.World)
local RateLimit = require(script.Parent.RateLimit)

local Upload = {}

local uploaders: { [number]: { [number]: boolean } } = {} -- moment uid -> userIds
local counts: { [Player]: number } = {}

local function onUpload(player: Player, clipId: any, caption: any)
	if type(clipId) ~= "number" or type(caption) ~= "string" or not RateLimit.check(player, "upload", 1) then
		return
	end
	local rootPart = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not rootPart or (rootPart.Position - World.uploadSpot.Position).Magnitude > Config.Upload.Radius then
		Net.get("Notice"):FireClient(player, "toast", "Get closer to the Wi-Fi spot.")
		return
	end
	local clip = Clips.take(player, clipId)
	if not clip then
		return
	end

	local moment = Moments[clip.momentId]
	local mine = uploaders[clip.uid] or {}
	uploaders[clip.uid] = mine
	local earlier = 0
	for userId in mine do
		if userId ~= player.UserId then
			earlier += 1
		end
	end

	local clicks, parts = Scoring.clicks({
		rarity = moment.rarity,
		framing = clip.framing,
		hook = clip.hook,
		payoff = clip.payoff,
		ageSeconds = workspace:GetServerTimeNow() - clip.recordedAt,
		earlierUploaders = earlier,
		ownRepeat = mine[player.UserId] == true,
		trending = ReplicatedStorage:GetAttribute("TrendMood") == moment.mood,
		captionMatches = caption == moment.captions.match,
	})
	mine[player.UserId] = true

	local cash = math.floor(clicks * Config.Score.CashPerClick)
	local followers = math.floor(clicks * Config.Score.FollowersPerClick)
	Stats.reward(player, clicks, cash, followers)

	counts[player] = (counts[player] or 0) + 1
	Stats.funnel(player, if counts[player] > 1 then 5 else 4)
	Net.get("Notice"):FireClient(player, "uploaded", {
		title = moment.title,
		clicks = clicks,
		cash = cash,
		followers = followers,
		parts = parts,
	})
end

function Upload.start()
	Net.get("Upload").OnServerEvent:Connect(onUpload)
end

function Upload.remove(player: Player)
	counts[player] = nil
end

return Upload

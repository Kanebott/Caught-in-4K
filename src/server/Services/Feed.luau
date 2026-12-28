--[[
CloutFeed: players post their uploaded clips to everyone in the server. Only clips
the server itself judged can be posted, captions are presets, and a like pays the
author once per viewer.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Career = require(ReplicatedStorage.Shared.Config.Career)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Net = require(ReplicatedStorage.Shared.Net)

local Data = require(script.Parent.Data)
local Stats = require(script.Parent.Stats)
local Pages = require(script.Parent.Pages)
local World = require(script.Parent.World)

local Feed = {}

local posts: { any } = {} -- newest first
local nextId = 0

local function find(id: any): any
	for _, post in posts do
		if post.id == id then
			return post
		end
	end
	return nil
end

local function add(post: any)
	nextId += 1
	post.id, post.likes, post.liked = nextId, post.likes or 0, {}
	table.insert(posts, 1, post)
	posts[Career.Feed.Keep + 1] = nil
end

-- the town's own cameras circle a few moments, so there is always something to scroll
local function cityCam()
	local ids = {}
	for id, moment in Moments do
		if World.markers[id] and not moment.wild then
			table.insert(ids, id)
		end
	end
	table.sort(ids)
	local random = Random.new()
	for _ = 1, math.min(8, #ids) do
		local id = table.remove(ids, random:NextInteger(1, #ids)) :: string
		local moment, at = Moments[id], World.markers[id]
		local target = at.Position + Vector3.new(0, 3, 0)
		local path, start = {}, random:NextNumber(0, math.pi * 2)
		local ending
		for key in moment.endings do
			ending = key
			break
		end
		for step = 0, math.floor(moment.duration / 0.5) do
			local t = step * 0.5
			local angle = start + t * 0.12
			local eye = target + Vector3.new(math.cos(angle) * 24, 8, math.sin(angle) * 24)
			local cf = CFrame.lookAt(eye, target)
			local rx, ry = cf:ToOrientation()
			table.insert(path, { t, eye.X, eye.Y, eye.Z, rx, ry })
		end
		local _, yaw = at:ToOrientation()
		local clicks = random:NextInteger(80, 900)
		add({
			authorId = 0, author = "CityCam", title = moment.title, clicks = clicks, likes = random:NextInteger(12, 4000),
			clip = { momentId = id, ending = ending, fov = 55, clicks = clicks, origin = { at.X, at.Y, at.Z, yaw }, path = path },
		})
	end
end

local function send(player: Player)
	local list = {}
	for _, post in posts do
		table.insert(list, {
			id = post.id, author = post.author, title = post.title, clicks = post.clicks, likes = post.likes,
			liked = post.liked[player.UserId] == true, mine = post.authorId == player.UserId, clip = post.clip,
		})
	end
	Net.get("Notice"):FireClient(player, "feed", list)
end

local function publish(player: Player, clip: any): boolean
	for _, post in posts do
		if post.authorId == player.UserId and post.clip.at == clip.at then
			return false
		end
	end
	local moment = clip.momentId and Moments[clip.momentId]
	add({
		authorId = player.UserId, author = player.DisplayName, clip = clip, clicks = clip.clicks,
		title = if moment then moment.title else clip.title or "Clip",
	})
	return true
end
-- every upload goes straight onto the feed
Feed.publish = publish

function Feed.start()
	cityCam()
	Pages.action("feedOpen", function(player)
		send(player)
		return nil
	end)
	Pages.action("post", function(player, index)
		local data = Data.get(player)
		local clip = data and type(index) == "number" and data.bestClips[index]
		if not data or not clip then
			return nil
		end
		if not publish(player, clip) then
			return "Already posted."
		end
		data.totals.posts += 1
		Net.get("Notice"):FireAllClients("news", `📱 {player.DisplayName} posted on CloutFeed`)
		return "Posted!"
	end)
	Pages.action("feedLike", function(player, id)
		local post = find(id)
		if not post or post.authorId == player.UserId or post.liked[player.UserId] then
			return nil
		end
		post.liked[player.UserId] = true
		post.likes += 1
		local author = Players:GetPlayerByUserId(post.authorId)
		if author and post.likes <= Career.Feed.MaxLikesPaid then
			Stats.add(author, "likes", 1, "feed")
			Stats.add(author, "followers", Career.Feed.CloutPerLike, "feed")
		end
		return nil
	end)
end

return Feed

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

local function page(player: Player)
	local rows = {}
	for _, post in posts do
		local liked = post.liked[player.UserId]
		table.insert(rows, {
			text = `🎞️ {post.title}`,
			sub = `@{post.author} · {post.clip.quality or "4K"} · {post.clicks} Clicks · ❤️ {post.likes}`,
			buttons = {
				{ label = "Watch", color = "blue", action = "feedWatch", arg = post.id },
				{ label = if liked then "Liked" else "Like", color = if liked or post.authorId == player.UserId then "grey" else "pink", action = "feedLike", arg = post.id },
			},
		})
	end
	if #rows == 0 then
		table.insert(rows, { text = "Nothing posted yet", sub = "Post a clip from Index > My clips." })
	end
	return "CloutFeed", rows
end

function Feed.start()
	Pages.page("feed", page)
	Pages.action("post", function(player, index)
		local data = Data.get(player)
		local clip = data and type(index) == "number" and data.bestClips[index]
		if not data or not clip then
			return nil
		end
		for _, post in posts do
			if post.authorId == player.UserId and post.clip.at == clip.at then
				return "Already posted."
			end
		end
		nextId += 1
		local moment = clip.momentId and Moments[clip.momentId]
		table.insert(posts, 1, {
			id = nextId, authorId = player.UserId, author = player.DisplayName, clip = clip, clicks = clip.clicks,
			title = if moment then moment.title else clip.title or "Clip", likes = 0, liked = {},
		})
		posts[Career.Feed.Keep + 1] = nil
		data.totals.posts += 1
		Net.get("Notice"):FireAllClients("news", `📱 {player.DisplayName} posted on CloutFeed`)
		return "Posted!", "feed"
	end)
	Pages.action("feedWatch", function(player, id)
		local post = find(id)
		if post then
			Net.get("Notice"):FireClient(player, "replay", post.clip)
		end
		return nil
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
		return nil, "feed"
	end)
end

return Feed

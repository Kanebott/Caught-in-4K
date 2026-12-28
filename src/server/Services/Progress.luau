--[[
Everything that grows with uploads: contracts, daily reward, emotion album,
best clips, event tokens, season points, reputation and titles.
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Game)
local Live = require(ReplicatedStorage.Shared.Config.Live)
local Moments = require(ReplicatedStorage.Shared.Config.Moments)
local Net = require(ReplicatedStorage.Shared.Net)
local Daily = require(ReplicatedStorage.Shared.Logic.Daily)

local Data = require(script.Parent.Data)
local Stats = require(script.Parent.Stats)
local Pages = require(script.Parent.Pages)
local Inventory = require(script.Parent.Inventory)
local Feed = require(script.Parent.Feed)

local Progress = {}

local ALBUM_GOOD = 150 -- clicks that count as a "great clip" for the album
local BEST_CLIPS = 6

local function toast(player: Player, text: string)
	Pages.toast(player, text)
end

function Progress.eventIndex(): number
	return math.floor((os.time() - Live.Epoch) / (Live.EventDays * 86400)) + 1
end

function Progress.seasonIndex(): number
	return math.floor((os.time() - Live.Epoch) / (Live.SeasonDays * 86400)) + 1
end

local function refresh(data: any)
	Daily.refresh(data.contracts, Daily.dayOf(os.time()))
	if data.event.index ~= Progress.eventIndex() then
		data.event = { index = Progress.eventIndex(), tokens = 0, bought = {} }
	end
	if data.season.index ~= Progress.seasonIndex() then
		data.season = { index = Progress.seasonIndex(), points = 0, claimed = {} }
	end
end

local function contract(player: Player, data: any, kind: string)
	local cash = Daily.progress(data.contracts, kind)
	if cash > 0 then
		Stats.add(player, "cash", cash, "contract")
		toast(player, "✅ Contract done: +" .. cash .. " Clicks")
		Net.get("Notice"):FireClient(player, "quest")
	end
end

-- serialisable copy of a clip for saving: CFrames become 6 rounded numbers
local function pack(clip: any, clicks: number)
	local path = {}
	for _, frame in clip.path do
		local cf: CFrame = frame[2]
		local rx, ry = cf:ToOrientation()
		local p = cf.Position
		local function r(n)
			return math.floor(n * 100 + 0.5) / 100
		end
		table.insert(path, { r(frame[1]), r(p.X), r(p.Y), r(p.Z), r(rx), r(ry) })
	end
	local x, y, z = clip.origin.Position.X, clip.origin.Position.Y, clip.origin.Position.Z
	local _, yaw = clip.origin:ToOrientation()
	return {
		momentId = clip.momentId, title = clip.title, ending = clip.ending, clicks = clicks, fov = clip.fov,
		origin = { x, y, z, yaw }, path = path, at = os.time(), quality = clip.quality, variant = clip.variant, cast = clip.cast,
	}
end

function Progress.uploaded(player: Player, clip: any, clicks: number, trending: boolean)
	local data = Data.get(player)
	if not data then
		return
	end
	refresh(data)
	local moment = clip.momentId and Moments[clip.momentId]
	data.uploads += 1
	contract(player, data, "upload")

	if moment then
		data.index[clip.momentId] = math.max(data.index[clip.momentId] or 0, clicks)
		if clip.hook then
			contract(player, data, "hook")
		end
		if clip.payoff then
			contract(player, data, "payoff")
		end
		if trending then
			contract(player, data, "moods")
		end
		if moment.rarity == "Rare" or moment.rarity == "Legendary" then
			contract(player, data, "rare")
		end

		local entry = data.album[moment.mood]
		if clicks >= ALBUM_GOOD and (not entry or clicks > entry.clicks) then
			data.album[moment.mood] = { momentId = clip.momentId, clicks = clicks }
			if not entry then
				toast(player, "📔 Album: " .. moment.mood .. " filled!")
			end
		end
	end

	local packed = pack(clip, clicks)
	Feed.publish(player, packed)
	table.insert(data.bestClips, packed)
	table.sort(data.bestClips, function(a, b)
		return a.clicks > b.clicks
	end)
	while #data.bestClips > BEST_CLIPS do
		table.remove(data.bestClips)
	end

	local event = Live.Events[data.event.index]
	if event and clip.momentId and table.find(event.moments, clip.momentId) then
		data.event.tokens += 10
		toast(player, "🎟️ +10 event tokens")
	end
	data.season.points += 1
end

function Progress.help(player: Player, followers: number)
	local data = Data.get(player)
	if not data then
		return
	end
	refresh(data)
	Stats.add(player, "reputation", 1, "help")
	Stats.add(player, "followers", followers, "help")
	contract(player, data, "help")
end

local function contractsPage(player: Player)
	local data = Data.get(player)
	if not data then
		return "Contracts", {}
	end
	refresh(data)
	local rows = {}
	for _, c in data.contracts.list do
		table.insert(rows, { text = c.text, sub = `{c.progress}/{c.target}   reward {c.cash} Clicks` })
	end
	if #data.contracts.list == 0 then
		table.insert(rows, { text = "All contracts done. New ones tomorrow." })
	end
	return "Daily contracts", rows
end

local function albumPage(player: Player)
	local data = Data.get(player)
	local moods, seen = {}, {}
	for _, moment in Moments do
		if not seen[moment.mood] then
			seen[moment.mood] = true
			table.insert(moods, moment.mood)
		end
	end
	table.sort(moods)
	local rows, filled = {}, 0
	for _, mood in moods do
		local entry = data and data.album[mood]
		if entry then
			filled += 1
		end
		table.insert(rows, {
			text = (if entry then "✅ " else "⬜ ") .. mood,
			sub = if entry then `{Moments[entry.momentId].title} · {entry.clicks} Clicks` else `Upload a clip with {ALBUM_GOOD}+ clicks`,
		})
	end
	return `Emotion album {filled}/{#moods}`, rows
end

local function clipsPage(player: Player)
	local data = Data.get(player)
	local rows = {}
	for index, clip in data and data.bestClips or {} do
		local title = if clip.momentId then Moments[clip.momentId] and Moments[clip.momentId].title else clip.title
		if title then
			table.insert(rows, {
				text = `🎞️ {title}`,
				sub = clip.clicks .. " Clicks",
				buttons = {
					{ label = "Watch", color = "blue", action = "watch", arg = index },
					{ label = "Post", color = "pink", action = "post", arg = index },
					{ label = "Frame", color = "gold", action = "frame", arg = index },
				},
			})
		end
	end
	if #rows == 0 then
		table.insert(rows, { text = "No clips yet", sub = "Film anything and upload it at the Newsroom." })
	end
	return "My best clips", rows
end

local MOOD_ICONS = {
	Funny = "😂", Cute = "🥰", Heartwarming = "💛", Sad = "😢", Angry = "😡", Scary = "👻",
	Surprising = "😲", Cringe = "😬", Epic = "⚡", Weird = "🌀", Satisfying = "✨", Romantic = "💘", Awkward = "😳",
}

-- the collection: every scripted moment of one rarity, dark until you have filmed it
local function indexPage(rarity: string)
	return function(player: Player)
		local data = Data.get(player)
		local ids = {}
		for id, moment in Moments do
			if moment.rarity == rarity and not moment.tool then
				table.insert(ids, id)
			end
		end
		table.sort(ids)
		local rows, found = {}, 0
		for _, id in ids do
			local moment = Moments[id]
			local best = data and data.index[id]
			if best then
				found += 1
			end
			table.insert(rows, {
				text = if best then moment.title else "???",
				sub = if best then `{best} clicks` else moment.district,
				icon = if best then MOOD_ICONS[moment.mood] or "🎞️" else "❔",
				locked = not best,
			})
		end
		return `{rarity} {found}/{#ids}`, rows
	end
end

local function dailyPage(player: Player)
	local data = Data.get(player)
	local rows = {}
	if not data then
		return "Daily Rewards", rows
	end
	local today = Daily.dayOf(os.time())
	local claimed = data.daily.lastClaimDay >= today
	-- the day that the next (or today's) claim counts as
	local gap = today - data.daily.lastClaimDay
	local day = if claimed then data.daily.streak elseif gap <= 2 then data.daily.streak % 7 + 1 else 1
	for i, cash in Config.DailyRewards do
		local done = i < day or (claimed and i == day)
		table.insert(rows, {
			text = "DAY " .. i,
			sub = `+{cash}`,
			icon = if i == 7 then "💰" elseif i >= 4 then "🖱️" else "🪙",
			buttons = { {
				label = if done then "✔" elseif i == day then "Claim" else "🔒",
				color = if done then "green" elseif i == day then "gold" else "grey",
				action = if i == day and not claimed then "claimDaily" else nil,
			} },
		})
	end
	return "Daily Rewards", rows
end

local function eventPage(player: Player)
	local data = Data.get(player)
	local rows = {}
	if not data then
		return "Event", rows
	end
	refresh(data)
	local event = Live.Events[data.event.index]
	if event then
		local titles = {}
		for _, id in event.moments do
			table.insert(titles, Moments[id].title)
		end
		local ends = Live.Epoch + data.event.index * Live.EventDays * 86400
		table.insert(rows, { text = "🌀 " .. event.title, sub = `Film {table.concat(titles, " or ")} for tokens. {math.ceil((ends - os.time()) / 86400)} days left.` })
		local bought = data.event.bought[event.item.id]
		table.insert(rows, {
			text = "⭐ Limited: " .. event.item.title,
			sub = `{event.item.tokens} tokens (you have {data.event.tokens}). Numbered, never sold again.`,
			buttons = { { label = if bought then "Owned" else "Get", color = if bought then "grey" else "purple", action = "buyLimited" } },
		})
	else
		table.insert(rows, { text = "No event right now." })
	end
	local season = Live.Seasons[data.season.index]
	if season then
		table.insert(rows, { text = season.title, sub = `Season points: {data.season.points} (1 per upload)` })
		for index, reward in season.rewards do
			local claimed = data.season.claimed[tostring(index)]
			table.insert(rows, {
				text = if reward.item then "⭐ " .. reward.item.title else `🖱️ {reward.cash} Clicks`,
				sub = `at {reward.points} points`,
				buttons = { {
					label = if claimed then "Claimed" elseif data.season.points >= reward.points then "Claim" else "Locked",
					color = if not claimed and data.season.points >= reward.points then "green" else "grey",
					action = "claimSeason", arg = index,
				} },
			})
		end
	end
	return "Events and season", rows
end

function Progress.start()
	Pages.page("contracts", contractsPage)
	Pages.page("album", albumPage)
	Pages.page("clips", clipsPage)
	Pages.page("daily", dailyPage)
	for _, rarity in { "Common", "Uncommon", "Rare", "Legendary" } do
		Pages.page("index_" .. rarity, indexPage(rarity))
	end
	Pages.page("event", eventPage)

	Pages.action("watch", function(player, index)
		local data = Data.get(player)
		local clip = data and type(index) == "number" and data.bestClips[index]
		if clip then
			Net.get("Notice"):FireClient(player, "replay", clip)
		end
		return nil
	end)

	Pages.action("claimDaily", function(player)
		local data = Data.get(player)
		local cash = data and Daily.claim(data.daily, Daily.dayOf(os.time()), Config.DailyRewards)
		if not cash then
			return "Already claimed today."
		end
		Stats.add(player, "cash", cash, "daily")
		return "🎁 +" .. cash .. " Clicks", "daily"
	end)

	local buying: { [Player]: boolean } = {}
	Pages.action("buyLimited", function(player)
		local data = Data.get(player)
		if not data or buying[player] then
			return nil
		end
		refresh(data)
		local event = Live.Events[data.event.index]
		if not event or data.event.bought[event.item.id] or data.event.tokens < event.item.tokens then
			return "Not enough tokens, or already owned."
		end
		buying[player] = true
		local serial = Inventory.serial(event.item.id) -- yields
		buying[player] = nil
		if not serial or Data.get(player) ~= data or data.event.bought[event.item.id] then
			return "Could not reserve a serial number. Try again."
		end
		data.event.tokens -= event.item.tokens
		data.event.bought[event.item.id] = true
		Inventory.grant(data, event.item.id, event.item.title, { serial = serial })
		if serial <= 100 then
			Net.get("Notice"):FireAllClients("news", `⭐ {player.DisplayName} got {event.item.title} #{serial}!`)
		end
		return `⭐ {event.item.title} #{serial} is yours!`, "event"
	end)

	Pages.action("claimSeason", function(player, index)
		local data = Data.get(player)
		if not data or type(index) ~= "number" then
			return nil
		end
		refresh(data)
		local season = Live.Seasons[data.season.index]
		local reward = season and season.rewards[index]
		if not reward or data.season.claimed[tostring(index)] or data.season.points < reward.points then
			return "Not unlocked yet."
		end
		data.season.claimed[tostring(index)] = true
		if reward.item then
			Inventory.grant(data, reward.item.id, reward.item.title)
		else
			Stats.add(player, "cash", reward.cash, "season")
		end
		return "Claimed!", "event"
	end)
end

return Progress

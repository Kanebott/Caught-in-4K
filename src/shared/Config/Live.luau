--[[
Time-based content. Every entry is used once, at its index, and never again:
when a list runs out, nothing is sold until new entries are added.
Append only. Never reorder or reuse an id.
]]
return {
	Epoch = 1798329600, -- 2026-12-27 00:00 UTC, start of event 1 and season 1
	EventDays = 14,
	SeasonDays = 56,
	Weekly = { weekday = 7, hourUtc = 18, minutes = 30, moment = "BridgeClash" }, -- weekday 7 = Saturday
	Events = {
		{ title = "Frost Leak", item = { id = "FrostCam", title = "Frost Cam skin", tokens = 60 }, moments = { "UpwardRain", "PianoRope" } },
		{ title = "Monster Week", item = { id = "DragonHood", title = "Dragon Hood", tokens = 60 }, moments = { "SlimeSneeze", "BridgeClash" } },
		{ title = "Toon Takeover", item = { id = "ToonShoes", title = "Toon Shoes", tokens = 60 }, moments = { "StreetDance", "RabbitShow" } },
		{ title = "Hero Days", item = { id = "CapeSkin", title = "Retro Cape", tokens = 60 }, moments = { "RetiredHero", "VillainHelps" } },
	},
	Seasons = {
		{
			title = "Season 1: The Crash", universe = "CapeCity",
			rewards = {
				{ points = 5, cash = 1500 }, { points = 15, cash = 4000 },
				{ points = 30, item = { id = "S1Title", title = "Title: First Witness" } },
				{ points = 60, item = { id = "S1Van", title = "Crash Wrap (van skin)" } },
			},
		},
		{
			title = "Season 2: Neon Nights", universe = "NeonFuture",
			rewards = {
				{ points = 5, cash = 2000 }, { points = 15, cash = 5000 },
				{ points = 30, item = { id = "S2Title", title = "Title: Night Owl" } },
				{ points = 60, item = { id = "S2Drone", title = "Neon Drone skin" } },
			},
		},
	},
}

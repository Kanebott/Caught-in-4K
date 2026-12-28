-- All tuning lives here. Change numbers, not code.
return {
	Camera = {
		FieldOfView = 50, -- client viewfinder and server scoring both use this
		FrameHeight = 0.8, -- share of screen height covered by the scoring frame
		FrameAspect = 4 / 3,
		SampleInterval = 0.2,
		MaxClipSeconds = 12,
		MinClipSeconds = 2,
				MaxCameraOffset = 10, -- studs between head and camera the server accepts (drone: its range)
		MaxCameraSpeed = 240, -- studs per second between two samples
	},
	Framing = {
		FullQualityDistance = 25,
		ZeroQualityDistance = 90,
		MinFramedSeconds = 1.5,
		HookWindow = 3, -- the moment's action must appear in the first 3 s of the clip
	},
	Score = {
		RarityBase = { Common = 100, Uncommon = 200, Rare = 400 },
		HookBonus = 1.25,
		PayoffBonus = 1.5,
		SpeedBonus = 0.5, -- extra share for an instant upload
		SpeedDecaySeconds = 60,
		CopyMultipliers = { 1, 0.35, 0.2 }, -- 1st, 2nd, 3rd and later uploader of one moment
		OwnRepeatMultiplier = 0.1,
		TrendBonus = 1.5,
		CaptionMatch = 1.2,
		CaptionMiss = 0.8,
		CashPerClick = 1,
		FollowersPerClick = 0.05,
		LikesPerClick = 0.4,
	},
	Player = { WalkSpeed = 28 }, -- Roblox's default is 16
	-- The big moments. They are announced on the map with a countdown and start early
	-- as soon as anyone gets there.
	Occasions = {
		Rarities = { Rare = true, Legendary = true },
		FirstDelay = 20,
		MaxAtOnce = 2,
		Gap = 12, -- quiet seconds after one is over before the next is announced
		ArriveRadius = 45,
		MinNotice = 5,
		MinCountdown = 25,
		MaxCountdown = 150,
		TravelSlack = 1.4, -- streets are not straight lines
	},
	-- Clips of anything else: the server rates how wild the scene was.
	Scene = {
		BaseClicks = 10,
		ClicksPerPoint = 3,
		MaxPoints = 80,
		RepeatMultipliers = { 1, 0.35, 0.1 }, -- same things in the same place again
		MomentBonusDivisor = 200, -- extra share a busy scene adds to a moment clip
		Ratings = { { 0, "Meh 😐" }, { 8, "Nice 👀" }, { 25, "Wild 🔥" }, { 50, "INSANE 🤯" } },
	},
	Crowd = {
		WalkerDensity = 1.6, -- times the number of walkers the city data asks for
		CarOdds = { Common = 60, Uncommon = 25, Rare = 12, Exotic = 3 }, -- pricier cars turn up less
		Townsfolk = 36,
	},
	Director = {
		FirstDelay = 4,
		Interval = 6,
		MaxActive = 5,
		TrendSeconds = 120,
	},
	Upload = { Radius = 16 },
	Mashup = { ScoreBonus = 1.2, WeightMultiplier = 3 }, -- every hour two universes merge
	Social = { FriendCashBonus = 0.1, MaxFriendBonus = 0.3 },
	Trading = {
		-- Brief: trading goes live only after saving has been tested for duplication (docs/TESTING.md).
		Enabled = false,
		HoldSeconds = 3 * 24 * 3600,
		LockSeconds = 5,
		MaxItemsPerSide = 6,
	},
	DailyRewards = { 1000, 1500, 2000, 2500, 3000, 4000, 7500 }, -- Clicks, streak day 1..7
}

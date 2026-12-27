-- All tuning lives here. Change numbers, not code.
return {
	Camera = {
		FieldOfView = 50, -- client viewfinder and server scoring both use this
		FrameHeight = 0.8, -- share of screen height covered by the scoring frame
		FrameAspect = 4 / 3,
		SampleInterval = 0.2,
		MaxClipSeconds = 12,
		MinClipSeconds = 2,
		MaxClipsHeld = 3,
		MaxCameraOffset = 10, -- studs between head and camera the server accepts (drone: its range)
		MaxCameraSpeed = 120, -- studs per second between two samples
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
		CashPerClick = 0.1,
		FollowersPerClick = 0.05,
	},
	Director = {
		FirstDelay = 4,
		Interval = 14,
		MaxActive = 2,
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
	DailyRewards = { 100, 150, 200, 250, 300, 400, 750 }, -- cash, streak day 1..7
}

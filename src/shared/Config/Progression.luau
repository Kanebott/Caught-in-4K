-- Rebirth, the completion index and the perks that passes (or vouchers) give.
local Progression = {}

Progression.Rebirth = {
	Base = 25000, Growth = 3, -- the n-th rebirth needs Base * Growth^(n-1) Clicks
	Multiplier = 1.75, -- Clicks multiplier per rebirth (compounds)
	Max = 25,
}

-- discoveries = different pets (each variant counts) + different moments filmed
Progression.Index = {
	{ need = 5, boost = 0.05 },
	{ need = 12, boost = 0.05 },
	{ need = 25, boost = 0.10, pet = "PaparazziPug" },
	{ need = 45, boost = 0.10 },
	{ need = 70, boost = 0.15, pet = "GoldenGoose" },
	{ need = 100, boost = 0.20 },
	{ need = 140, boost = 0.30, pet = "CyberDragon" },
}
Progression.ZoneBoost = 0.02 -- for each district ever visited

-- every perk works whether it was bought as a gamepass or redeemed from a voucher
Progression.Perks = {
	{ key = "DoubleClicks", title = "2x Clicks", text = "Every upload pays double Clicks", icon = "🖱️", voucher = true },
	{ key = "DoubleClout", title = "2x Clout", text = "Level your career twice as fast", icon = "⭐", voucher = true },
	{ key = "Lucky", title = "Lucky Hatcher", text = "Twice the odds of Epic and better", icon = "🍀", voucher = true },
	{ key = "TripleHatch", title = "Triple Hatch", text = "Open three eggs at once", icon = "🥚", voucher = true },
	{ key = "AutoHatch", title = "Auto Hatch", text = "Keeps hatching while you watch", icon = "🔁", voucher = true },
	{ key = "PetSlots", title = "+3 Pet Slots", text = "Six pets follow you", icon = "🐾", voucher = true },
	{ key = "PetStorage", title = "+150 Pet Storage", text = "Keep 210 pets", icon = "📦", voucher = true },
	{ key = "FastUpload", title = "Turbo Upload", text = "Every upload takes half the time", icon = "⬆️", voucher = true },
	{ key = "RadarPro", title = "Radar Pro", text = "Hear big moments 10 s earlier still", icon = "📡", voucher = true },
	{ key = "AutoAds", title = "Ad Manager", text = "Collects Ad Revenue for you", icon = "💸", voucher = true },
	{ key = "ExtraClips", title = "Pocket Space", text = "Hold 2 more clips", icon = "💾", voucher = true },
	{ key = "VIP", title = "VIP", text = "Gold name and double furniture slots", icon = "👑", voucher = true },
}

return Progression

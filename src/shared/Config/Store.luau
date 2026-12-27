--[[
Robux store. Ids are 0 until the products are created in Creator Hub; an id of 0 is hidden.
Rules: nothing here changes a clip's score or a vehicle's speed, nothing is random,
and Cash is not sold (Cash buys vehicles and lenses). Prices are read with GetProductInfo.
]]
return {
	Passes = {
		{ key = "VIP", id = 0, title = "VIP: gold name, double furniture slots" },
		{ key = "ExtraClips", id = 0, title = "Pocket Space: hold 2 more clips" },
	},
	Products = {
		{ key = "StarterPack", id = 0, title = "Starter Pack: pink camera + victory spin", items = { "PinkCam", "PoseSpin" }, once = true },
		{ key = "PoseBackflip", id = 0, title = "Victory pose: Backflip", items = { "PoseBackflip" }, once = true },
		{ key = "NeonPaint", id = 0, title = "Neon car paint", items = { "NeonPaint" }, once = true },
		{ key = "GoldPlate", id = 0, title = "Gold number plate", items = { "GoldPlate" }, once = true },
	},
}

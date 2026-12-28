--[[
Robux store. Ids are 0 until the products are created in Creator Hub; an id of 0 is hidden.
Rules: Clicks are never sold, so eggs (bought with Clicks) are not paid random items.
A voucher is a tradable token that gives a perk once it is redeemed. Set each id after
creating the gamepass or developer product; prices are read with GetProductInfo.
]]
local Progression = require(script.Parent.Progression)

-- create these in Creator Hub and put the ids here
local passIds: { [string]: number } = {}
local voucherIds: { [string]: number } = {}

local Passes, Vouchers = {}, {}
for _, perk in Progression.Perks do
	table.insert(Passes, { key = perk.key, id = passIds[perk.key] or 0, title = `{perk.title}: {perk.text}` })
	if perk.voucher then
		table.insert(Vouchers, {
			key = "Voucher_" .. perk.key, id = voucherIds[perk.key] or 0, title = `🎟️ {perk.title} voucher`,
			items = { "Voucher_" .. perk.key }, tradable = true,
		})
	end
end

return {
	Passes = Passes,
	Vouchers = Vouchers,
	Products = {
		{ key = "StarterPack", id = 0, title = "Starter Pack: pink camera + victory spin", items = { "PinkCam", "PoseSpin" }, once = true },
		{ key = "PoseBackflip", id = 0, title = "Victory pose: Backflip", items = { "PoseBackflip" }, once = true },
		{ key = "NeonPaint", id = 0, title = "Neon car paint", items = { "NeonPaint" }, once = true },
		{ key = "GoldPlate", id = 0, title = "Gold number plate", items = { "GoldPlate" }, once = true },
	},
}

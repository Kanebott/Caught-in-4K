-- Collectable items have a unique id each, so trading can never copy one by id.
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")

local Data = require(script.Parent.Data)

local Inventory = {}

function Inventory.has(player: Player, id: string): boolean
	local data = Data.get(player)
	for _, item in data and data.items or {} do
		if item.id == id then
			return true
		end
	end
	return false
end

-- next serial number for a limited item, shared by all servers
function Inventory.serial(id: string): number?
	local ok, serial = pcall(function()
		return DataStoreService:GetDataStore("Serials_v1"):UpdateAsync(id, function(old)
			return (old or 0) + 1
		end)
	end)
	return ok and serial or nil
end

function Inventory.grant(data: any, id: string, title: string, options: { serial: number?, bound: boolean? }?)
	local uid = HttpService:GenerateGUID(false)
	data.items[uid] = {
		id = id, title = title, at = os.time(), holdUntil = 0, history = {},
		serial = options and options.serial, bound = options and options.bound,
	}
	return uid
end

return Inventory

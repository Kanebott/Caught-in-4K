--[[
Menus are built here and only drawn by the client. A service registers a page
(a function returning title + rows) and its actions. Every action argument is
checked by the action itself; unknown actions are ignored.

row = { text, sub?, buttons? = { { label, color?, action, arg? } } }
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local RateLimit = require(script.Parent.RateLimit)

local Pages = {}

local pages: { [string]: (Player) -> (string, { any }) } = {}
local actions: { [string]: (Player, any) -> (string?, string?) } = {}

function Pages.page(name: string, build: (Player) -> (string, { any }))
	pages[name] = build
end

-- an action returns (message for a toast, page to show next)
function Pages.action(name: string, run: (Player, any) -> (string?, string?))
	actions[name] = run
end

function Pages.open(player: Player, name: string)
	Net.get("Notice"):FireClient(player, "page", name)
end

function Pages.toast(player: Player, text: string)
	Net.get("Notice"):FireClient(player, "toast", text)
end

function Pages.start()
	Net.get("Query").OnServerInvoke = function(player: Player, name: any)
		local build = type(name) == "string" and pages[name]
		if not build or not RateLimit.check(player, "query", 0.2) then
			return nil
		end
		local title, rows = build(player)
		return { name = name, title = title, rows = rows }
	end
	Net.get("Action").OnServerEvent:Connect(function(player: Player, name: any, arg: any)
		local run = type(name) == "string" and actions[name]
		if not run or (arg ~= nil and type(arg) ~= "string" and type(arg) ~= "number") then
			return
		end
		if not RateLimit.check(player, "action", 0.25) then
			return
		end
		local message, nextPage = run(player, arg)
		if message then
			Pages.toast(player, message)
		end
		if nextPage then
			Pages.open(player, nextPage)
		end
	end)
end

return Pages

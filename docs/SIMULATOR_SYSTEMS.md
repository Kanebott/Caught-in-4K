# Pets, economy, progression and social systems

Nothing here has been played in Roblox Studio yet. Logic is covered by the headless tests
(`tests/run.luau`); everything on screen and in the world still needs a play test.

## Loop
Film something wild, upload it, earn Clicks, hatch eggs, equip pets, earn more Clicks per
upload, rebirth for a permanent multiplier, open new districts and eggs, repeat.

## Architecture
The server decides every roll, price and payout. The client sends an id and draws the answer.

| Part | Server | Client | Shared |
|---|---|---|---|
| Pets, fusion, index, rebirth | `Services/Collection` | `PetsWindow`, `PetRenderer`, `PetData` | `Config/Pets`, `Config/Progression`, `Logic/Pets`, `Logic/Progression` |
| Gamepasses, vouchers | `Services/Shop` | shop and inventory windows | `Config/Store` |
| Trading | `Services/Trading` | trade view in `PetsWindow` | `Logic/Trade` |
| Leaderboards, time played | `Services/Boards` | SurfaceGuis (made by the server) | |
| Video feed | `Services/Feed` | `FeedApp`, `Replay` | |
| Subway | `Services/Subway` | `Map` (subway mode) | |

Remotes: `Collection` (server to client snapshot), `Trade` (open trade state), plus the
existing `Query`, `Action` and `Notice`.

## Profile additions
`equipped {uid}`, `discovered {"petId:variant"}`, `zones {district}`, `indexClaimed {n}`,
`passes {key}`, `rebirths`, `earned`, `playSeconds`. A pet is an inventory item:
`items[uid] = { id, title, pet, variant 1..4, level, serial?, event?, bound?, holdUntil, history }`.
Old saves are filled in by the profile migration.

## Formulas
- Upload Clicks = clip payout x (1 + friend bonus) x (1 + team power) x 1.75^rebirths x (1 + index boost) x 2 with 2x Clicks.
- Pet power = rarity base (Common 5 %, Rare 12 %, Epic 30 %, Legendary 80 %, Secret 250 %) x variant (1, 2.2, 5, 12) x (1 + 8 % per level).
- Level cost = 250 x rarity factor (1, 2, 4, 10, 30) x 1.25^(level-1), max level 25.
- Fusion: 3 of the same pet and variant give the next variant. Equipped, limited and reward pets are never consumed.
- Rebirth cost = 25,000 x 3^rebirths. Resets Clicks and Clout only. Rebirth 1 opens Coast, Sunset Desert and the Desert Egg; rebirth 2 Snow Peaks and the Snow Egg.
- Index discoveries = pet variants found + moments filmed. Milestones at 5, 12, 25, 45, 70, 100, 140.
- Moments: 3 % of showings are Rainbow (x5), 11 % Golden (x2).
- Egg odds are listed in the Eggs window, including the player's luck.

## Limited pets
The Weekend Egg sells on Saturdays and Sundays (UTC). Its pets get a serial number and cannot
be fused. For a season event give an egg `event = { from = <unix>, to = <unix> }`.

## Gamepasses
2x Clicks, 2x Clout, Lucky Hatcher, Triple Hatch, Auto Hatch, +3 Pet Slots, +150 Pet Storage,
Turbo Upload, Radar Pro, Ad Manager, Pocket Space, VIP. Each also has a tradable voucher.

## To switch on (needs you, in Creator Hub and Studio)
1. Create the gamepasses and developer products (voucher of each) and put their ids into
   `passIds` and `voucherIds` in `src/shared/Config/Store.luau`. Until then they show "Soon".
2. Trading works in Studio. In live servers it stays off until the duplication tests in
   `docs/TESTING.md` pass; then set `Trading.Enabled = true` in `Config/Game.luau`.
3. Studio needs "Allow Studio access to API services" for saves and leaderboards.

## Roblox policy notes
Eggs cost Clicks, which are never sold, so they are not paid random items. If Clicks or luck are
ever sold directly for Robux, check `PolicyService.ArePaidRandomItemsRestricted` first. Note that
the Lucky Hatcher pass changes egg odds, so it is the item to watch. Trading already checks
`IsPaidItemTradingAllowed`.

## Art names
Models in `assets/models`: `Pet_<Id>`, `Egg_<Id>`, `FusionMachine`, `LeaderBoard` (part `Screen`),
`SubwayStation` (optional). City markers: `Egg_<Id>`, `Fusion`, `Board_Clicks|Rebirths|Time`,
`Subway_<District>`. Optional `assets/UiIcons.luau` and `assets/PetSkins.luau` must also be added to
`default.project.json`. Effects: `HatchCharge`, `HatchBurst`, `FuseBurst`, `RebirthBurst`,
`PetGolden`, `PetRainbow`, `PetShiny`.

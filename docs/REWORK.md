# The rework (Kane's master prompt, 28 Dec 2026)

Status: coded, type-checked and covered by headless tests. **Not yet played in Roblox Studio.**

## 1. Fixes and visuals
| Ask | Solution | Where |
|---|---|---|
| No studs | Surfaces and `Stud*` material variants are smoothed on load and as parts appear (server and client). UI redrawn without the stud texture | `shared/StripStuds`, `client/UI/Kit` |
| Day and night | 30 minutes each from the real clock (same in every server), 60 s fade. Parts and lights named `NightLight` switch on. Future lighting, bloom | `server/Services/DayNight`, `default.project.json` |
| Town names in the sky | Billboard per district, grows as you approach, hidden inside the town | `client/Controllers/SkyMarkers` |
| Odd walking (likely causes, unconfirmed) | No extra bob on jointed NPCs; riders are unseated before a vehicle is removed; victory pose no longer tips the body | `NpcRenderer`, `Vehicles`, `UploadPanel` |
| Alert bar over currency | Banner and news moved down | `Map`, `Hud` |
| Q camera | Removed. Phone button: Camera, CloutFeed, GPS, Garage, Property, Index | `client/Controllers/Phone` |
| Map | Roads, your places, event pins, click to set a waypoint, route on map and beam; on-screen radar | `Map`, `Radar`, `shared/Route` |
| More events | Director every 6 s, up to 5 active, 2 big ones announced at once | `Config/Game`, `MomentDirector` |

Wider roads, terrain, buildings, sky and models are the art side's work.

## 2. Player data (ProfileStore-style, one record per player, version 2)
```lua
{
  version = 2,
  cash = 0,        -- Clicks
  followers = 0,   -- Clout (experience; career tier comes from it)
  likes = 0, clicks = 0, reputation = 0, uploads = 0,
  camera = "Phone", lens = "Stock", card = "SDCard1", radar = "NoRadar", uplink = "Net3G",
  vehicle = "Skateboard",
  owned = { Phone = true },                                  -- gear and vehicle ids
  tuning = { Car = { Engine = 3, Tires = 1 } },              -- levels 0..10
  prestige = { Car = 1 },                                    -- Press Edition count
  properties = { Studio = true },
  home = { tier = "Room", owned = {}, likes = 0,
           layout = { { id = "Desk2", x = 0, z = 4, yaw = 90 } } },  -- placed furniture
  furniture = { Sofa = 1 },                                  -- stored, not placed
  bestClips = { { at = 0, momentId = "...", title = "...", clicks = 0, --[[ replay data ]] } },
  frames = { { at = 0, title = "...", clicks = 0, rarity = "Rare" } },  -- framed clips
  adSince = 0,                                               -- Ad Revenue counted from here
  totals = { frontPage = 0, home = 0, posts = 0 },
  -- plus items, album, index, contracts, daily, event, season, receipts, trades, stats, settings
}
```
`Logic/Profile.migrate` upgrades version 1 saves: Clicks x10, old lens ids renamed.

## 3. Economy
- Career tier `t` needs `floor(50 * (t-1)^2.2)` Clout, t = 1..20.
- Tuning level `n` to `n+1`: `base * 1.45^n` Clicks (Engine 150, Turbo 200, Tires 120, Brakes 100, Nitro 250).
- Speed `base * (1 + 0.035*Engine) * (1 + 0.1*Prestige)`; Turbo, Brakes and Tires raise acceleration, braking and turning; Nitro 0.5 s per level (Shift), 12 s recharge.
- Newsroom payout `clicks * 1.25`; home payout `clicks * (1 + desk)`, desk = 0.10 to 0.50.
- Upload time: uplink 8 to 1.5 s. Newsroom adds 2 s per player already sending. Home halves it, a satellite dish halves it again, the Sky Penthouse is instant.
- Ad Revenue: `sum(frame clicks * 0.02 * rarity) * hours`, rarity 1 / 1.5 / 2.5 / 5, capped at 8 h.
- Night gear: flash +15 %, night vision +35 % after dark, gimbal +8 % always.
- Numbers live in `Config/Career`, `Config/Gear`, `Config/Homes`; formulas in `Logic/Economy` (tested).

## 4. Server and client
| Area | Server decides | Client does |
|---|---|---|
| Capture | Judges camera samples itself (`ClipJudge`, `SceneJudge`); card capacity | Sends camera CFrame and time |
| Upload | Position (Newsroom radius or inside own home with a desk), duration, payout; leaving cancels | Caption pick, progress text |
| CloutFeed | Only server-judged clips, no free text, 30 posts, one like per viewer, 20 paid per post | Draws the feed, plays replays |
| Housing | One plot per player; property interiors cloned per owner far from the city and removed on leave; visits need an open press conference | Page buttons |
| Vehicles | Builds the model and writes `Speed/Accel/Turn/Brake/Nitro` attributes | Drives it (the driver owns physics), nitro |
| Money | Every purchase goes through `Stats.add`, which refuses to go below zero | Shows rows the server sends |

Vehicle speed is not yet policed on the server, so an exploiter could drive faster. That is the next anti-cheat step.

## Not built
Engine damage and repair (there is no damage system), separate suspension and tyre tweaks beyond the Tires upgrade, custom liveries beyond the black-and-gold Press Edition, and photo images on billboards and frames (they show the title and score).

## Wild moments and the map screen
- 29 moments in `Config/WildMoments` (23 announced "wild" ones, plus quieter ones for the coast, snow and desert). Only `wild` moments are announced; up to 3 at once. Their actors are block stand-ins from `ActorModels` until models named `<MomentId>_<ActorName>` exist.
- A moment may carry `effects = {{t, "VFX_Name", x, y, z, scale}}` and `shake = {{t, strength, seconds}}` (also inside an ending), `view` (draw distance), pitch and roll as sixth and seventh path values; an actor below y = -40 is hidden.
- `assets/InsaneMoments.luau` (optional, same format) is merged in when it exists.
- Map screen: zoom, drag, tap for a waypoint. Picture: `assets/MapArt.luau` `{ Tiles = { nw, ne, sw, se }, World = { x0, x1, z0, z1 }, Cards = { MomentId = { sheet, x, y, w, h } } }` if its ids are set, otherwise the server paints the city from its parts (`Services/MapRaster`), otherwise a drawn map. Painting in a published game needs "Allow Mesh & Image APIs" in Game Settings > Security.

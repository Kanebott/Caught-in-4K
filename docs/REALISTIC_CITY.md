# Realistic city update: the three parts Kane asked for

Code is written, type-checked and passes the headless tests. **Not yet played in Roblox Studio.**
The buildings, streets and props themselves come from the modeling side (`assets/`).

## 1. Visual and environment upgrade plan
**Buildings and street (modeling side).** Replace the block-style shells with modular facade pieces
(ground floor with stoop and arched door, repeating window floors, cornice roof), in brick, stone and glass
materials, then dress them: AC units, iron balconies, ivy, bins, hydrants, lamps, road markings, puddles.

**Light (code, done).**
- Sun: golden hour (17:12) for 30 minutes, then a lamp-lit dusk (20:24) for 30 minutes (`Services/DayNight`).
- Warm sun colour, mauve shade, soft shadows, full environment reflections for glass and wet asphalt, sun rays, bloom.
- Haze: warm Atmosphere blended with each district's own tint (`Controllers/Ambience`).
- Every part or light named `NightLight` stays lit: porch lamps and warm windows.
- Optional skybox: `assets/Sky.luau` returning the six `Sky` ids, mapped as `Assets.Sky`.

## 2. Landmarks and map changes
**Yellow beams, all removed:**
- the path to the nearest event and to the Newsroom (`Controllers/Guide` now only draws a purple route to a waypoint you set yourself);
- the gold light column over upcoming events (`Controllers/Map`); the floating name and countdown stay.

**Newsroom and your house** are placed by markers in the city, so the builder decides where they stand:
- `Newsroom`: in front of the upload desk of the newsroom building;
- `HomePlot_1..12` (-Z faces the street) with `House_<tier>` and `HouseForSale` models: brownstones in the block.

Code adds "📰 Newsroom" and "🏠 Your house" above the roofs and pins both on the GPS and radar.

## 3. Free Wi-Fi uploads
Spots are the city's `Upload_<name>` or `Wifi_<name>` markers.

| Where | Quality | Pays | Time |
|---|---|---|---|
| Newsroom | 4K | clicks x 1.25 | uplink time, plus queue |
| Home PC | 4K | clicks x (1 + desk, 0.10 to 0.50) | half |
| Free Wi-Fi | 480p | clicks x 0.6 | x 1.5 |

The penalty applies to Clicks, Clout and likes. A 480p clip stays 480p: it replays soft and at 8 pictures a
second, and CloutFeed labels it. The server decides where you are standing; walking away cancels the upload.

```lua
-- Logic/Economy
if where == "newsroom" then multiplier = Career.Upload.FrontPage        -- 1.25
elseif where == "wifi" then multiplier = Career.Upload.WifiReward       -- 0.6
else multiplier = 1 + deskBonus end
clip.quality = if where == "wifi" then "480p" else nil                  -- nil is 4K
```
Numbers are in `Config/Career.Upload`; the flow is in `Services/Upload`; the degraded playback in `Controllers/Replay`.

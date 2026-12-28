# City layout (agreed contract between code and art)

Deliver the city as `assets/models/City.luau` (returns a `Model`) or `City.rbxmx`. Studs, ground top at y = 0,
centre (0,0,0), about 2000 x 2000. North is -Z. Everything anchored. Keep part count phone-friendly
(aim under 25k parts, StreamingEnabled is on).

| District | Centre (x, z) | Size | Look | Followers needed |
|---|---|---|---|---|
| Downtown (town square, fountain) | 0, 0 | 400 x 400 | realistic street | 0 |
| Harbor and bridge (south) | 0, 650 | 700 x 400 | water, pier, big bridge | 0 |
| Cape City (east) | 650, 0 | 500 x 500 | hero skyscrapers | 250 |
| Toon Town (west) | -650, 0 | 500 x 500 | bendy bright houses | 250 |
| Monster Wilds (north) | 0, -650 | 600 x 400 | jungle, swamp | 1000 |
| Haunted Side (north-west) | -650, -650 | 400 x 400 | gentle spooky | 2500 |
| Neon Future (north-east) | 650, -650 | 400 x 400 | neon towers | 2500 |
| Market dock (south-east) | 500, 600 | 250 x 250 | trading pier | 0 |
| Homes (south-west) | -600, 600 | 350 x 350 | house fronts | 0 |

Roads: 30 wide, connecting every district (cars must be able to drive everywhere).

## `Markers` folder (invisible anchored parts, bottom face on the ground, -Z = facing)
- `PlayerSpawn`
- `Newsroom` (in front of the upload desk), `Mechanic`, `Billboard_1..6` (size = screen, -Z faces the viewer)
- `Property_<Studio|Beach|Chalet|Bunker|SkyVilla>`: the door of each property; `Interior_<Id>` models hold `Floor`, `HomeSpawn`, `HomeScreen_n`, `Garage_n`, `Desk_1`, `Frame_n`
- `Moment_<MomentId>`: optional override of a moment's spot; ids and default positions are in `src/shared/Config/World.luau`
- `Vehicle_<anything>`: vehicle spawn spots, along roads
- `HomeDoor`: entrance in the Homes district
- `HomePlot_1..12`: one player house each, middle of the plot on the ground, -Z faces the street
- `TradeDock`: in the Market dock
- `Gate_<District>`: entrance of each follower-locked district

Keep a clear circle of radius 18 around every moment position (see World.luau).

# City layout (agreed contract between code and art)

Deliver the city as `assets/models/City.luau` (returns a `Model`) or `City.rbxmx`. Studs, ground top at y = 0,
centre (0,0,0), about 2000 x 2000. North is -Z. Everything anchored. Keep part count phone-friendly
(aim under 25k parts, StreamingEnabled is on).

The current layout is generated: `assets/models/CityInfo.luau` holds the district rectangles, road graph
(roads are 56 wide, map scale 1.3), town signs, property spots and flocks, and the `Markers` folder in the
city is authoritative for spots. The code reads both, so map positions are not repeated here. Followers
(Clout) needed per district: Downtown, Harbor, MarketDock, Homes 0; CapeCity, ToonTown 250; MonsterWilds,
Coast 1,000-1,200; HauntedSide, NeonFuture 2,500; SnowPeaks 3,600; SunsetDesert 9,800.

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

# How to test

## Set up
Open `build/CaughtIn4K.rbxl` in Roblox Studio (or `rojo serve` and connect).
Game Settings > Security: turn on "Enable Studio Access to API Services" to test saving.
Headless checks: `lune run tests/run`.

## 1. First two minutes (Play)
1. A "❗" is by the spawn within a few seconds; walk to it (a beam appears only for a waypoint you set, or to the Newsroom while you hold a clip). Q leaves the camera.
2. Press the Phone button, then Camera. The white frame appears. Press R, keep the gull and the worker inside, press R again after the payoff.
3. A rating message shows what you caught, with hook and payoff ticks.
4. Walk to the gold Newsroom pad, press E, pick a caption. Clicks, cash and followers appear; your character celebrates.
Pass if a new person manages this within 2 minutes without help.

## 2. The new GUI, the map and free filming
- Left side has three buttons: Phone, Daily, Shop. Daily and Shop open one big window with tabs on its right; X or a click outside closes it. Check desktop and a phone-size screen.
- About 25 s after joining, a big moment is announced: banner under the counters, a gold column in the city, a star on the map (M). "Show me" draws a beam. It starts when you get within 45 studs, or when the countdown ends.
- Film anything (a wall, townspeople, a friend jumping, a slip): you always get a rating, and uploading gives clicks, followers and likes. The same scene twice earns much less.
- Walking is 28 studs/s (was 16). Vehicles are faster too.

## 3. Your house and the world
- A house with your name stands on your own plot in the Homes district. Walk in, or Home > Go. Buy furniture, place and rotate it, watch a screen, move to a bigger tier (the house is rebuilt).
- Index, Shop and Home tabs: claim the daily reward, buy and equip gear, ride, fly the drone (Phone > Camera, then WASD, E up, C down, right mouse to look).
- Tools (keys 1, 2, 3, or Shop > Tools): banana, pigeons, horn.
- Walk toward Cape City with few followers: you are sent back with a message.
- Test tab > Start 2 players: two houses, photobomb, film-off, visit and like, leaderboard and crown, gift list.
- To get money while testing, temporarily raise `DailyRewards` in `Config/Game` (the leaderboard numbers are display only).

## 3b. The rework (see REWORK.md)
- No studs anywhere. Every phone app opens; GPS: click the map and follow the route.
- Buy a tuning level at the Mechanic, ride, feel it; max a car and rebirth it.
- Film until the card is full. Upload at the Newsroom (+25 %, billboard) and at home on a desk (faster).
- Buy a property (raise DailyRewards to get money), Go, upload there, frame a clip, collect Ad Revenue later.
- Post a clip; with two players, watch and like it. Open a press conference and visit.
- Watch dusk (on the hour's half) and that walking looks normal after leaving a vehicle.

## 3c. Wild moments and map
- Wait for an alert, run there, film it (UFO, punched house, meteor...). Check nothing floats or sinks and the camera shake is not too strong.
- Open GPS: the map shows the real city; zoom, drag, tap for a waypoint. In a published game turn on "Allow Mesh & Image APIs" or it falls back to the drawn map.

## 3d. Golden hour and free Wi-Fi
- No yellow beams or columns anywhere. Porch lamps glow, the sun is low and warm.
- Upload a clip at a 📶 spot: warning on the caption screen, about 40 % less, replay looks soft and jerky.

## Atmosphere and colour
- Walk between districts: tint and haze shift over a few seconds; drifting specks differ per district.
- Run at the grey birds in the square: they take off and return. Stand by a townsperson: they wave.
- Near a moment, its subjects have a thin gold outline. Gold means "look here" everywhere.
- On a phone-size screen: find the subject in under a second; check the frame rate stays at 30+.

## 4. Saving and trading (before turning trading on)
1. Publish privately. Play, earn, leave, rejoin: everything is back.
2. Shut down the server from the dashboard while playing: still back.
3. Join from a second device while still playing: the save is not overwritten.
4. Set `Trading.Enabled = true` in Config/Game, two accounts, trade at the dock. Then leave right after confirming, and repeat. No item may exist twice or vanish.

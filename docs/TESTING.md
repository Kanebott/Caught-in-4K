# How to test

## Set up
Open `build/CaughtIn4K.rbxl` in Roblox Studio (or `rojo serve` and connect).
Game Settings > Security: turn on "Enable Studio Access to API Services" to test saving.
Headless checks: `lune run tests/run`.

## 1. First two minutes (Play)
1. A "❗" is by the spawn within a few seconds; a beam leads to it.
2. Press Q (or the Camera button). The white frame appears. Press R, keep the gull and the worker inside, press R again after the payoff.
3. A "Clip saved" message shows framing, hook and payoff.
4. Walk to a gold Wi-Fi pad, press E, pick a caption. Clicks, cash and followers appear; your character celebrates.
Pass if a new person manages this within 2 minutes without help.

## 2. Menus and world (left grid)
- Contracts: claim the daily reward. Album and replay: "Watch" shows your clip again.
- Gear and Garage: buy, equip, ride (jump to get off), fly the drone (Q, then WASD, E up, C down, right mouse to look).
- Home: go, buy furniture, place, rotate, pick up, watch a screen, leave.
- Tools: banana (a townsperson slips; film it), pigeons, horn.
- Walk toward Cape City with few followers: you are sent back with a message.
- Test tab > Start 2 players: photobomb, film-off, visit and like, leaderboard and crown, gift list.
- To get money while testing, temporarily raise `DailyRewards` in `Config/Game` (the leaderboard numbers are display only).

## Atmosphere and colour
- Walk between districts: tint and haze shift over a few seconds; drifting specks differ per district.
- Run at the grey birds in the square: they take off and return. Stand by a townsperson: they wave.
- Near a moment, its subjects have a thin gold outline. Gold means "look here" everywhere.
- On a phone-size screen: find the subject in under a second; check the frame rate stays at 30+.

## 3. Saving and trading (before turning trading on)
1. Publish privately. Play, earn, leave, rejoin: everything is back.
2. Shut down the server from the dashboard while playing: still back.
3. Join from a second device while still playing: the save is not overwritten.
4. Set `Trading.Enabled = true` in Config/Game, two accounts, trade at the dock. Then leave right after confirming, and repeat. No item may exist twice or vanish.

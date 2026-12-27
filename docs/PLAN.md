# Caught in 4K: development plan

Format follows section 0.2 of the growth plan. **[A]** marks an assumption of mine; change it if it is wrong.

**The game in one line:** wild things happen all over a city where universes collide; film them, rush to Wi-Fi, upload, get famous before anyone else does.

## 0. Project profile (section 0.1)

```yaml
spielname: Caught in 4K
genre: Open World / Abenteuer (6.14), with Social / Party elements (6.9) as amplifier   # [A]
core_loop: Roam, spot a moment, film it, race to Wi-Fi, upload for clicks, upgrade, repeat.
twist: The thing you collect is your own footage of living scenes; every rival wants the same shot.
zielalter: 9-15, rating Mild or lower                                                    # [A]
plattformen: mobile first, then PC and console
team: Kane plus Claude; hours per week unknown                                           # [A]
budget_usd: 0 for development; 50-200 test ads once the M3 gate is near                  # [A]
status: prototype (code written, not yet played in Studio)
kpis_live: none, not live
vorhandener_code: Rojo project in this repository, own save system (Data.luau)
```

## Unclear or risky in the brief

| # | Point | What I did | Your call? |
|---|---|---|---|
| 1 | "Freedom, cars and replayability of Jailbreak" is a very large scope. The growth plan warns to build one dense zone first. | Built all systems in the brief's order; the town square holds about half of the moments. | Consider releasing with Downtown and Harbor only. |
| 2 | "Hook in the first 3 seconds": of the clip, or of the event? | The moment's action has to appear in the first 3 s of **your clip**, so timing matters. | Yes |
| 3 | Brief puts saving in stage 3, growth plan puts it in M1. | Followed the brief's order; saving exists now. | No |
| 4 | Vehicles bought with Cash are faster. If Cash were sold for Robux, money would buy speed. | Cash is **not** sold. Robux only buys looks. | No |
| 5 | Trading is the biggest duplication and scam risk. | Written, but switched off (`Config.Trading.Enabled`) until the save tests pass. | Turn on after testing |
| 6 | Copies of one moment earn less, so late or slow players may feel punished. | Several moments run at once; more with more players. | Tune after the fun test |
| 7 | Filming other players could be used to follow or annoy them. | Only a small photobomb effect, no typed text anywhere. | No |
| 8 | A player's camera angle is the one thing the server has to take from the device. | Position, speed and timing are checked; subjects and walls are judged on the server. An aim-bot could still frame perfectly. | Accept |
| 9 | Vehicle physics runs on the driver's device (usual in Roblox), so speed hacks are possible. | Not guarded yet. | Add a server speed check before ads |
| 10 | Sad and scary moments must stay gentle and no gore. | Slime, squash and lights only. Fill in the maturity questionnaire including "media sharing". | Fill in before publishing |
| 11 | "Play golden button", "4K", city names: check nothing copies a real brand's look. | All names and characters are original. | Check the thumbnail art |

## 1. Assumptions and target values

| Metric | Gate | Phase |
|---|---|---|
| New player finds, films and uploads | under 2 minutes (brief) | M1 |
| Testers play without being asked | 5-10 people, 10+ minutes | M1 |
| Saves and purchases | no loss, no double grant | M2 |
| D1 / session / onboarding done | 10 % or more / 10 min or more / 60 % or more | M3 |
| D1 / D7 | 15 % or more / 3 % or more | M4 |
| D30 | 1.5 % or more, play days rising | M5 |
| Frame rate | 30+ FPS on a weak phone | every release |

Gates are suggestions from the growth plan, not Roblox rules. If one is missed, fix before building more.

## 2. Architecture

```
ReplicatedStorage
  Shared/Config    Game, World, Moments (+More, +Extra), Universes, Gear, Homes, Live, Store
  Shared/Logic     Profile, Daily, Trade          (pure rules, unit tested)
  Shared           MomentPath, Framing, ClipJudge, Scoring, Net
  Assets           Models, VFX, Anims, SoundIds   (art)
ServerScriptService/Server
  Main             start order
  Services         Data, Stats, Pages, World, PlaceholderCity, MomentDirector, Clips, Upload,
                   Progress, Rivals, Npcs, Economy, Vehicles, Homes, Inventory, Shop, Trading,
                   Flex, LiveConfig, RateLimit
StarterPlayerScripts/Client
  Main, UI/Studs
  Controllers      State, Hud, Menu, CameraController, Drone, UploadPanel, MomentRenderer,
                   NpcRenderer, ActorModels, Animations, Vfx, Sound, Guide, Replay, VehicleController
```

**Data schema:** see `Shared/Logic/Profile.luau` (versioned, migrated on load): cash, followers, clicks, reputation, owned gear, items with unique ids, album, best clips, home, furniture, contracts, daily streak, event tokens, season points, receipts, trades.

**Remotes:** `SetRecording`, `CameraSample` (unreliable), `Upload`, `ClipState`, `Notice`, `Query`, `Action`. Every handler checks types and is rate limited.

**Idea that keeps it cheap:** a moment is a timeline. The server only announces "moment X started at time T"; phones draw it, the server scores against the same maths, and a replay is just that plus your camera path.

## 3. Milestones

| Milestone | Content | State |
|---|---|---|
| M0 Validation (2-5 days) | loop sentence, play 5 similar games, 3 thumbnail drafts | loop done; games listed below; thumbnails open |
| M1 Prototype (1-2 weeks) | core loop, DATA, NET, onboarding funnel | code written, **needs playtest** |
| M2 MVP (2-4 weeks) | progression, first-time experience, daily, invite, 3-5 products, mobile UI | code written; product ids open |
| M3 Soft launch (1-3 weeks) | small ad budget, funnel fixes, thumbnail tests | open |
| M4 Release and scale (4+ weeks) | weekly updates, events, social, price tests | event and season configs have 4 events, 2 seasons |
| M5 Long term | seasons, subscription, rewarded video, translation, new zones | open |

Similar games found (from web search, not played): PhotoShoot Scenes (about 1,600 players in November 2026 per Rolimons) and Camera Simulator (no active servers when checked). Both are about posing or collecting, not catching live events.

## 4. Tickets

```yaml
- id: M1-PLAY-01
  titel: First playtest and fixes
  ziel_kpi: Bounce
  dateien: [all]
  abhaengigkeiten: []
  aufgabe: Run docs/TESTING.md in Studio, fix errors and layout on PC and phone.
  akzeptanzkriterien: [no errors in Output, upload within 2 minutes on a first try]
  analytics_events: [onboarding funnel steps 1-5]
  test: docs/TESTING.md parts 1 and 2
  aufwand: M
- id: M1-ANA-01
  titel: Check the onboarding funnel
  ziel_kpi: Bounce
  dateien: [Services/Stats.luau]
  abhaengigkeiten: [M1-PLAY-01]
  aufgabe: Publish privately and confirm the five steps show in Creator Dashboard.
  akzeptanzkriterien: [all five steps counted]
  analytics_events: [Joined, StartedRecording, CaughtMoment, Uploaded, UploadedAgain]
  test: play once, check the dashboard next day
  aufwand: S
- id: M1-ART-01
  titel: City and character models
  ziel_kpi: PTR
  dateien: [assets/]
  abhaengigkeiten: []
  aufgabe: City, actor models, effects and sounds per docs/ASSETS.md and docs/WORLD.md.
  akzeptanzkriterien: [no placeholder visible in Downtown, 30 FPS on a phone]
  analytics_events: []
  test: walk every district on a phone
  aufwand: L
- id: M2-DATA-01
  titel: Save and duplication tests
  ziel_kpi: Stabilität
  dateien: [Services/Data.luau, Services/Trading.luau]
  abhaengigkeiten: [M1-PLAY-01]
  aufgabe: Run the data-loss and trade tests, then switch trading on.
  akzeptanzkriterien: [rejoin keeps everything, shutdown keeps everything, no duplicate item]
  analytics_events: []
  test: docs/TESTING.md part 3
  aufwand: M
- id: M2-PUR-01
  titel: Create passes and products
  ziel_kpi: Conversion
  dateien: [Shared/Config/Store.luau]
  abhaengigkeiten: [M2-DATA-01]
  aufgabe: Create them in Creator Hub, put the ids in, test buy, gift, leave during purchase.
  akzeptanzkriterien: [each granted exactly once]
  analytics_events: [Purchase_<key>]
  test: Studio test purchases
  aufwand: S
- id: M2-SEC-01
  titel: Exploit pass on remotes and vehicle speed
  ziel_kpi: Stabilität
  dateien: [Services/Clips.luau, Services/Pages.luau, Services/Vehicles.luau]
  abhaengigkeiten: [M1-PLAY-01]
  aufgabe: Spam and wrong types on every remote; add a server speed check for vehicles.
  akzeptanzkriterien: [no error, no free reward]
  analytics_events: []
  test: command bar scripts in a two-player test
  aufwand: M
- id: M2-FTUE-01
  titel: First three minutes
  ziel_kpi: D1
  dateien: [Controllers/Guide.luau, Controllers/Hud.luau]
  abhaengigkeiten: [M1-PLAY-01]
  aufgabe: First action under 10 s, first reward under 30 s, first upgrade under 90 s, far goal visible under 180 s.
  akzeptanzkriterien: [timed with 5 new players]
  analytics_events: [onboarding funnel]
  test: watch testers without helping
  aufwand: M
- id: M3-ADS-01
  titel: Icon, 3-5 thumbnails, small ad test
  ziel_kpi: PTR
  dateien: []
  abhaengigkeiten: [M1-ART-01]
  aufgabe: One subject, one emotion; thumbnails show real moments.
  akzeptanzkriterien: [thumbnail test running]
  analytics_events: []
  test: Creator Dashboard
  aufwand: M
- id: M4-LIVE-01
  titel: Update rhythm
  ziel_kpi: D7
  dateien: [Shared/Config/Live.luau, Moments]
  abhaengigkeiten: [M3-ADS-01]
  aufgabe: Every second Saturday new moments and a limited item; append only.
  akzeptanzkriterien: [next two events in the config before release]
  analytics_events: [Upload_<rarity>]
  test: change Epoch in a test place
  aufwand: M
```

## 5. A/B test backlog

| Hypothesis | Variant | Target | Guard |
|---|---|---|---|
| Faster moments keep new players | interval 14 s vs 9 s | session length | frame rate |
| A bigger speed bonus makes the race more exciting | 0.5 vs 1.0 | uploads per session | D1 |
| Copies earning more feels fairer | 0.35 vs 0.5 | D1 | uploads per session |
| A free scooter early shows the car fantasy | 300 vs 0 cash | D1 | cash balance |
| Caption picking is fun, not friction | 3 vs 2 options | uploads per session | click scores |
| Starter pack price | two price points | conversion | D7 |

## 6. Live calendar, 8 weeks after release

| Week | Content |
|---|---|
| 1 | Fixes from funnel; Saturday dragon-vs-mech event announced |
| 2 | Event 1 ends, event 2 with its limited item |
| 3 | 4 new moments, car meet promotion |
| 4 | Event 3; first price test |
| 5 | 4 new moments, new furniture |
| 6 | Event 4 |
| 7 | Season 2 teaser; trading on if tests passed |
| 8 | Season 2 and Neon Nights universe push |

`Live.luau` holds 4 events and 2 seasons. Add entries before week 8, nothing repeats on its own.

## 7. Risks and policy check

- [ ] Maturity questionnaire filled in honestly (media sharing, gentle scary moments)
- [x] No paid random items
- [x] Trading checks `PolicyService` eligibility; Robux items cannot be traded
- [x] No typed text from players; captions are presets
- [x] No rewards for likes or favourites of the game
- [x] No third-party brands, characters or music
- [ ] `ProcessReceipt` tested: leave during purchase, save failure, double call
- [ ] Data-loss test: shutdown, rejoin on another server
- [ ] Remote exploit test
- [ ] 30+ FPS on a weak phone
- [ ] Publishing needs: verified account for all ages (see growth plan section 7)

Check in Creator Hub before release: notification sending (needs Open Cloud; only the opt-in prompt is built), rewarded video eligibility, subscriptions, live Configs.

# Handoff for the next Claude session

**Project:** Roblox game "Caught in 4K". Read `docs/PLAN.md`, then `docs/ASSETS.md` and `docs/WORLD.md`.
The user's two source files are the game brief (source of truth) and a growth/monetization playbook.

**Branch:** `claude/project-thread-ax0l3e`. Code in `src/`, art in `assets/` (owned by a second session that works on Kane's PC with Blender; do not edit `assets/`).

**State:** every stage of the brief is coded and type-checks; `lune run tests/run` passes. Nothing has been played in Roblox Studio yet.

**Since Kane's 8-point feedback (28 Dec):** five-button HUD and one window style (`client/UI/Window.luau`), city map and announced big moments (`MomentDirector`, `Controllers/Map`), every clip is rated (`shared/SceneJudge`, `server/Services/Spotter`), followers and likes, walk speed 28, one house per player on `HomePlot_N` markers (`Services/Homes`; plain stand-in houses until the art ships `House_<tier>` and `HouseForSale`). The art thread is redoing roads, models and houses.

**Rework (master prompt):** coded, see `docs/REWORK.md`; untested in Studio. The new map is in; SunsetDesert, SnowPeaks and Coast have no moments yet (`CityInfo.Spots` has free circles for them).

**Next, in order**
1. Playtest (docs/TESTING.md) and fix runtime errors; check the UI on a phone-sized screen.
2. Plug in art: City model, actor models, animations (`Assets.Anims.Animator`), VFX, sound ids.
3. Data and trade tests, then `Trading.Enabled = true`.
4. Server speed check for vehicles; product ids in `Config/Store.luau`.

**Not built:** rewarded video, subscriptions, sending experience notifications, translation, contextual offers.

**Rules of the codebase:** server decides scores, money and items; tuning in `Shared/Config`; `Live.luau` is append-only; paid items never change score or speed; Cash is never sold.

**Build:** `rojo build -o build/CaughtIn4K.rbxl` (Rojo 7.6). Type check: `luau-lsp analyze` with a Rojo sourcemap.

**Instructions from Kane's project settings:** commit and push finished changes to the repo with a Rojo build; copy the build and changed art to the local folder `Roblox-Dev/Caught in 4K`; at 95 % of budget, commit half-done work to a sub-branch with a handoff note; send progress updates with a picture.

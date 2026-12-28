# Pets, eggs, icons
Python only. Order:
1. `python build.py` sculpts 30 pets, 6 eggs in two halves, stand, fusion machine, leaderboard and subway platform into `out/pets.pkl`, and draws the four look pictures.
2. `python icons.py jobs`, render with `shot.py` in Blender, `python icons.py finish` draws the 71 menu icons.
3. `python pack.py glb` writes `meshes.json`, `pictures.json`, the models, `PetSkins.luau`, `UiIcons.luau` and `UPLOAD TO ROBLOX/New - pets and effects`.
4. Kane uploads and saves `pets.rbxm` back. Turn it into `.rbxmx` with rojo, then `python ../mesh/ids.py pets.rbxmx --csv ids.csv`, `python pack.py`, `cd ../voxel && python vfx.py`. Sound ids go into `../sound_ids.json`, then `python ../sound_ids.py`.

Do not rebuild meshes between upload and step 4. Until then eggs, boards and stations are simple parts.
`../../HatchShow.luau` is the hatch and fusion show, tried without Studio by `../tools/luarun.py`. `../voxel/casts.py` picks who plays in the moments.

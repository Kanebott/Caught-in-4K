# Realistic city
Meshes and pictures of the city, made by Python only. Order:
1. `python tex.py` draws the surfaces into `out/tex` (`C4K_City_<surface>_<C|N|R>.png`, sky).
2. `python export.py glb` builds every model of `../voxel/realistic.py` and writes `meshes.json`, `out/real.pkl` and three GLB files for Studio's 3D Importer (`UPLOAD TO ROBLOX/New - realistic city`).
3. Kane imports them and saves the models back as `.rbxm`. Turn those into `.rbxmx` with rojo, then
   `python ../mesh/ids.py houses.rbxmx towers.rbxmx street.rbxmx --csv pictures.csv`.
4. `cd ../voxel && python make.py && python layout.py && python vfx.py`, then `python ../city/ground.py` (asphalt, pavement, sky), then `rojo build`.

Until step 3 is done kit.py keeps the old model of the same name (list "wait for uploads" in make.py).
Do not rebuild meshes between the upload and step 3: sizes and ids belong together.
`C4K_FAKE=1` with `C4K_MODELS` / `C4K_ASSETS` pointing to a copy = dry run as if everything were uploaded.

Files: `arch.py` walls, windows, doors, trim; `houses.py` townhouses; `blocks.py` all other buildings; `landmarks.py` newsroom and player houses round the rooms of `estate.py` / `homes.py`; `props.py`, `squares.py` street things and gates; `look.py` + `view.py` + `shots.sh` pictures of models or a piece of the city.

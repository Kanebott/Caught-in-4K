"""Takes the ids Kane pasted into "UPLOAD TO ROBLOX/ids.txt" over into the id tables. Then run voxel/vfx.py and sound_ids.py; stud_diffuse is printed for assets/materials."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); pic, snd, mode = {}, {}, None
for line in open(os.path.join(H, '..', '..', 'UPLOAD TO ROBLOX', 'ids.txt'), encoding='utf-8-sig'):
    if line.strip() in ('PICTURES', 'SOUNDS'): mode = pic if line.strip() == 'PICTURES' else snd
    m = re.match(r'\s*C4K_(\w+)\s*=\s*\D*(\d{6,})', line)
    if m and mode is not None: mode[m[1]] = int(m[2])
for path, new in ((os.path.join(H, 'textures', 'ids.json'), pic), (os.path.join(H, 'sound_ids.json'), snd)):
    old = json.load(open(path)) if os.path.exists(path) else {}; old.update(new); json.dump(old, open(path, 'w'), indent=1, sort_keys=True)
print(len(pic), 'pictures', len(snd), 'sounds; stud', pic.get('stud_diffuse'))

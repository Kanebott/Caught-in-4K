"""Writes assets/SoundIds.luau from assets/sfx and assets/source/sound_ids.json (name -> uploaded id, 0 = not uploaded yet)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, '..'); J = os.path.join(H, 'sound_ids.json'); ids = json.load(open(J)) if os.path.exists(J) else {}
names = sorted(f[:-4] for f in os.listdir(os.path.join(A, 'sfx')) if f.endswith('.ogg'))
open(os.path.join(A, 'SoundIds.luau'), 'w', encoding='utf8', newline='\n').write('\n'.join(['-- Owned by the art thread, written by assets/source/sound_ids.py. Uploaded Roblox sound ids; 0 means "not uploaded yet" and the game stays silent.', '-- Files: assets/sfx/<name>.ogg. Effects VFX_<name> have a sound of the same name. Bed_<District> are 32 second loops.', 'return {'] + ['\t%s = %d,' % (n, ids.get(n, 0)) for n in names] + ['}', '']))
print(len(names))

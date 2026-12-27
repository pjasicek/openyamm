"""install_list.py: writes INSTALL.md (what to install, in order, with checksums) and proposed_rows.yml (the three rows for worlds/mm8/models/actors.yml, made by bind.py from the rows installed now). Reads assets_dev, installs nothing."""
import hashlib, json, re, struct, subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; A = R / 'assets_dev/worlds/mm8/models/actors.yml'; o = P / 'work/tmp/actors_bound.yml'
subprocess.run([sys.executable, '-B', str(P / 'scripts/bind.py'), str(A), str(o)], check=True)
rows = [b for b in re.split(r'(?m)^(?=- descriptor: |# )', o.read_text()) if re.match(r'- descriptor: Dragon Hunter [ABC]\n', b)]; assert len(rows) == 3
(P / 'proposed_rows.yml').write_text('# Proposed rows of the three dragon hunters for worlds/mm8/models/actors.yml (written by scripts/install_list.py; NOT installed).\n' + ''.join(rows))
sha = lambda f: hashlib.sha256((P / f).read_bytes()).hexdigest(); D = 'level_generation/creatures/mm8_m456_opus'
def head(f): b = (P / f).read_bytes(); return json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])
def counts():
    def row(f, node, tail=''): d = head(f); m = {x['name']: sum(d['accessors'][p['indices']]['count'] // 3 for p in x['primitives']) for x in d['meshes']}; return ' | '.join(f"{m[node + l + tail]:,}" for l in ('', '_LOD1', '_LOD2', '_LOD3'))
    b, s = 'export/mm8_m456_opus.glb', 'export/mm8_m456_sword_opus.glb'
    return f'''| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---|---|---|
| body | {row(b, 'DragonHunter')} |
| shadow | {row(b, 'DragonHunter', '_Shadow')} |
| sword | {row(s, 'Sword')} |
'''
(P / 'INSTALL.md').write_text(f"""# Install list, mm8_m456 (not installed)

User, 25 Dec: may be installed after the reduction; the lead installs. All commands from the repository root.

{counts()}
Clips of the body: {', '.join(x['name'] for x in head('export/mm8_m456_opus.glb')['animations'])}. `Jog` is a second name of `Running`, for published mods that bind the old name.

1. Back up into `{D}/work/before_install/`: `mm8_m456.glb` and `mm8_m456_sword.glb` from both `assets_source/worlds/mm8/models/` and `assets_dev/worlds/mm8/models/` (two folders), and `assets_dev/worlds/mm8/models/actors.yml`.
2. Check the two exports:
   - `export/mm8_m456_opus.glb` sha256 `{sha('export/mm8_m456_opus.glb')}`
   - `export/mm8_m456_sword_opus.glb` sha256 `{sha('export/mm8_m456_sword_opus.glb')}`
3. `tools/heavy.sh 8 python3 tools/install_model.py {D}/export/mm8_m456_sword_opus.glb --name mm8_m456_sword.glb --world mm8` (replaces the old sword under its old name)
4. `tools/heavy.sh 8 python3 tools/install_model.py {D}/export/mm8_m456_opus.glb --name mm8_m456.glb --world mm8` (replaces the old model)
5. Right after it, the three rows: `python3 {D}/scripts/bind.py assets_dev/worlds/mm8/models/actors.yml {D}/work/tmp/actors_new.yml`, look at the difference (only `Dragon Hunter A`, `B` and `C`, as in `proposed_rows.yml`), copy it to a temporary name beside `actors.yml` and rename it (`assets_dev` files are hard-linked: never write in place). Steps 4 and 5 belong together: the old rows do load with the new model (it still answers to `Jog`), but their strides, look limits and blow time are those of the old one.
6. Regression case `mm8_dragon_hunter_actor_models_keep_native_roles` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`: new clip lengths and values in `README.md`, "For the lead: regression case". File names, node names and the three LODs stay as the case has them.
7. After the install: that case, `tools/cook_models.py --verify`, the gait gate on the installed model, one look in the game. `bind.py` works on the old rows only and stops with an error if they were changed meanwhile.
8. For the commit, force-add what git ignores: `proposed_rows.yml` and `scripts/shape.json`, `face_targets.json`, `face_ids.json`, `grip.json`, `fist_free.json`, `tune.json` and `scripts/reduce/first/LOD1.npz`, `LOD2.npz`, `LOD3.npz`. Leave `work/donors.txt` out.
""")
print('INSTALL.md, proposed_rows.yml')

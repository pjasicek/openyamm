"""install_list.py: writes INSTALL.md (what to install, in order, with checksums) and proposed_rows.yml (the three rows for worlds/mm7/models/actors.yml, made by bind.py from the rows installed now). Reads assets_dev, installs nothing."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; A = R / 'assets_dev/worlds/mm7/models/actors.yml'; o = P / 'work/tmp/actors_bound.yml'
subprocess.run([sys.executable, '-B', str(P / 'scripts/bind.py'), str(A), str(o)], check=True)
rows = [b for b in re.split(r'(?m)^(?=- descriptor: |# )', o.read_text()) if re.match(r'- descriptor: Fighter Chain [ABC]\n', b)]; assert len(rows) == 3
(P / 'proposed_rows.yml').write_text('# Proposed rows of the three women in mail (monsters 253 to 255) for worlds/mm7/models/actors.yml (written by scripts/install_list.py; NOT installed).\n' + ''.join(rows))
sha = lambda f: hashlib.sha256((P / f).read_bytes()).hexdigest()
def counts(f):
    """triangles of every mesh of a GLB"""
    b = (P / f).read_bytes(); d = json.loads(b[20:20 + int.from_bytes(b[12:16], 'little')]); return f'Triangles of `{Path(f).name}`: ' + ', '.join(f"{m['name']} {sum(d['accessors'][p['indices']]['count'] // 3 for p in m['primitives']):,}" for m in d['meshes']) + '.'
(P / 'INSTALL.md').write_text(f"""# Install list, mm7_m222 (not installed)

**User, 25 Dec: may be installed after the reduction; the lead installs.** All commands from the repository root.

1. Back up into `level_generation/creatures/mm7_m222_opus/work/before_install/`: `assets_source/worlds/mm7/models/mm7_m222.glb`, `assets_dev/worlds/mm7/models/mm7_m222.glb`, `assets_dev/worlds/mm7/models/actors.yml`.
2. Check the two exports:
   - `export/mm7_m222.glb` sha256 `{sha('export/mm7_m222.glb')}`
   - `export/mm7_m222_sword_opus.glb` sha256 `{sha('export/mm7_m222_sword_opus.glb')}`

   {counts('export/mm7_m222.glb')}
   {counts('export/mm7_m222_sword_opus.glb')}
   The body has two more clip names for published mods: `Walk2` plays `Walking`, `Jog` plays `Running` (`lods.sh` adds them).
3. `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm7_m222_opus/export/mm7_m222_sword_opus.glb --world mm7` (a new file; the old `mm7_m222_sword.glb` stays until nothing names it)
4. `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm7_m222_opus/export/mm7_m222.glb --world mm7` (replaces the old model)
5. Right after it, the three rows: `python3 level_generation/creatures/mm7_m222_opus/scripts/bind.py assets_dev/worlds/mm7/models/actors.yml level_generation/creatures/mm7_m222_opus/work/tmp/actors_new.yml`, look at the difference (only `Fighter Chain A`, `B` and `C`, as in `proposed_rows.yml`), copy it to a temporary name beside `actors.yml` and rename it (`assets_dev` files are hard-linked: never write in place). Steps 4 and 5 belong together: the old rows hold the old sword, strides and blow time.
6. `game/outdoor/HeadlessOutdoorDiagnostics.cpp` has no regression case that names this model or its three monster ids; the values for a new one are in `README.md`, "For the lead: regression case".
7. After the install: `tools/cook_models.py --verify`, the gait gate on the installed model, one look in the game. `bind.py` works on the old rows only and stops with an error if they were changed meanwhile.
""")
print('INSTALL.md, proposed_rows.yml')

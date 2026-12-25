"""install_list.py: writes INSTALL.md (what to install, in order, with checksums, and the leftovers the lead accepted) and proposed_rows.yml (the three rows for worlds/mm8/models/actors.yml, made by bind.py from the rows installed now). Reads assets_dev, installs nothing."""
import hashlib, re, subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; A = R / 'assets_dev/worlds/mm8/models/actors.yml'; o = P / 'work/tmp/actors_bound.yml'; Q = 'level_generation/creatures/mm8_m460_opus'
subprocess.run([sys.executable, '-B', str(P / 'scripts/bind.py'), str(A), str(o)], check=True)
rows = [b for b in re.split(r'(?m)^(?=- descriptor: |# )', o.read_text()) if re.match(r'- descriptor: Cleric \(human male\) [ABC]\n', b)]; assert len(rows) == 3
(P / 'proposed_rows.yml').write_text('# Proposed rows of the three clerics with staff for worlds/mm8/models/actors.yml (written by scripts/install_list.py; NOT installed).\n' + ''.join(rows))
sha = lambda f: hashlib.sha256((P / f).read_bytes()).hexdigest()
(P / 'INSTALL.md').write_text(f"""# Install list, mm8_m460 (not installed)

User, 25 Dec: may be installed after the reduction; the lead installs.

All commands from the repository root.

1. Back up into `{Q}/work/before_install/`: `mm8_m460.glb` and `mm8_m460_staff.glb` from `assets_source/worlds/mm8/models/` and from `assets_dev/worlds/mm8/models/`, and `assets_dev/worlds/mm8/models/actors.yml`.
2. Check the two exports:
   - `export/mm8_m460.glb` sha256 `{sha('export/mm8_m460.glb')}`: 10,800 / 3,399 / 1,443 / 873 triangles, shadows 1,193 / 992 / 593 / 343
   - `export/mm8_m460_staff_opus.glb` sha256 `{sha('export/mm8_m460_staff_opus.glb')}`: 962 / 338 / 191 / 155 triangles
3. `tools/heavy.sh 8 python3 tools/install_model.py {Q}/export/mm8_m460_staff_opus.glb --world mm8` (a new file; the old `mm8_m460_staff.glb` stays until nothing names it)
4. `tools/heavy.sh 8 python3 tools/install_model.py {Q}/export/mm8_m460.glb --world mm8` (replaces the old model)
5. Right after it, the three rows: `python3 {Q}/scripts/bind.py assets_dev/worlds/mm8/models/actors.yml {Q}/work/tmp/actors_new.yml`, look at the difference (only `Cleric (human male) A`, `B` and `C`, as in `proposed_rows.yml`), copy it to a temporary name beside `actors.yml` and rename it (`assets_dev` files are hard-linked: never write in place). Steps 4 and 5 belong together: size, strides, blow times and the staff file of the old rows do not fit the new model.
6. Regression case `mm8_cleric_actor_models_keep_tiers_roles_and_staff_cast` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`: new clip seconds and the new staff file name are in `README.md`, "For the lead: regression case".
7. After the install: that case, `tools/cook_models.py --verify`, the gait gate on the installed model, one look in the game. `bind.py` works on the old rows only and stops with an error if they were changed meanwhile.

## Accepted leftovers (lead, 2026-12-24)
- Shoulders a little wide against the sprite; the edge of the V is ragged at LOD3 when that level is forced close up.
- `gate.py`, 4 values over their limits, all in Death and hidden inside the robe: hem 19 mm in the floor, skin through the waist 46 mm, foot 14 mm outside the skirt, front cloth 26 mm in the skirt.
- `see_through.py`: 9,347 rays at LOD2 and 12,767 at LOD3 of 6 million, mostly the one-sided front strips seen from behind.
- Cast: the light leaves 2.3 to 2.9 times as late as in the native action, the length of the clip the user accepted.

## Left from the round of 2026-12-25 (staff arm and face; reported, not yet judged)
- Elbow outside the shoulder at the hit 13 cm in Strike, 12 cm in Cast (target 10); chest turned 43 degrees in Strike (target 25 to 35).
- `look_gate.py 15 8`: Strike, hair 5 mm in the collar (limit 4), one frame before the hit.
- Close up only: a small dark notch at the front of the left armhole, a faint tone edge at the left of the neck, thin dark lines under the eyes when LOD2 is forced close up. All three were in the build before.

## Second round of 2026-12-25 (the calm robe; accepted by the lead but for Jog and Death)
- Only the turns of the cloth joints changed, mesh and textures are byte for byte the build before.
- The hem spreads wider than before in Strike, and the feet show less: a calm hem that stays on the ground has to go outwards when he bends his knees.
- `see_through.py`: 532, 1,335, 9,481 and 12,929 rays (LOD0 to LOD3) of 6.0 to 6.1 million; before 526, 1,305, 9,347 and 12,767, with about 1 % fewer rays on the robe.

## Third round of 2026-12-25 (Jog and Death; reported, not yet judged)
- Only the cloth turns of Jog and Death changed; everything else in the GLB is byte for byte the build before.
- Jog: a front corner of the hem lifts and shows the dark inside for a moment (0.13 s). Death: the robe swings back slightly less in the fall than before.
- `see_through.py`: 528, 1,341, 9,396 and 12,872 rays (LOD0 to LOD3).

## Reduction of 2026-12-25 (approved by the lead)
- No clip alias is needed: every clip name of the installed model is in the new one; `Strike` is new.
- Known flaw, accepted: in the Cast at LOD2, seen from the front, a few light dots of single pixels on a fold of the robe. The game reads the texture beside its piece on a face seen edge-on; a real cure would be in the shader.
- `see_through.py`: 580, 3,664, 10,138 and 13,489 rays (LOD0 to LOD3) of about 6 million; no opening to be seen. LOD2's shadow mesh stands up to 95 mm out of the body (49 before), no fault seen.
- Not checked: a moving film of the level switches, a normal game run with these files, shadows on tiers B and C.
- The files before it: `work/before_reduce/`.
""")
print('INSTALL.md, proposed_rows.yml')

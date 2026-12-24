# Hand-off: `mm8_m444`

**Installed 2026-12-24 (body only; the sword stays the one of 2026-10-19). Nothing is left to do on the model.** Read `README.md` for the pipeline table, the decisions and the frozen files.

- **Lighter far levels installed 2026-12-24 by the lead** (LOD2 2,099 -> 1,900, shadow of LOD1 1,599 -> 1,249, the rest unchanged). Back to the heavier levels: `work/before_reduce/`, how: "Lighter far levels" in `README.md`. Never delete that folder.
- Installed file: `export/mm8_m444.glb`, sha256 `4670221992b1…` (before the lighter levels `942a0352adc4…`), the same bytes as `assets_source/worlds/mm8/models/mm8_m444.glb`.
- Install again: `bash scripts/install_all.sh LEAD_SAID_INSTALL` (backup, model, three rows of `actors.yml`, the game's own model check). Only on the lead's word.
- Back to the old model: `python3 scripts/backup.py restore` (model, its textures and the three rows, from `work/before_install/`; never delete that folder). Without `restore` it now stops with
  "installed files differ from the backup"; that is right, because the new model is installed.
- A change of colour: `scripts/tune.json`, then `bash scripts/rebuild_all.sh` (about 15 minutes, installs nothing). UVs and paint hang on `work/frozen/`; small mesh changes that keep the UVs go into
  `scripts/close_cuffs.py`, then also `lods.py LOD1 LOD2 LOD3 S0 S1 S2 S3` and after it `scripts/reduce/final.sh`, whose result goes to `export/`; `lods.py` alone brings the heavier levels back.
- Still open for the lead: the regression case (last section of `README.md`) had not been run by this agent.
- 0 Meshy credits used. STOP A versions of the changed scripts: `work/old_scripts/` (git-ignored).

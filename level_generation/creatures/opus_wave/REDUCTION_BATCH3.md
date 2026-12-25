# Triangle reduction, lead C's five characters (25 Dec 2026)

User, 25 Dec, after looking at all five: "OK good enough, reduce triangles on all, mainly lod1-lod3". The looks, clips and textures are accepted as they are: change nothing else (no softening of the dragon hunter's green patches).

**Install (user, 25 Dec: "you can then install to assets_dev"):** after the lead has approved the lighter version, and only by the lead. Workers put nothing into `assets_dev` or `assets_source`.

Read: [REDUCTION_BRIEF.md](REDUCTION_BRIEF.md) (what the game shows at which size, method, test, rules, disk space), the lessons in [REDUCTION_BATCH2.md](REDUCTION_BATCH2.md), your project's `README.md` and `HANDOFF.md`. Differences here:

## Now, triangles LOD0 / 1 / 2 / 3

| Character | Body | Shadow | Held weapon |
|---|---|---|---|
| `mm8_m456` dragon hunter | 10,073 / 5,399 / 2,400 / 1,300 | 1,600 / 1,600 / 849 / 500 | 624 / 330 / 180 / 130 |
| `mm7_m222` soldier woman | 11,887 / 4,900 / 2,050 / 1,260 | 1,500 / 1,149 / 779 / 460 | 712 / 322 / 276 / 174 |
| `mm7_m410` thief | 11,267 / 5,000 / 2,200 / 1,300 | 1,599 / 1,250 / 849 / 500 | 306 / 150 / 75 / 39 |
| `mm8_m432` dark elf | 11,810 / 4,840 / 2,116 / 1,260 | 1,752 / 1,339 / 869 / 501 | 440 / 200 / 150 / 119 |
| `mm8_m460` cleric | 11,986 / 4,900 / 2,193 / 1,292 | 1,592 / 1,242 / 842 / 493 | 962 / 500 / 319 / 319 |

## Targets

| Level | First candidate | Second, if the first is clean |
|---|---|---|
| LOD3 | 900 | 700 |
| LOD2 | 1,600 | 1,350 |
| LOD1 | 4,000 | 3,400 |
| Shadows | 1,200 / 1,000 / 600 / 350 | - |
| Weapon LOD1 / 2 / 3 | about 60 % / 50 % / 50 % of today's | - |
| LOD0 | about 10 % less, one attempt | - |

- Order: LOD3, LOD2, LOD1, weapon, shadows, LOD0 last. The far levels matter most.
- **The user asked for fewer triangles, so "kept" needs a picture of the fault that stopped it.** Judge at the size the game shows; a small difference that is only found in the three times enlarged sheet does not stop a level. These do:
  a hole or see-through line, a lost or smeared face, a lost weapon tip or grip, a strap, belt or buckle that breaks up, a changed outline of head, hands or weapon, a jump at the level switch.
- If one part stops a level, give that part its triangles back and take them elsewhere (torso, skirt, sleeves, trousers, boots, hidden surface) instead of giving up the level. At most three candidates per level.
- LOD0: only from surface nobody sees and flat cloth or plate. Face, eyes, ears, hair outline, neck seam, hands, armholes, weapon grip and everything that bends in the new attack stay exact. Under 8 % gain, or any visible difference in close-up: keep it.
- The clips are newer than the old reduction tests. Test every changed level on **all frames of all clips** for holes, and film the widest attack, cast, run and death frames. Dark elf: the closed shoulders (from behind and the other side, arm raised).
  Cleric: hem and lining in Jog and Death, front strips, staff shaft and blade. Soldier woman: shoulder plate in the deep bow. Dragon hunter: helmet prongs, saw edge. Thief: mask, dagger.
- Clips, skeleton, sockets, bounds, variants on every level, textures and `proposed_rows.yml` stay as they are. Prove it with the project's `verify_glb.py` / `same_shape.py` or a direct comparison.

## Files and work

- Backup of today's `export/*.glb` with sha256 into `work/before_reduce/` first. Work in `work/reduce/`, candidate at `work/reduce/<name>.glb`. **Leave `export/` alone until the lead approves:** the user's viewer loads it.
- In the game only through your project's private mount (`candidate.sh`, `--extra-mount`), never through `assets_dev`.
- Heavy jobs only through `heavy3.sh`, one at a time per worker. The disk is 99 % full (63 GB free): one reused run folder for films, and delete your own frames as soon as the sheet is made.
- Split slow checks by level or clip and run the parts together, own scripts in about a minute; leave no frames out.
- No git changes, no builds, no shared files, no other agents, no donor clip names in tracked files, no Meshy, no Codex.

## Report (one stop, then wait)

Table old and new per level (body, shadow, weapon); what stopped each level, with its picture; difference numbers; gates as printed; proof that the rest is unchanged; candidate paths; one sheet per changed level (old left, new right, at the
shown size and enlarged, front, side, back, widest attack frame); one picture of the level switches; what was not checked.

After the approval: candidate into `export/`, new sha256 and counts in `INSTALL.md`, `README.md` (how the lighter levels are built, so that a rebuild does not bring the heavy ones back) and `HANDOFF.md`.

## Lessons from lead D's first character (`mm6_mfp`, 25 Dec)

- Clean at the shown size: LOD1 3,699, LOD2 1,599, LOD3 800, shadows 1,200 / 1,000 / 600 / 350. A good place to start.
- One step lower broke: LOD1 3,500 (waistband edge torn, arm through the sleeve), LOD2 1,352 (chin and anklets lost), LOD3 700 (head and hair shrank). LOD0 had 2 % to give there; one quick estimate is enough before you call LOD0 "kept".
- `opus_wave/same_but_lods.py <old> <new>` proves that only the levels changed.
- `cp -r --reflink=auto` makes a real copy on this disk (a private game folder: 9.7 GB). Use hard links and never write into them: new file, then rename.

## Before each install (lead): old clip names

Published mods may bind clip names of the old models; a missing one stops the mod's map from loading. Add them last, on the approved candidate, with `claude_shared/add_clip_alias.py <in> <out> <clip> <old name>`, then renew the sha256 in `INSTALL.md`:

| Model | Old name -> plays |
|---|---|
| `mm8_m456` | `Jog` -> `Running` |
| `mm7_m222` | `Walk2` -> `Walking`, `Jog` -> `Running` |
| `mm7_m410` | `Running` -> `Jog` |
| `mm8_m432` | `Walk2` -> `Walking`, `Jog` -> `Running` |
| `mm8_m460` | none lost |

Also check that sockets and held-weapon nodes the old rows name still exist, or that the old weapon files stay installed.

## State

- `mm7_m222` (25 Dec): approved by the lead: LOD1 3,399, LOD2 1,349, shadows 1,199 / 999 / 600 / 350, sword LOD1-3 210 / 148 / 94; LOD0 kept (3.7 % to give). LOD3 749 has a hole above the sash in Walking and Sprint: one more candidate, then into `export/`.
- **Lesson:** a faceted helmet and a dark gap under its brim at LOD1 and LOD2 were cured at the same count by moving the vertices back onto LOD0's surface and giving helmet and brim more weight. LOD3 at 700 made the helmet pointed, 750 kept it round.
- **Lesson:** no gate found the hole above the sash, only pictures against the sky did. Look at walk and run frames against a bright sky at LOD3.
- `mm8_m456` (25 Dec): approved by the lead: LOD1 3,699, LOD2 1,380, LOD3 799, shadows 1,200 / 1,000 / 600 / 349, sword LOD1-3 180 / 84 / 62; LOD0 kept (5.1 % to give). Goes into `export/`, then the lead installs.
- **Lesson:** a saw edge does not survive an automatic collapse; lighter blades laid by hand (`mm8_m456_opus/scripts/reduce/`) keep teeth, guard and pommel at half the triangles.
- `mm8_m432` started; `mm7_m410` waits for a free place.
- `mm8_m456` **INSTALLED 25 Dec.** Size corrected at the install (scale 111.76), see its `HANDOFF.md`. `HeadlessOutdoorDiagnostics.cpp`: his clip lengths changed, needs the shared build.
- **Lesson: measure the standing height of the final GLB times the row's scale against the old model before the install.** A change of proportions changes the height. The other four were measured 25 Dec: m222 160.9 (old 163.8), m410 200.5 (202.9), m432 217.3 (217.3), m460 186.0 (187.9): fine.
- `mm8_m460` (25 Dec): approved by the lead: LOD0 10,800 (10 % from the robe, no difference at 1,400 px), LOD1 3,399, LOD2 1,443, LOD3 873, shadows 1,193 / 992 / 593 / 343, staff LOD1-3 338 / 191 / 155. Known flaw: 3 to 7 single light pixels along one robe fold in the cast at LOD2. Goes into `export/`, then the lead installs.
- **Lesson:** a pleated robe is best thinned by its own rows and folds, not by a collapse; the hem came out cleaner than before (`mm8_m460_opus/scripts/reduce/`).
- `mm8_m456`: the user finds the steel off after the install (camouflage); paint-only round, `lead_messages/mm8_m456.md`, last section. `mm7_m410` started.
- `mm7_m222` **INSTALLED 25 Dec** (LOD3 789, hole closed). `mm8_m460`: files final, installs after lead D's `mm6_dwa1`.
- **Lesson: a full cook (`tools/cook_models.py` without `--only`) deletes the textures of a model installed while it runs**: it lists the models at its start, prunes at its end and does not take the install lock. It happened to m222 (10:48 to 10:52); installing her again repaired it. After every install check that each texture named in the cooked GLB exists (`cooked_check.py`, "missing textures"), and look for `load failed` in the game log.
- `mm8_m460` **INSTALLED 25 Dec 11:11**; textures and walk gates ok; game run and regression case open until the build is finished.
- **Where the full cook comes from: every normal build of target `openyamm`** (`openyamm_cook_assets`, `game/CMakeLists.txt`). It deletes each `.oytex` that no source GLB named at its start, so an install during a build can lose its textures. Install only while holding `level_generation/projects/mm9r_common/locks/cmake_build.lock` and with no build or cook running, then run `cooked_check.py`. Way back is always `tools/install_model.py` on the saved source GLB, never the runtime file.
- **Height: check LOD3 too** (`stand_height.py` prints both). The regression cases and picking measure the coarsest level; `mm8_m460` failed there by 0.4 units although LOD0 was fine, scale raised to 104.9.
- State 25 Dec 11:35: `mm8_m456`, `mm7_m222`, `mm8_m460` installed; regression cases of m456 and m460 pass on the build of 11:23; validation of all worlds: 420 models, 0 refused. Open: m432 and m410 (reduction running), m456 repaint of the steel (body only).
- `mm8_m456` steel repaint accepted and **INSTALLED 25 Dec** (body `9cbb8dd9...`, images only; rows and sword unchanged; previous body `work/steel4/export_before_steel4.glb`).
- `mm8_m432` **INSTALLED 25 Dec 12:41** (LOD1 to LOD3 3,449 / 1,399 / 799; sword `mm8_m432_sword_opus.glb`); its regression case carries the new values, needs the next build. All 123 cases of the actors suite passed before this install, one process per case (460 s).
- `mm7_m410` **INSTALLED 25 Dec 13:32** (3,900 / 1,500 / 840; dagger `mm7_m410_dagger_opus.glb` on two nodes). All five are in; last build and full actors suite follow.
- **Final checks on the build of 25 Dec 13:35:** actors suite 123 passed, 0 failed (m432, m456 and m460 with their new values), validation of all worlds 420 models and 0 refused, no missing or stale texture. Commit lists for the v3.30 release session: `opus_wave/work/leadc_commit/` (git-ignored). Not committed by lead C.
- The actors suite in one process takes over nine minutes; run one process per case (`OPENYAMM_REGRESSION_FILTER=<case>`), eight at a time: six to eight minutes, nearly all of it one case that loads every map.

# MM8 pirate with cutlass and hook, rebuilt by Claude (`mm8_m412_opus`)

User request (2026-12-22): Claude, not Astra, rebuilds one character end to end; rig and clips from the MM9 or LoMM donor
library where they match. Prompt: `../astra_prompts/mm8/A01_mm8_m412.md`. **Installed 2026-12-22**, uncommitted, waiting
for the user's verdict. 20 of 60 allowed Meshy credits used.

## Result

- 11,933 / 5,964 / 2,368 / 1,306 triangles (LOD0-3, since the repair); body texture 2K, head 1K, three colours by region ramps.
- UVs: `../claude_shared/uv_atlas.py` (PartUV, seam pass, sparrow): body 79 %, head 73 % of the atlas.
- Bindings (six rows, `scripts/bind.py`): scale 133.6 (same standing height), Walking 1.66, Running 3.2, Sprint 3.2,
  blow at 0.76 s, head turn at most 38 degrees (the standing collar meets the cheek at 60).
- Checks passed: stride/window/floor gate (`review/gait_gate.txt`), winding, texture density, skinning 0.0 mm, LOD scores,
  regression `mm8_pirate_actor_models_keep_native_roles`, actor model validation for MM8.
- Pictures: `review/front_textured.png`, `review/installed.png`, old against new `review/ingame_c2.png`, LODs
  `review/ingame_lods.png`, knees and blow `review/knee.png`, `review/blow.png`, head turns `review/look.png`.
- **Repair of 2026-12-23** (feet, corpse, sash, boot cuffs, far LODs), **installed 2026-12-23**, no row changed: `HANDOFF.md`, `review/fix2/installed.png`. Steadier head in the three gaits, installed the same day: `scripts/calm.py`, `review/bob/`.
- Known leftovers: faint blue-grey streaks on
  the collar fold up close; the collar reads grey at LOD3.

## Closed sleeves (2026-12-22, user: "see-through cuff?")

The game draws front faces only; behind the 5 cm of cuff lining the sleeve was an open tube, so the ground showed through. `plug.py` adds a ring of
gathered cloth from the lining's rim into the wrist and the hook cup (76 triangles, own free spot of the atlas, painted UVs untouched); `export.py` calls it.
Test: `see_through.py` (rays that meet a back face first), one Blender per LOD. Blender pictures do not show such holes: Cycles draws both sides.
Triangles now 11,933 / 5,964 / 2,086 / 1,105. In the game: `review/cuff_ingame.png`.

## Second paint (2026-12-22, user: "bring the cloth and fist up to that level"; Discord: more chest hair)

Meshy's body paint (one pebble pattern, the sash printed on the trousers) is no longer used; the head keeps it. `repaint_views.py` renders the
frozen mesh in three sets, Codex paints materials over them (`codex_repaint.sh`, `references_repaint/`), `project_paint.py` and
`merge_paint.py` bring them onto the UVs, `compose.py` grades (`tune.json`, `second`). Chest hair: `face.py` `chest`. No Meshy credits.
Graded in the game: its light is brighter than the Blender renders (shirt luma .675, trousers .42). Pictures: `review/installed_paint2.png`.
Turn off with `"repaint": 0` in `tune.json`.

## Sword hand, redone after the user's review (2026-12-22)

The user found the sword hand buggy; the first gate had tested only the blade's centre line on every second frame. Found and fixed:
fist, guard and cuff 12 cm inside the belly at the end of the cut; wrist bent and twisted in the stand; blade direction flipping
between stand and walk; blade in front of the face in the run; hand spinning in the hit and the death; sash end inside the thigh.
The donor's wrist is no longer copied: `clips.py` `wield` keeps the hand in line with the forearm and follows a chosen blade
direction (`CARRY`), `swing` moves the arm clear, `settle` searches the death's forearm roll. Check: `scripts/hand_nums.sh` (all
clips, every frame, real meshes, about 1 min) and `scripts/hand_strips.sh <tag> "<clip> [frames first last]" ...`.
Left: the short sash end dips up to 3 cm into the trousers in the runs, attack and hit (7 cm in Look, 11 cm for both ends while he falls).

## Decisions

- Donor: LoMM `BANDIT` for all clips (its sword wrist is solved anew, see above). World rotations copied (both rigs use the 3ds Max Biped axes), root scaled 1.164,
  floor from the soles, sash and scarf tails by a low-passed Verlet chain (`scripts/clips.py`).
- Design authority: the native sprite (white shirt, light warm-grey trousers); the replaced model's trousers were too dark.

## Reduction, 2026-12-23 (`scripts/reduce/`), installed

| | LOD0 | LOD1 | LOD2 | LOD3 |
| --- | --- | --- | --- | --- |
| Pirate, colour triangles | 11,933 (kept) | 5,964 -> 4,898 | 2,368 -> 1,358 | 1,306 -> 727 |
| Pirate, shadow triangles | 11,933 -> 2,799 | 5,964 -> 2,399 | 2,368 -> 1,358 | 1,306 -> 727 |
| Cutlass triangles | 900 -> 712 | 414 -> 272 | 162 -> 124 | 54 -> 52 |

- **`final.sh` and `far.sh` bring the heavier mesh back** (`export/` still holds it). After them: `scripts/reduce/rebuild.sh <name>`, `final_check.sh`, look at the sheets, then
  `scripts/reduce/install.sh <name>` (both GLBs, never `actors.yml`). Way back: `scripts/reduce/install.sh back`, from `work/before_install_4/`.
- **`rebuild.sh` was not run in full.** Its steps were each run while the installed files were made. Its start is `work/reduce/before/source_*.glb` and `work/lod/lods.glb` (not in git): after a real
  change of the model, put the new heavy GLBs there first. `scripts/build_far.py` got switches (`FARSET`, `HEADSET`, `FARLIMIT`); the build without them was not checked again.
- LOD0 stays: at 2 mm / 15 degrees only 5 % could go. LOD1: body 3,200 and head 1,700 collapsed from LOD0 (`lod1.py`; the old LOD1 had a scarf-coloured spot on the cheek).
  LOD2 and LOD3: triangles per garment in `plans/i.sh`, own bake. Moving points back onto LOD0 afterwards (`fit.py`) made the switch to LOD3 worse and is not used.
- Collar: the shared step `drop_inverted_parts` threw it away as soon as it was reduced as a closed part (negative volume). Only its visible side is reduced now (`shown()` in `build_far.py`). Boot cuffs need 32 and 24 triangles, with fewer they turn dark.
- Cutlass: the far blade was dark because of wrong normals; `sword_normals.py` computes them anew (more vertices at LOD2 and LOD3: 204 and 87).
- Difference at the switch, before -> after (limit): LOD0/1 8.36 -> 8.00 (9.20), 1/2 13.88 -> 15.03 (15.27), 2/3 13.90 -> 14.74 (15.29). Little room is left at LOD2 and LOD3.
- See-through rays: LOD2 4,659 -> 4,848, LOD3 6,233 -> 7,881. One Walking frame: lowest point 16 mm above the floor at LOD2 (2 before), 21 mm at LOD3 (16 before).
- Seen in the game after the install (`moves.py`, beach of `out02.odm`): stand, idle move, run in, attack, blows taken, death. The game picks the clips and does not name them, so Hit and Sprint are not proven one by one.

## Rebuild

(The model before the reduction; see the section above for the last step.)


`scripts/final.sh maps` (about 1.5 min): textures, clips, LODs -> `export/mm8_m412.glb`. Then `scripts/candidate.sh` and
`scripts/ingame.py . <run> --world mm8 --ids 10,11,12 --cand [--fight|--look|--lod N]` test it in the game without
installing; `scripts/reinstall.sh` installs the model alone, `scripts/install.sh` also rewrites the six rows of `actors.yml`. `work/uv_*.blend` are frozen (Meshy painted them): never rerun `uv.py`.
Undo: header of `scripts/install.sh`; backup of before the wave in `work/before_install/`, of before the repair in `work/before_install_2/`.

## Lessons for the next one

- Test the candidate in the game before installing: it found what the renders did not. A zero-length normal becomes NaN and
  the game refuses the model; `build_actor_lods.py` drops the colour variants of LOD1 (`scripts/lod_variants.py`); the
  far-LOD collapse removes thin parts such as the hook unless they get their own budget (`scripts/build_far.py`).
- Meshy draws the outline of a hanging part onto the cloth behind it, in the colour and in the normal map.

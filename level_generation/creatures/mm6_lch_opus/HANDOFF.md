# Handoff: MM6 lich `mm6_lch` (installed 2026-12-23)

Paths are relative to this folder unless absolute. Contract: `../opus_wave/BRIEF.md` and `../opus_wave/ASTRA_TIPS.md`. Prompt: `../astra_prompts/mm6/D01_mm6_lch.md`.
Design decisions and all steps: `README.md`. Call this folder `$P`.

## State
- STOP B approved, the lead's short list done, **installed 2026-12-23**: `mm6_lch.glb` through `tools/install_model.py`, rows BLich A-C (MM6) and Xeen Lich A-C. Waits for the user's verdict.
- Xeen Lich E, on another model, took its clips by YAML alias from Xeen Lich C; it now has its old values written out (`scripts/alias_check.py`). Xeen's source file needed no change: it holds model and skin only.
- Same day, second install: LOD3 only, dark niche of the arm holes back (`scripts/install_2.sh`). LOD0 to LOD2, clips and bindings are identical to the first.
- Backups, verified: `work/before_install/` (the original; `scripts/restore.sh` puts it back) and `work/before_install_2/` (the first install). No git add or commit.
- **Calmer Walking: installed on 23 December (third install), model only.** Only the clip Walking differs from the second install. Head up 8.0 -> 3.4 %, side 6.7 -> 2.8 %, tilt 7 -> 3 degrees; knees at mid-stance 44 degrees.
  Way back: `work/before_install_3/` (verified). Clips of the second install: `work/bob/clips_installed.npz`. No `actors.yml` row changed (stride 1.7032 against 1.7039 bound).
- **Reduced: installed on 23 December (fourth install), model only.** 11,851 / 6,299 / 2,259 / 1,211 triangles (before 11,851 / 6,910 / 2,764 / 1,708), vertices 14,210 / 7,181 / 4,596 / 2,548 (before 15,961 / 7,729 / 5,525 / 3,544),
  shadow meshes 4,799 / 3,400 / 2,027 / 1,092. No clip, no `actors.yml` row changed. **`scripts/build.sh` and `scripts/lods.sh` bring the heavier model back into `export/`.** After them:
  `scripts/reduce/rebuild.sh export/mm6_lch.glb <name>`, `scripts/reduce/final_check.sh <name>`, look at the sheets, then `scripts/reduce/install.sh work/reduce/cand/<name>/mm6_lch.glb`. `export/` still holds the heavier model.
  Way back: `scripts/reduce/install.sh back` (from `work/before_install_4/`).
- Meshy credits used: 0 of 60. All 48 Codex repaint pictures exist (12 sets, 4 views; `references_repaint/`).

## Files
- Game mesh `work/s_low.npz`, sculpt for the bake `work/s_high.npz`, rig `work/rig.npz`, clips `work/clips.npz`: 11,851 triangles, 78 joints, at most 4 influences.
- UVs **FROZEN**: `work/geo_Head.npz`, `work/geo_Body.npz`. `work/frozen/` holds the last good copies of these, of the four bakes, the clips and `donor_clips.json`.
- `work/donor_clips.json`: the donor's clip names by role; `clips.py` needs it. `work/` is git-ignored and exists only on this disk.

## How to run
1. `scripts/build.sh [project|merge|compose|export]` -> `work/maps/`, `work/lod0.glb` with tiers. Colours: `scripts/tune.json`, then start at `compose`.
2. `scripts/lods.sh` -> `export/mm6_lch.glb` (5 min). `repair.py` ends early here, because its audit render finds no Vulkan device; the LODs are finished before that.
3. `scripts/candidate.sh`, `scripts/shoot.sh <name>`; `ingame.py` also has `--spot grass|dark`, `--dead`, `--lod n`; without `--cand` it shows the installed model.
4. Clips: `scripts/run_clips.sh <clip>`, then `contacts.py`, then `build.sh export` and on from 2.
5. Gates on the GLB: `scripts/see.sh <glb> <tag> LODn`, `scripts/gait.py --candidate <glb> --set walking=Walking --set run=Running`, `gate.py` (motion).

## Last measured (before the reduction; after it: `README.md`, "Reduction")
- check_glb: no FAIL, one LOOK (1 loose fragment). Triangles 11,851 / 6,910 / 2,764 / 1,708.
- see_through, holes per rays over all clips: LOD0 71 of 5.7 million (.001 %), LOD1 1,381 (.02 %), LOD2 4,837 (.09 %), LOD3 9,810 (.18 %; .33 % before the arm holes were closed).
- Gait and floor gate PASSED for all three tiers. Motion gate: hands and bracers under .5 mm from body and legs; Running leg into cloth 8.4 mm; sleeve tops inside the arm hole up to 55.7 mm (Fidget), hidden under the wings.
- Corpse: crown 6 mm, hands 2, boots 2, chest plate 26, pelvis bone 80 above the ground (belly on the belt buckle, 26); loincloth 15 mm in the ground.
- Stretch over all clips: worst 2.0 (boot, Death), limit 2.5. Weak texels: `review/B_weak_texels.png`; red on top of wings and skull, insteps, some finger backs.

## Still not good
- Arm raised: the dark niche in the arm hole of the cuirass shows (accepted by the lead).
- Corpse: knees 7 and 10 cm above the ground, chest 2.6 cm (accepted). Loincloth 15 mm in the ground.
- LOD2 and LOD3: the teeth are two strips with a dark upper half; the crown loses its steps and the gem; the LOD3 fingers break up.
- Boot studs are gone at LOD1. The gem of the bracers is a brown spot from LOD1 on. LOD3 has almost no buckle ring.
- In game the liches answered every time with the Cast clip, also at 200 units; the Attack clip was seen there only as frozen frames (`review/lod_bend_check.png`).

## Traps
- Do not rerun `uv.py`, no change of topology. After `rig.py` run `cords.py`, then `roots.py`, each once.
- Whole-skirt cloth, reduced jaw and arch, single faces turned one by one, laces and bats as geometry: tried and dropped (reasons in `README.md`).
- `preserveboundary` in the far collapse dissolves the bracers. Holding the rims is why `tube()` exists.
- `gate.py`: a thin shell gave false readings for the wing; it checks by solid angle. Trust the picture too.
- The game tour sometimes gets no text input at the start; `shoot.sh` tries three times.

## Binding (made by `scripts/bind.py <in> <out>`, 3 rows each in MM6 and Xeen)
scale 105.42, run Running, stride_length 1.7039, run_stride_length 2.6303, attack_melee Attack impact .633, attack_ranged Cast impact .633 (glow palm_left, palm_right, release palm_left), cast Cast impact .633.
Clips in the GLB: Standing 2.70 s, Walking 1.07, Running .73, Attack 1.57, Cast 1.57, Hit 1.00, Fidget 2.00, Death 1.60, Dead 1.00. Taunt, Look and Swipe exist in `clips.npz` only.
Death: the lich rows have no burn; the old and the new model both turn into the loot bag about a second after the fall.

## Pictures (in `review/`)
`installed_old_new.png` (backup and installed files, same places and light), `ingame/inst_old*`, `ingame/inst_new*`. From STOP B:
`B_old_new_game.png` (old left, new right: shore, grass, dark), `B_lods_game.png` (LOD1, 2, 3), `B_far_game.png`, `B_dead_game.png`, `ingame/c8*` (stand, fight, look), `ingame/c6_m406` (beside the MM7 lich),
`B_turn.png`, `B_skull.png`, `B_details.png`, `B_hands.png`, `B_attack.png`, `B_cast.png`, `B_death.png`, `B_hit.png`, `B_weak_texels.png`. `A_*` files show the STOP A state.

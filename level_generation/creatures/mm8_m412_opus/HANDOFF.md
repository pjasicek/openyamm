# Hand-off: MM8 pirate, repair of 2026-12-23

State: repaired, checked, **installed 2026-12-23** at the lead's word (sha256 `9c1ec0ca9880`; since then replaced, see the head movement below). Backup of the
state before the repair: `work/before_install_2/` (`python3 scripts/backup2.py verify`).
`work/before_install/` (before the wave) is untouched. Install again (after a foreign cook):
`scripts/reinstall.sh`, which leaves `actors.yml` alone; `install.sh` rewrites its rows. No row of `actors.yml` changed.

Checks on the installed file: all worlds 0 refused (1382 descriptors, 420 models); `cooked_check.py` no stale model; winding 0 inverted
closed parts, source and cooked; texture density LOD0 as before (body 79.4 %, median 1566, spread 1.13; head 72.8 %, 759, 1.61), body
median LOD2 299 -> 297, LOD3 144 -> 133. Clip lengths equal the regression case. Picture: `review/fix2/installed.png` (`work/fix2/installed.py`;
the stipple on the bodies is the loot sack fading in).

## Head movement, installed 2026-12-23

`export/bob/mm8_m412.glb` (sha256 `bf6020d345cc`, now also `export/mm8_m412.glb`): the accepted model with new keys in Walking, Running and Sprint only; meshes, LODs, textures and all other clips
are byte for byte those of the repair (`work/bob/graft.py`). Backup of the state before: `work/before_install_3/` (`python3 scripts/backup2.py verify to=before_install_3`).
Made by `scripts/calm.py` (table `CALM`), which `clips.py` calls after the feet are planted: pelvis travel scaled per harmonic, the spine's sideways swing cut to 38 % in the runs,
neck and head steadied, in Walking the head follows 19 % of the chest's turn and 40 % of its nod (`follow`), arms kept in their directions, legs solved again onto the same footprints. No row changes.
Install again after a foreign cook: `scripts/reinstall.sh`. Numbers, strips, gates: `review/bob/`; tools: `work/bob/` (`bob_cand.py`, `meas.py`, `glbstrip.py`, `near.py`).

## What changed

- **Feet** (`scripts/plant.py`, contacts per clip in `clips.py` `steps()`): a planted foot is a footprint; in Walking, Running
  and Sprint it runs back at exactly stride / clip length (`STRIDE`, equal to the rows). Between contacts the donor's swing stays.
  Measure with `scripts/feet.py`; compare smoothness with `work/fix2/smooth.py`.
- **Corpse** (`scripts/corpse.py`): body, arms, legs and the flat cutlass are laid on the floor; Death runs into it from frame 37.
- **Paint** (`scripts/mend.py`, `tune.json`): nicks in both boot cuffs and pale slivers on the boots mended; sash 14 to 18 % darker.
  The ramp range is fixed in `tune.json` (`dye.range`), or a darker sash would also change the headscarf.
- **LOD2 and LOD3** (`scripts/build_far.py`, `posed.py`): one triangle budget per garment, bending cloth reduced over poses
  of all clips, nothing left under the sash that could poke through. LOD1 was sound and is built as before.
  Triangles 11,933 / 5,964 / 2,368 / 1,306 (LOD2 and LOD3 had 2,086 and 1,105). See-through rays LOD2 5,516 -> 4,659, LOD3 10,296 -> 6,233.
  Lesson: "hidden under the sash" by height alone also deleted the sleeve ends, which hang at that height in the rest pose; the hole check found it, the pictures did not.

## Reduced: installed 2026-12-23, both GLBs, no `actors.yml` change

Pirate 11,933 / 4,898 / 1,358 / 727 triangles (shadows 2,799 / 2,399 / 1,358 / 727), cutlass 712 / 272 / 124 / 52. Source sha256: pirate `a2be8ec9ba2e`, cutlass `378c87a6356c`.
Backup `work/before_install_4/` (verified), back with `scripts/reduce/install.sh back`. `final.sh` brings the heavier mesh back: run `scripts/reduce/rebuild.sh` after it (never run in full so far). Details: `README.md`, "Reduction".
The counts further up are those of before the reduction.

## Scripts

`scripts/final.sh` = everything, `final.sh maps` = without the clips, `clips.py Death Hit` = only these clips, `far.sh` = far LODs.
Blender runs through `scripts/shim/blender` (OpenGL; Vulkan is broken on this PC until the reboot).
`froz.py <glb> <clip> <second> <tag> <lods> <turns>` films one frozen frame per LOD in the game; `ingame.py` has `--turn`, `--dead`, `--prev` (model of before the repair) and HUD off.
`work/donor_clips.json` (not in git) says which source clip plays which role; `clips.py` needs it.

## Open

- Corpse on rising ground: the hook and the underside of that arm sink into the slope (seen on the beach of `out02.odm`, any tier on the same spot).
  The body used to float about 40 mm and cleared it. The game lays bodies level.
- `final.sh` was edited for the OpenGL shim but not run end to end since; its steps (`build.sh`, LOD builder, `far.sh`) were each run.
- LOD3: the collar's fold is flat (as before).
- Death: the left heel drags 23 mm while the leg drops (frames 38 to 42).
- Attack, frame 40: a small piece of trouser shows at the edge of the long sash end (as before).
- Death: trousers cut into the sash's lower edge at the bent hip, on LOD0 to LOD2 (as before). In Dead the sash end stands off the thigh (as before).
- Walking: the right knee turns faster at push-off than in the donor clip (69 against 38 mm per frame squared; the donor's left knee has 54).
- Inner side of the boot shafts: faint patches where the pale slivers were.

Pictures and gate output: `review/fix2/`.

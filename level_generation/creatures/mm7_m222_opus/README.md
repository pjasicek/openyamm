# mm7_m222: soldier woman (Fighter Chain A/B/C), hand-made rebuild

Contract: `../opus_wave/BRIEF.md`, `../opus_wave/ASTRA_TIPS.md`, `../opus_wave/BATCH2_NOTES.md`, `../opus_wave/BATCH3_NOTES.md`,
`../opus_wave/lead_messages/mm7_m222.md`, `../astra_prompts/mm7/B11_mm7_m222.md`. What to do next: `HANDOFF.md`.

## State (2026-12-25): accepted by the user, reduced, not installed (see HANDOFF)

Shape, rig, nine clips, UVs (`work/frozen`), bake, paint, three tiers, far levels, shadow outlines and the scimitar are finished. **User, 25 Dec: may be installed after the reduction; the lead installs.** Meshy credits 0 of 60.
Everything was built on this PC; do not continue the chain on the bench server (small vertex differences between machines).

Accepted by the lead: in Death the shoulder plate cuts the sleeve on four frames (frames 23 to 26, at most 21 cuts, limit 16).

## Commands

`V=../claude_shared/gltf_venv/bin/python`. No step needs Blender except see-through and the look check at the end of `final.sh`.

1. Shape: `$V scripts/low.py` (game mesh of skin and clothes) after a change in `dress.py`, `gear.py`, `headgear.py`, `body.py` or `sculpt.py`. `sword.py` is the scimitar, `grip.py` the fist round it (only
   when hand or grip change).
2. **`bash scripts/clips.sh`** (about 2 min): rig, donor clips, legs, arms with the scimitar, death, everything that hangs -> `work/clips.npz`.
3. `bash scripts/gates.sh [clips]`: real-mesh gate of every clip and frame. `$V scripts/look.py [yaw pitch]`: head turn. `$V scripts/knees.py work/clips.npz`: knees over the feet.
   `$V scripts/trace.py`: attack against the victim, writes `review/a_blow.png`; `blow_film.py`: the same at game speed.
4. `$V scripts/stop_a2.py [head,turn,arm,grip]`: the pictures `review/a2_*.png`. Brows, lips and irises in them are marks of `clay_paint.py` for the picture, not geometry.
5. **`bash scripts/final.sh`** (about 5 min): all of it on one state, plus the clay GLB, both gait gates, `check_glb.py`, pictures `review/a_*.png`, see-through and look check. `final.sh keep` leaves the clips as they are.
   Logs in `work/logs/`.
6. Attack: `$V scripts/attack.py [keys.json]` from `scripts/attack_keys.json`, then `hang.py attack` twice (`clips.sh` does all of it). `$V scripts/attack_strip.py`: old against new, strips and film `review/attack2_*`.
   Speeds and order: `../opus_wave/attack_review/energy.py mm7_m222_opus mm7_m222.glb mm7_m222_sword_opus.glb R 0.77`. `tune_attack.py` belongs to the rejected first attack.

After a change of the mesh everything from here on has to be done again, the paintings included:

7. `bash scripts/uv.sh`, then `$V scripts/freeze.py now` -> `work/frozen`, `work/uv`.
8. `bash scripts/paint.sh views` (raster, bake, renders), `bash scripts/codex_repaint.sh <set ...>` (brief `references_repaint/CODEX_BRIEF.md`), `bash scripts/paint.sh project`.

After a change of colour only: `PAINT_ONLY=1 bash scripts/after_pause.sh` does steps 9 to 12, sheets, checksums, `INSTALL.md` and `proposed_rows.yml`. Single steps (`scripts/tune.json`: target colour, contrast, relief, tiers):

9. `$V scripts/compose.py Body` and `Head` (rules for mail, hip plates, helmet with its gold studs, belt, wraps, ankle band, neck and hair lining in `rules.py`, numbers in `tune.json`; before it once `hem.py work/frozen`, see HANDOFF.md) -> `work/maps`, `$V scripts/export.py` -> `work/lod0_base.glb`.
10. `bash scripts/lods.sh [LOD1 LOD2 LOD3 S0 S1 S2 S3]` -> `export/mm7_m222.glb`; the named levels are reduced again, the others only get the new colours. It ends with the two old clip names for published mods (`Walk2` plays `Walking`, `Jog` plays `Running`). `sword_glb.py` (Python of `lod_repair_claude/venv`, `PYTHONPATH=scripts`) -> `export/mm7_m222_sword_opus.glb`. `LODOUT=<file>` and `SWORDOUT=<file>` write elsewhere.
11. `bash scripts/candidate.sh` -> `work/cand` (cooked candidate and its own `actors.yml`; reads `assets_dev`, never writes there).
12. `bash scripts/final_gates.sh`; `bash scripts/stop_b_game.sh <run>` (game with the candidate mounted), `stop_b_sheets.py <run>`, `gv.py all` (pictures without the game) -> `review/stop_b/`. `switch_film.py <folder> mm7_m222 --mount=work/cand/cooked`: neighbouring levels at the switch distances.

Donor names are kept out of tracked files: `work/donor_clips.json`.

## Levels (reduced on 2026-12-25)

| triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---|---|---|
| body | 11,887 | 3,399 (was 4,900) | 1,349 (2,050) | 789 (1,260) |
| shadow | 1,199 (1,500) | 999 (1,149) | 600 (779) | 350 (460) |
| sword | 712 | 210 (322) | 148 (276) | 94 (174) |

A plain rebuild gives these levels (tried from an empty folder, the same faces). In `scripts/lods.py`:

- Budgets in `LV`, LOD3 750 plus 40 faces of `lip()`. Env `LODSET` tries others.
- `weights()`: helmet, brim, chin and leg bands hold their shape longer. Without that the helmet gets corners and a dark line opens under the brim.
- `fitted()` with `fit.py` moves each part of LOD1 to LOD3 back onto LOD0's surface; `lift()` raises the leg bands a little.
- `lip()`, LOD3 only: a hidden strip runs on from every open rim of the mail and from the waist of the trousers. Without it the sky shows over the sash.
- `sword.py` builds the far hilts (`hilt_far`) as shapes of their own, not as a collapse.

LOD0 stays: only 3.7 % could go. Tests and films are in `scripts/reduce/`; `sky.py` counts what the player really sees through, `see_through.py` and `holes.py` also count inside faces.

## How it is built

- Body: MakeHuman base (CC0) shaped by `body.py`, `face.py`, `sculpt.py`; clothes are shells of the skin, steel and leather are lathed or laid on by rays.
- Own joints: `B_Tasset_L/R` (hinged at the belt), `B_Hair`, `B_Scabbard`, `B_Plate`, `Sword` (under `B_R_Hand`; free in Death, where the scimitar drops out of the hand).
- Tassets: stiff plates that fall like pendulums, lifted by the thigh, 6 mm clear of it (`hang.py`). Shoulder plate: per frame the least turn that keeps it on the sleeve and off hair, face and the room
  the head needs at the look limits; `clips.sh` runs `hang.py` twice because the plate has to see the hair as it swings.
- Attack (`attack.py`, 1.60 s, second version): the body is keyed first (step, hips, chest: `body` in the keys), the arms ride on the chest. Arms wide, both up over the helmet, back arched 15 degrees, right knee
  up; the right foot lands at .67, hips fastest at .63 to .67, chest .70, upper arm .73, forearm and blade .77, which is the hit. Then on down past the knee to her left, trunk 61 degrees, and up again.
  The left hand takes the POMMEL behind the basket (closed from .57 to .82) and lets go in the bow. The blade never stops at the top. The path of the arms over the helmet was searched by numbers (clearance, wrists, stretch).
  Three overhead cuts of the animation library were tried as donors; the best one gave order and measures, but none has the step and the knee, so the body is ours.
- Shoulder plate in the attack (`hang.plate_over`): it hangs on its strap and may turn freely and slide up to 3 cm, because beside a raised arm there is no room for it as it lies; it also leaves room for the turned head.
- Limits of the attack that differ in `gate.py`: left hand and fingers may touch the sword, mail of the armpits to 2.9 (others 2.5), sword hand 45 degrees a frame (others 35).
- Openings (sleeves, cuffs, greaves top and bottom, belt, helmet, plate underside) are closed inwards, because the game draws front faces only.

- Far levels: the inner side of the sash is left out and the belly under it sunk by 12 mm, or skin and dark lining break through the coarse cloth. The far hilts of the scimitar are built (`sword.hilt_far`), not reduced: reduction left pommel and guard tips floating.

## For the lead: regression case

| | |
|---|---|
| Nodes | root `SoldierRoot`, body `Soldier`, attach joint `Sword`; the clay GLB also shows `SwordPreview` |
| Files | `export/mm7_m222.glb`, `export/mm7_m222_sword_opus.glb` (new name, the old sword file stays) |
| Clips | Standing 3.00 s, Walking .74, Running .62, Sprint .56, Attack 1.60, Hit .80, Fidget 3.20, Death 1.60, Dead 1.00 |
| Strides (metres in the GLB) | Walking 1.619, Running 2.999, Sprint 3.700 |
| Blow | .77 s, frame 23 (native attack applies at .625 s: ratio 1.23) |
| Look limits | yaw 45, pitch up 25, down 10 (`min_pitch_degrees` -10); in the attack some corners touch for a frame or two while both arms are up (plate, forearm), none with the head straight ahead |
| Rows that change in `actors.yml` | clip names (`Walk2` -> Walking, `Jog` -> Running), strides, attack impact .77, sword file; the scale stays 96.0 (see `proposed_rows.yml`) |

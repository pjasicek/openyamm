# mm6_ogr (MM6 ogre): hand-off, 28 December 2026

**State: paused by the user during the reading phase. Nothing is built: no script, mesh, rig, clip or measurement exists.** The pause is not a rejection; the task (`../opus_wave/lead_messages/mm6_ogr.md`) stays as written. Next stop: STOP A.

## On disk

- `review/` only, all made by the lead: `lead_native/` (enlarged sprites, `raw/` = cut-out stand frames, 345 x 322, five views, palettes 783/784/785), `lead_old/{front,quarter,side}/` (Attack and Walking of the installed model), `ingame/before*`. I changed nothing there.
- This file is the only thing I wrote. No job was started, no process is running, no Codex picture, no Meshy credit, no git write.
- `lead_old/*/cell*.png` are leftovers of the lead's film script, not mine.
- 83 GB free on /home when I looked.

## Read

- Whole: `LEADI_NOTES.md`, the task, `waves/RULES.md`, `BRIEF.md`, `ASTRA_TIPS.md`, the brief D02, `ASTRA_FIXES.md`, `BATCH2/3/4/6/7_NOTES.md`, `CLAUDE_TOUCHUP.md`, `motion_trace/README.md`, `HEAD_BOB.md`, `REVIEW_PANEL.md`, `lead_messages/ALL_dark_paint.md`, `../PAINT_OVER_TEXTURING.md`. Lead G's and H's notes with long lines cut.
- In part: `BATCH5_NOTES.md` (a few lines around "Order of authority" missed), `DONORS.md` (down to lomm/SOLDIER), `mm8_m440.md` (first 28,000 characters), `mm8_m440_astra/CLAUDE_FIXES.md` (F1 to F19, F33, F48 to F52, F65 to F68, traps, kept, F85 to F88).
- Not yet: `../ANIM_LIBRARY.md`, donor notes `lomm/ORC.yml` and others, `../astra_prompts/ORCHESTRATOR.md`, `../CLAUDE_ASTRA_BLENDER_ROUTE.md`, any script of another project (only listed).
- Pictures opened: stand, head, attack, tiers, fidget, hit, death, walk_side; installed Attack at three-quarter; in-game `before/01-close.png`. Not opened: walk_front, walk_quarter, the front and side films, the fight pictures, the HD masters (`../mm6_ogr_claude/references_hd`, `references_head`).

## Seen on the pictures (by eye, not measured)

- **Trunk is a V over a narrow waist**, long legs, thick knees, calves bound from below the knee to the ankle; feet long and flat, long heel claw that curls up.
- **Side:** head carried forward, back of the head flat, neck thick and slanting; shoulder flange stands up behind the neck; belt drops towards the front; hide flap hangs behind, thigh bare at the side.
- **Straps:** from each shoulder plate down to the medallion, from there down to both flanks (an X behind the disc). Behind only one level strap between the shoulder plates.
- **Upper-arm plate** covers the outside only, an orange strap closes it inside. **Forearm guard** covers the outside, open inside, rim at the elbow, three spikes in one row.
- **Sword:** cutting edge is the convex lower side in the stand; step on the back near the end, notch in the edge; long slot and bone knob at the hilt; guard with two knobs, orange grip, dark pommel.
- **Tier colour only on the two horns and the forearm spikes:** A black-brown, B blue, C red.
- **Sprite attack:** a sword hanging, b to d raised out to his right with elbow bent and the left hand before the belly, e body turned with the sword low in front of the groin, f end, left arm out. Feet stay planted.
- **Hit:** leans back, right foot lifts with toes up, left arm out. The user's kept clip is the crouch recoil; that wins.
- **Death:** a to c stagger with arms opening, d to e on knees and hands with the sword flat before him, f to g face down over the sword.
- **Fidget:** sword raised level before the chest, left hand opens and closes at the belly.
- **Installed attack (three-quarter film):** the arm goes up and over, trunk bends low, but the first cells and the last row hardly move. In the game the installed ogre reads well at 5 m: outline, medallion and shoulder plates are its strong side; skin is flat grey, horns dark in all tiers.

## Ideas, untested

- **Donors for the attack:** lomm/ORC first (its note names mm6_ogr as a candidate: WAttack1, WAttack3, Wince2, Die1, Walk), then lomm/BANDIT (overhead chop, diagonal cuts), MM9 one-handed heavy fighters (only sheets: `../../anim_library/rigs/sheets/mm9_*.png`). Keep the installed Jog, Sprint, Running, Hit and Fidget as the base: the user chose them.
- **Body:** MPFB base pushed to the sprite, as in `../mm6_natm_opus/scripts/` (`dump_body`, `sculpt`, `skel`, `rig_mesh`, `low`, `sim`, `export`) and `../mm8_m520_opus/scripts/` (cyclops: `headform`, `handform`, `toes`, `limbtable`); steel and bake chain from `../mm8_m456_opus/scripts/`; dress cut on the dense skin and front/back/width curves from `../mm8_m440_astra/scripts/claude/` (`body.py` `outline()`, `gear.py`). Copy into `scripts/`, change paths and wrapper to `wave_heavy.sh i`, never run them there.
- Straps, belt and plates take the weights of the skin below; a rigid plate has one weight set, and the skin under it follows the same bone (m440 F87).

## Next step

1. Read what is listed under "Not yet", open the pictures that are missing.
2. Limb table of the sprite first (front and side, 16 to 20 places, heights of elbow, wrist, fingertips, knee, ankle) from `review/lead_native/raw/`; installed scale: 1.721017 m standing height, binding scale 115.279.
3. Numbers of the installed attack, light, no wrapper needed, writes nothing:
   `cd /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave && ../claude_shared/gltf_venv/bin/python leadi_energy.py old=/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm6/models/mm6_ogr.glb`
4. Then body, gear, sword, rig, donor auditions, clips, gates, STOP A as in `LEADI_NOTES.md`.

## Lessons for the other ogres

None yet: nothing was built. This section is due at STOP A (skin, muscles, neck, hands, belt, script names).

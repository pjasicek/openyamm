# mm7_m302: hand-off, Claude round, final candidate (27 December 2026)

**Finished; waits for the lead's gates and installation.** All 12 points of `review/final/merged_1.md` are done; far levels, shadows and far clubs are built. Nothing is installed, staged or committed.

- Candidate: `ready/` with `INSTALL.md`, `sha256.txt`, rows for both row sets and the patch. New strides: walk 1.0354 m, run 1.6052 m.
- Boards: `review/claude/final/` (`body_five.jpg`, `head_eight.jpg`, `face_close.jpg`, `attack_every_key.jpg`, two films, `high_findings.jpg`, `levels.jpg`, `game_day.jpg`, `game_dungeon.jpg`, `game_lod2.jpg`). Faults and repairs: `CLAUDE_FIXES.md` F54 to F62.
- Gates: `work/claude/gates_p/` (near: `check_*.txt`, `see.txt`, `gait.txt`, `sway.txt`, `scan.txt`, `turned.txt`, `arm_in_hair.txt`, `forearm.txt`, `texture_quality.txt`; all levels: `check_glb.txt`, `far.txt`, `same.txt`).
- Rollback: `work/tmp/stopb2_state/` (the reviewed candidate), `work/tmp/posture_state/` (after the posture change).

## Build

1. `OLDRIG=1 python3 -B scripts/claude/mesh.py`, then `tex/topo.py work/tmp/posture_state/frozen` (carries the new triangles into the frozen mesh, UVs stay), `tex/retouch.py`.
2. Paint only if it changed: `tex/compose.py`, `tex/ramps.py`; then always `tex/thumb_paint.py` and `tex/seat_blend.py`. Both read copies of the maps in `work/tex/thumb_src` and `work/tex/seat_src`: after a new `compose.py` run put fresh copies there first.
3. `scripts/claude/build_final.sh`: clips, far meshes (`far/far_mesh.py`), their paint (`far/far_bake.py`), lining (`far/far_line.py`), GLBs. `KEEPCLIPS=1` skips the clips.
4. `tex/cand.sh` (files into `ready/`), `tex/gates_p.sh`, `far/far_gate.py`, `tex/game.py`; heavy ones through `lane_e.sh local`.

## Remaining flaws

- Seat: a fine crease between seat and thighs from very close.
- R1-6 planted trouser leg tapers early in profile; R1-7 sleeve cap and bracers slightly slimmer than the sprite; R1-9 lower lip reads as a pink oval. R1-8 (wrist through the bracer rim) no longer shows.
- R2-7 beard follows through little in Hit. R2-8 a small green slash of sleeve through the fur at Attack .40.
- R3-4 stepped sideburn; R3-6 mirrored grain on the end of the club.
- Hand in the beard in Fidget 21 mm deep before the final round, 13.5 mm now; closed in the hair on purpose.
- `scan.py` warns of fast arm spin in the blow and at the start of Death (.07 s, both arms thrown up).
- Fleece slightly cloudy at one metre; head atlas about 500 px/m median.
- LOD3 is ragged when it is enlarged; at its own size (about 40 pixels) it matches LOD2.

# Earlier: hand-off of Codex round 6

**STOP D. Await instructions.** Lead E accepted STOP C including the rows and live combat tests. Review 5 changed the beard shape, skin weights and paint, and the relief and colour range of the knit. The club, rows, patch, UVs, all eight clips, skeleton, face and other geometry are unchanged. See review/stop_b/compare_d.txt, distance_contacts.txt and seal.txt. The new package is in ready/. Nothing has been installed, staged or committed. The private game copy has been removed. Keep all writes inside this character's folder.

Before starting I checked that work/ready_stop_c is an independent, byte-identical copy of the accepted package. Preserve it for rollback and as the reference for transfer.py and compare_d.py. Its body SHA-256 is `36172dab6fdccb890a2502cd5737b28634bf0caf9c2610581454cbe292dd046b`.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/work/ready_stop_c

## Start here on resumption

Read the new user message and the root AGENTS.md and docs/agents/ASSET_GENERATION.md. The initial reading list is in lead_briefs/s1.md. In order, read CLAUDE_ASTRA_BLENDER_ROUTE, opus_wave BRIEF and ASTRA_TIPS, batch notes 2–4, REDUCTION_BATCH4 and motion_trace/README, ANIM_LIBRARY and DONORS, BATCH5_NOTES including the end, astra_prompts/mm7/B04_mm7_m302 and opus_wave/lead_messages/mm7_m302 through the latest review. Read lead_briefs/s2.md, s3.md, s4.md, s5.md and s6.md for the follow-ups. Open the enlarged bitmaps and the reference pictures listed in BATCH5_NOTES at full size. The raw bitmaps decide discrepancies with the masters.

The README records the decisions, timing, donors and rebuild commands. STOP_B has the point-by-point reply, the measurements, their logs and absolute paths to the review pictures. STOP_A and STOP_A2 are historical records. The clay directory now shows the refreshed bind and sculpt views along with the historical checks. The first two revision plates preserve the A2 comparisons.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/README.md

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/STOP_B.md

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/mm7_m302.glb

Body SHA-256 `c6da32bea9ed58f55aef1344a7138283233fba0f2b3c6396677aa0f4c30b6936`

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/mm7_m302_club.glb

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/mm7.rows.yml

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/rise_of_baa.rows.yml

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/actors_rows.patch

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/sha256.txt

## If the lead requests revisions

- Preserve work/ready_stop_c/, scripts/settled.json, work/tmp/head_bake.npz, work/tmp/body_bake.npz, work/frozen/, work/hands.npz, work/a2.png, work/clay.glb, work/donors.json, references_repaint/ and textures/. The bind geometry is tied to the frozen chart corners. The old stop_a.sh command overwrites the painted export with clay. Follow the README rebuild section only if requested. Use Round 6 for the current model. Round 5 gives the optional combat tests. Every heavy job enters lane E. Use the private scripts in this project. Donor names stay under work/.
- Use side.jpg beside sa2, the brown, white and black five-view heads, beard_motion.jpg and beard_follow.jpg. The beard has a fuller bend over the trim and a thin uneven end. Check drape.txt for the nearest cloth and spaceD.txt for the projected gap. finish.py corrects the taper at LOD1 and lets the beard clear the coarser lapels at LOD2–3. The cap and sleeves share knit ribs. Check cream, white, dark blue and dark grey at LOD0 and LOD1 in the game. Keep work/frozen intact and avoid move.py, which solves the accepted clips again.
- Keep the 85-joint rig, the hand fit and Sword transform. The thumb bends in two planes and lies against the index finger. Inspect game_melee frames 4–8 and the 16 views in grip.jpg after any change. The Attack contact key is 20 at .667 s. Recheck sections.txt for both sleeves, angles.txt for rotation either side of the twist, arm_Attack.txt for bend and the wrist films around release. The narrowest interpolated section is 91.54%. Inspect all Death waist frames after a change to the hips, and Hit through the last key at .625 s.
- Preserve the proposed ±30° yaw and ±15° pitch in **both** row sets. The old ±45°/25° comparison fails. Test every living corner again if motion or skin changes. A downward look bends the beard sharply below the mouth. Inspect Fidget through key 55 and Hit with the arms up.
- LOD3 has one repeatable see-through ray in 21,436,096 at Attack k9, .300 s, 300° azimuth and −25° elevation. Inspect ray.txt, forearm.jpg and work/film/sleeve/. A dark V persists by the cuff on both LOD2 and LOD3 and the elbow is angular under magnification. The bright scalp patch is gone. I saw no open seam. The other three levels scored zero. Review at the three switch sizes as well as close up.
- Recheck the two 1K texture sets and nine palette ramps together, including the white shirt and beard, dark hair and the contrast on the head against mm7_m406. Rerun affected gates and look at the new films and stills at full size. The saved paint studies and prompts are sufficient to rebake. There were no Meshy charges.
- Keep the order from the descriptor and frame tables. MM7 322–325 use ACT 303, 304, 305 and 58. Their Rise of Baa counterparts are 14173–14176. See game_rows.jpg and rows.txt. The ACT 58 reference is green and brown on 325. Check 72/72 ramp assignments with seal.py.
- The B2 PlayActorClip films are historical. The STOP C game_strike plate, strike.txt and stationary.txt show live AI combat. Private 322 switched from Wimp to Normal via file replacement, 14173 used stock Normal AI under standard:rise_of_baa. Both attacks dealt damage in the step crossing .667 s. The party moved closer after attack selection for the pictures. Xeen remains a binding check. Reuse work/film/. After the game exits remove the private copy. Never edit asset hard links in place.
- After the last private run, scripts/seal.py compares the exported, proposed and cook-input body and checks masks, ramps and the separate club. Verify all five hashes from ready/ and run git apply --check on the combined patch. Stop for review unless new instructions authorize further work.

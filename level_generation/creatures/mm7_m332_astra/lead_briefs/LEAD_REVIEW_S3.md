# A07 lead review 3 · stage 4

Stage 3 accepted after inspecting S3_nine, faces, motion, pairs, gear, UV, lineup and source sheets.
Keep the calm brow, tapered ears, continuous skin, swept strands, silhouette, leather and brass. Motion holds up,
including both armpits and the ponytail on landing. Keep these UVs and the exact Stage 2B pose paths.
No more paid requests. Complete stage 4 in BRIEF.md only, then stop. Lead installs and does in-game review.

1. In S3_gear the green hose, and in S3_pairs the red hose, read almost entirely smooth even at close range.
   Check the grain after the final downsample and ramps. Keep the clean shape but let some of the fine matte
   cloth and diagonal tension folds survive at conversational distance. A modest local lift of existing detail,
   no noise blanket, mottling or denim features. Compare against S3 at 1:1, hold mean luma within 3%.
   Keep the finished face, ear rims, hands, dagger, waistcoat stitching and hair intact. Use S2B in-game
   targets as before. Update the editable master as needed.
2. Follow the established shared humanoid runtime chain. Export export/mm7_m332.glb, one Elf, both sets,
   all nine variants throughout. Check reimport parity, winding, bind, weights, animation times, Standing
   look extremes, 647 samples, floor, gait --candidate with strides 1.224/2.184 in Standard and MAW.
   Include the editable master and portable review model(s) and paths for rerun.
3. Build colour and shadow levels from LOD0 near 4500/1900/1000 tris. Compare posed at 450/180/72 px.
   Prioritize the face and ear silhouette, tie, fingers, laces, sheath and feet. Show a turnaround and lineup.
   Measure means of the far maps by region vs LOD0, keep within 3%. Check Dead contacts and lifted shoulders.
4. Use the existing viewer and tools/run_creature_review.py or corresponding project workflow and
   claude_shared/check_viewer.mjs for 9 x 7 combinations. Inspect real playback at normal and slow speed
   including a gaze or turn view and difficult poses. Close helpers on all exits. Document what actually
   played and any limitations. Keep representative review sheets and report in review/STAGE4_REPORT.md.
5. Keep everything inside this project, no installs, git operations or changes to shared scripts. Keep
   receipts and project lease intact. Heavy jobs through tools/heavy.sh, Blender 16, four threads.
   Leave the candidate, paths, reproducible steps and review evidence ready for the lead.

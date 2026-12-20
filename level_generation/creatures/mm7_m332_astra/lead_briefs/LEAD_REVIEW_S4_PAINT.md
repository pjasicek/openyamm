# A07 · Stage 5 · Repair the wax and clay finish

The user found the installed m332 waxy. I agree, most obviously the uniform cheeks, throat, shoulders and
solid grey hair in review/ingame/head.png, gaze.png, fight.png and before_after.png. The user agreed to the
offline texture revision I discussed with the m322 and m342 Codex sessions. Do it now in this one project only.
No paid jobs, no game run or install. I own the lease, game evaluation, state file and README. Leave those to me.
The installed Stage 4 source (798f5f4d9002fbe8e897c46d88f7f371c4e48303623f61c357ba6426cff4df06) and scripts
are backed up in work/before_s5/. Keep stage4.blend, textures/final/, export/mm7_m332.glb and prior review intact.
Build export/mm7_m332_s5.glb with replayable scripts, offline using our saved HD and 4K returns.
Keep every mesh, UV, rig, clip, LOD, shadow, binding, mask and all nine colour ramps exactly. Prove non-image
buffer equality. Only texture content and material properties required for the revised highlights may change.

Read the Stage 5 repair reports, code and before/after sheets in ../mm7_m322_astra (especially scripts/complexion.py)
and ../mm7_m342_astra. Look at ../mm7_m352_astra for the man. Check the actual installed elf shots. Adapt the
following advice from their sessions. Aim for a visible improvement at gameplay sizes as well as close.
1. Mix in the well-aligned skin colour variations from the original paint. Keep the calm features, eyes and
   level brow. Restore warm cheeks, nose, ears, knuckles, elbows and subtle cooler recesses. Break up flat neck,
   chest and arm skin with natural clavicles and tendons and contact around clothing. Exclude displaced details,
   false bands, unwanted furrow, beard, hair, straps or hardware. One continuous neck during the additive look.
2. Use a rest Cycles occlusion bake and cavity plus curvature, m342 used 70 and 9 mm, 50% and 35% skin mixes.
   Use judgment, retain the established daylight values. Model nose, eyelids, lips, mouth corners, jaw, collarbones,
   neck sides, armholes and fingers. Do not just sharpen, darken or add noise. Give the skin fine filtered relief
   using the good parts of the return plus fine pores. Avoid freckles, dirt and seams. I measured mean normal XY
   deviation 0.6 body and 1.2 head vs 1.8 and 2.5 on revised m342. Check covered patches as well. Numbers alone
   won't pass. The body probe also catches leather. Give skin true material variation. Our export currently
   has openyamm_specular=0. Use restrained local specular and roughness as on m322, with a proper red specular
   mask and runtime flag, keep metal zero and clothing matte. Check shader conventions. Avoid broad plastic glare.
3. Group hair into locks from front, side and rear masters, with fine strands, root contact and soft tapered
   temple. Exclude grazing and silhouette samples. Keep grey and white legible and avoid bright scalp streaks.
   Carry along the ponytail. Preserve aged leather grain, edge wear, stitching, brass and subtle woven hose.
   Keep the hose clean of denim, no bright speckling. Adjust shading before the ramps. Inspect all nine.
4. Propagate the changes to the complete LOD chain without changing the actual level geometry or mask data.
   Keep matching area means within 3% across levels. Compare closely with S4 and show a small number of useful
   sheets in review/s5 including a matched face/body, neck, hair, hands, dyed looks and the distance levels.
   Supply the editable work/stage5.blend, portable viewer in review/s5/viewer, run the shared checker for the
   280 switches, check winding and report checks, tradeoffs and exact replay in review/STAGE5_REPORT.md.
   Reuse existing code and validated motions. No need to recalculate the rig. All work under this project,
   no shared edits, no git, use heavy.sh as before, ensure helpers close on exit. Stop for my game review.

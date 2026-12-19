# Round 6b: runtime export of the accepted motion

I accept all clips of round 6a as they are (Walking, Jog, Running, Attack, Cast, Hit, Death, Dead; Standing and Fidget unchanged). No more
motion changes unless a gate below fails; then the smallest one, and tell me.

1. New `export/mm6_pmn2_astra.glb`: the installed stage 5 file with only the animations replaced. Prove that meshes, LODs, shadows,
   UVs, weights, bind, materials, ramps and images are byte-identical to the installed source
   (`assets_source/worlds/mm6/models/mm6_pmn2.glb`, read only). If the new poses need changed bind or weights, stop and say so. Staff file
   unchanged.
2. Gates on the exported file: re-import at half frames against `motion.blend`; contacts; floor (MM6 and Xeen rows); gait gate in
   Standard and MAW; loops; clip lengths against the regression cases (±0.01 s); staff head within 150 world units; head-look
   samples (yaw ±60°, pitch ±35°) over the new Walking, Jog, Attack, Cast, Hit. Look at LOD1–LOD3 and the shadow meshes in the
   extreme poses (Attack 0.45 and 0.89 s, Cast 0.50 and 0.80 s, Hit 0.20 s, Death 0.50 s and Dead): no torn mantle, armpit or skirt.
3. Viewer rebuilt. `review/STAGE6B_REPORT.md`, short, with the exact binding values: strides, impacts for attack_melee,
   attack_ranged and cast. `review/s6b/lods.png` with the extreme poses. Update `NOTES.md` (clip sources and how to rebuild).

No install, no Meshy, write only in this project folder. Then stop.

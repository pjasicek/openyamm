# A06 · stage 7 · two local corrections after user review

The user approved smoothing both jaw-to-hair transitions and balancing facial shading while retaining
natural skin variation. Work only on this project offline, as before. No paid jobs. I backed up the
installed source, maps, scripts, blend and bindings in work/original_s6/. Keep prior reviews and backups.
The user screenshot and my read-only inspection are in work/check7/ (look at the PNGs first).

1. Model both junctions. At 40° the face forms a sharp skin-coloured ledge between earlobe
   and hair. See ear_geometry.png, ear_turns.png. In work/motion.npz's v, 801 joins Ear/Face/Hair,
   942 is a step in the nape, 1202 is the corner below, and likewise on the mirrored side. Ease this
   area into a natural rounded jaw and continuous hairline behind both ears. The ledge needs to visibly
   disappear in the render. Use compact local mesh edits with corresponding normals. Check the actual
   paint boundary too, including the blond/white variants. Keep ear tips, chin, front likeness and
   neck continuity. Ensure both sides match at rest and at the live ±45 yaw and ±25 pitch limits. No
   hair gap, sharp tab, crease, inverted faces, neck stretching or new intersections. Carry the change
   to colour and matching shadow levels where applicable.
2. Balance the baked-in lighting. The actual eye, lip, cheek and jaw landmarks are already symmetric.
   Flat face_symmetry.png shows that viewer left is too dark at brow, eye socket, nose and lip corner.
   The 0° orthographic flat sample (2.65 px/mm) gave mean luma differences 23 brow, 10 eye, 36 nose,
   15 upper lip, <1 cheek/jaw. Reduce the broad differences substantially without making a cloned
   face. Preserve grain and subtle local variation, lids, irises, nostrils, expression, natural
   local shadows, the stage 6 lip fix, skin warmth and crisp lips. Avoid any new line down the middle.
3. Keep changes local and reproducible. Preserve all original rigging, weights, actions, binding
   contract, scale, staff, UVs and nine ramps. Preserve topology if feasible. Update the packed blend,
   current export, corresponding LOD maps and offline viewer copies. Use the existing tools, heavy
   caps, inherited lease and isolated Blender. Verify geometry, skin and UV integrity, winding, shadow,
   unchanged animations, head turns and LODs. Show matched front flat and mirrored, and ±40°/profile
   behind-ear views, including turned, from actual corrected geometry. Put evidence in review/s7/
   including gate.json with final sha256, brief report and replay in NOTES.md. No game runs or install.
   I handle in-game views, gait, integration, project status, README and validation. Stop after offline work.

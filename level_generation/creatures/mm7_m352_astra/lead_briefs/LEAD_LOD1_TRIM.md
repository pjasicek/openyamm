# LOD1 trim (Claude, 2026-12-19; the user asked to try it)

The installed model is accepted. Only **LOD1** is heavier than it needs to be: 4,626 triangles, the old model had 3,301. Try
**3,500 (3,300-3,600)** for the colour mesh and its shadow mesh. No Meshy job, no install, nothing outside this project.

- Frozen, byte for byte in the decoded data: LOD0, LOD2, LOD3 and their shadows, rig, skin, clips, variants, ramps, every image not
  used by LOD1 alone. Triangle order of size: LOD1 stays above LOD2 in every region.
- Keep in LOD1: the shoe turn and lining triangles that cured the torn ankles, the silhouette of head, beard and hair, the hem tabs,
  the sleeve mouths, elbows, knees and shoulders. Take triangles from flat tunic panels, inner sleeves, the inside of the hem,
  thighs and shins between the joints, the sole, finger undersides, studs and belt relief the normal map already carries.
- LOD1 is drawn from 450 px down to 180 px body height. Judge at 450 px, where the switch from LOD0 happens: no visible pop in
  outline, shading, face or colour. Same gates as before: closed surfaces, 0 inverted parts, 0 ankle crossings in the 611
  samples, region colour means within 3 %, smooth normals over the chest and armpits, garment stretch no worse than LOD1 now.
- If 3,500 cannot pass, stop at the lowest count that does and say what limits it. Do not trade a fault for the number.

Deliver `export/mm7_m352_astra_lod1trim.glb` (**do not write to `export/mm7_m352_astra.glb`**, it is the installed source);
`review/lod1_trim.png`: LOD0, LOD1 now and LOD1 trimmed, side by side at exactly 450, 300 and 180 px (enlarged with nearest), front,
three-quarter, side and back, for `aa`, `bb` and `ca`, plus one frame each of Walking, Jog, Hit and Death at 450 px;
`review/LOD1_TRIM_REPORT.md`, short: triangles per region before and after, the gates, outline change at the switch. Then stop.

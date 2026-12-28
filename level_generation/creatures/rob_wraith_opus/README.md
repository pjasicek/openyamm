# rob_wraith_opus: the three Rise of Baa wraiths on the new wight

Lead F with one Claude worker, 27 and 28 December 2026. Task: `../opus_wave/lead_messages/rob_wraith.md`. One GLB, three material variants
(`rob_wraith_a` Plague Wight, `_b` Fester Wraith, `_c` Tormented Wraith). Body, rig, ten clips and dagger are the installed `mm7_m430.glb` (`../mm7_m430_astra`, read-only here).

New: rope removed and waist closed, bare V cut into the robe, breast, collars (A small, B standing with a wide lower collar, C flat black), crown, eyes, all paint, far levels, shadows.
Paint: 53 Codex pictures (`references_repaint/`), projected on the wight's frozen UVs; the pattern of B is computed. No Meshy.

State: installed 28 December 2026 (model, 46 textures, three rows in `assets_dev/engine/layers/rise_of_baa/actors.yml`), not committed. Way back: `work/before_install/`; the 42 old textures stay in `assets_dev/engine/models/textures` and `assets_cooked/android/engine/models/textures` until the commit. Boards: `review/stop/`. Gates: `review/gates/`. Repairs: `CLAUDE_FIXES.md`. How to go on: `HANDOFF.md`.

## Known

- B: with the head turned fully to the side and up (45 / 25 degrees) while he winds up for the blow, the standing collar goes up to 33 mm into the jaw. Straight ahead it is free.
- Falling (Death, about frame 15): the back of the head goes up to 40 mm into the collars of B and C for one or two frames.
- One shadow for all three (body and hair): the engine takes only opaque shadow meshes, so no part of them can be hidden per wraith. The shadow has no crown and no collar points; B's has the hair where his collar stands.
- Corpse: a few dark specks in the skirt, where its far side comes through the flattened cloth (the clips and the skirt are the wight's).
- B: a small grey smudge on the robe beside the collar, on the side of the dagger hand; the pattern on the sleeves is larger and softer than on the skirt. The white shine is painted, so it does not follow the viewer as on the sprite.
- A and C: at LOD2 and LOD3 a few see-through spots at the hair line on the crown (gate: 700 to 1,200 of 5 million rays); not seen in the pictures.
- All three stand 4 % taller than the old model (1.77 m against 1.70 m at the same scale), like the installed wight.
- LOD2 and LOD3 enlarged: coarse fists, straight end of the hair.

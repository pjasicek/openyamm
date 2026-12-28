# MM7 lich with staff (`mm7_m270`), hand-modelled

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

Lead G's batch. Task: `../opus_wave/lead_messages/mm7_m270.md`, brief `../astra_prompts/mm7/D05_mm7_m270.md`. Commands and open points: `HANDOFF.md`.

| Step | State |
|---|---|
| Detailed mesh, game mesh, rig, clips | done, accepted at STOP A, rear step and catch of the staff added |
| Colours, three tiers, `ready/` | done; mail, face, gold, breastplate and sleeves redone after STOP B |
| Far levels LOD1 to LOD3, shadow copies | done: body 11,932 / 3,397 / 1,348 / 699, shadows 1,167 / 881 / 504 / 335, staff 759 / 388 / 204 / 108 |
| Dark paint of the holes; hood wall, mouth and nose lighter with own UVs | done 28 Dec (`scripts/throat_uv.py`, then `scripts/dark_paint.py`), pictures `review/dark/` |
| Install | by the lead, `ready/INSTALL.md` |

## What makes him recognisable (from the bitmaps)
1. A tall, narrow king; one long line from the crown to the hem.
2. Staff upright in his LEFT hand, its foot on the ground, the crystal at crown height.
3. Large red egg-shaped crystal in an upward crescent, a second crescent open downwards below it, gold foot, dark wood.
4. Broad gold band with small pale pearls, blunt tower prongs, the front one highest, dark cap between them.
5. Narrow old skull, big black sockets, mouth a little open, chin behind the gold neck ring.
6. Mail coif close to the face, long point down the back.
7. Breastplate in three tiers with gold arches; wing-like shoulder plates up and out.
8. Open arm holes with the shoulder bone in them; bare elbow; flared steel cuff; long finger bones.
9. High flared gold belt with a knot.
10. Heavy mail skirt to the ground, narrow at the hip, little train, rounded grey shoes.

## Decisions
- Scale: 1 native pixel = 8.558 mm, 1.703 m with the crown, binding scale 116.9 as installed.
- Bones, skull and shoes are distance-field sculpts (`skull.py`, `bones.py`, `shoes.py`); armour, crown, mail and staff are drawn as surfaces in `parts.py`, the same functions give both meshes. Nothing comes from `mm6_lch`.
- 110 joints. Every bone, plate and cuff is rigid on one joint; only mail, sinew and leg cloth blend.
- The skirt: 12 columns of 4 joints. Each clip's cloth is solved over the legs (`cloth.c`), then the joints are fitted to it with the real skin weights (`mailskirt.py`). A hem of 1.1 m could not span a step and tore; the hem is now 2.0 m as the sprite's stand needs.
- Attack: the sprite's own gesture. Staff swung low before him, the free hand takes the lower end at the hip, both hands lever the crystal up and forward at the victim, he leans back after the release.
- Trunk and falls come from donor clips (roles in `work/donor_clips.json`); staff path, hands and feet are drawn in `clips.py`.
- The skirt's drawn shape is the narrow stand of the bitmap; the solver gets the cloth's wider cut (`skirt_surface(wide=True)`): all of it in steps and in the fall, a tenth where he stands. With the narrow cut alone the run tore the cloth.
- Collar bone and shoulder plate move together (`pose.py`, `clav`), with a third of the drawn swing: a freer collar bone came through the plate at the release.
- The dark lining of the skirt and its closed top are placed by `lining_in.py`: solved so that it stays behind the mail in every frame, the top just under the belt.

- Holes are dark, not black (asked by the user, 28 Dec): `dark_paint.py` is the last step of the paint. Bone brown in sockets, nose and jaw (30 to 50 at the rim of the dark), the linings of skirt, sleeves and hood in the colour of the tier's mail, dark steel under the plates.
  A lining gets lighter towards its rim. The red channel of the orm maps is the strength of the highlights, not occlusion, and stays.
- Order of the paint: `compose.py`, `mail_colour.py`, `paint_panel2.py`, `dark_paint.py` (starts from the saved maps in `work/before_dark/maps`), then `far_paint.sh`.

## Donors (roles) and why
| Role | Used for | Reason |
|---|---|---|
| stride | Walking, hips, trunk, legs | long calm step; the lich king's own walk shuffles and nods |
| run | Jog, hips, trunk, legs | carries a staff, trunk upright |
| sweep | Attack, trunk at 22 % | gather and release of a staff caster; at full strength it turns chest and staff to his side |
| raise | not used | staff stands still for a second, the free arm hangs |
| push | not used | one held pose, the free arm sticks out |
| throw | not used | the staff goes through the skirt and ends pointing down |
| hit, die | Hit, Death trunk | short blow back; thrown on his back as on the bitmap |

## Proposed binding rows
Clips Standing, Walking, Jog, Attack, Hit, Fidget, Death, Dead; `stride_length: 1.23`, `run_stride_length: 1.55`, impact .633 s, `staff_head: {node: Staff, offset: [0, 0.546, 0]}`, staff file `mm7_m270_staff_opus.glb`, scale 116.9 as before. `Walk2` is no longer needed.

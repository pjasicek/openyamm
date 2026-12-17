# Skeleton tiers (T → R, lane M1, 2026-12-12)

| Tier | Monster | Maestro set | Masters | Why its own masters |
|---|---|---|---|---|
| A | Blight Skeleton (799) | `xm1199` | `references_hd/` | no armour: bare cranium, torn blue-grey linen shirt, bloody bandaged forearms, maroon rags |
| B | Bone Knight (800) | `xm1200` | `references_hd/tier_b/` | rusty spiked helmet, rusty cuirass and vambraces, mauve-brown rags, rusty greaves |
| C | Grave Knight (801) | `xm1201` | `references_hd/tier_c/` | full dark rusted iron: helmet, cuirass with chain, iron tassets, knee cops, greaves |

The tiers differ in parts (cloth where B and C have plate, plate where A and B have rags): each tier has its own paint
on the same mesh.

## Base

The installed `mm7_m398.glb` is the `mm7_m398_rework_codex` export (2026-12-03); the rework kept the `mm7_m398_claude`
mesh, head and approved paint and changed only the rig and clips (its BRIEF and README), so the `mm7_m398_claude`
masters are the shape authority.

## Faces (plan: judge)

Head sets: yes, one per tier. The skull has no face to paint, but the base's head texture set covers the helmet too,
which changes per tier (A bare bone cranium, B rusty steel, C dark rusted iron), and the helmet's brass band has no
place on any tier. Head bases `rise_of_baa/work_l1/head_bases/mm7_m398_claude/`.

## Departures from Maestro (shape)

The base's helmet stays as a shape on all tiers (A paints it as the bare cranium, its spike as a bone shard); B's ring
of rim spikes and C's horns are not modelled (C's horn bases painted at the rim at most); the sword and the mace are
not drawn; A's and B's bare bone legs keep the base's boots, painted as rag wrappings (A) and rusty greaves (B).

## Review touch-ups (2026-12-12)

Head fronts registered to the base head's eyes, nose and mouth (`rise_of_baa/scripts/m1_landmarks.py`; Codex drew them low from the body crop). A 8 px and C 7 px (high), now 2 and 0 px; B 5 px, kept.

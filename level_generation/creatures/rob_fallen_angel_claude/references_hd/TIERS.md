# rob_fallen_angel tiers (lane L1, 2026-12-10)

- A: Fallen Angel (656), Maestro `xm1001`, folder `references_hd/`

One monster, one sprite set `xm1001`: one master set. The variant adds a long robe over the legs (a moving cloth part with bones, ORCHESTRATOR.md §5) and replaces the winged helmet with long hair. The base's spread wings keep their outline (Maestro's are folded: the base pose wins). The sword is a prop.

Read from each tier's `standing_views.png` beside the base masters (`rise_of_baa/work_l1/fallen_angel.png`-style sheets, l1_family_sheet.py).

## Gate notes (lane L1, batch 3, 2026-12-10)

- 00: Codex's draft and its one correction stayed off the base pose (fitted IoU 0.81). Per the coordinator it was
  conformed to the base 00 (uniform fit, then `l1_angel_conform.sh`: elastic warp and texture copy), keeping the hair
  and the robe as drawn. Remains: about 1,300 px behind the right arm (x 802-846, y 377-439) are a texture-copy
  placeholder (a slight feather smear).
- 03 and 04 were drawn about 30 px off the base; uniform fit only (raw/prefit/). After it, the wings, arms and torso
  sit on the base outline. The remaining difference is the V change: the robe in place of the kilt and greaves, and
  the hair in place of the helmet crest. Full-outline IoU: 01 0.884, 02 0.874, 03 0.837, 04 0.804; the gate is not
  applicable to the robe and hair.

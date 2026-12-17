# rob_soldier tiers (lane L1, 2026-12-10)

| Tier | Row (MonList) | Maestro set | Outfit | Weapon |
|---|---|---|---|---|
| A | 703 Soldier of Baa (Soldier A) | `xm1205` | grey quilted vest with a blue griffin, blue striped sleeves, blue breeches with an orange stripe, red sash, kettle-hat steel helmet, tall red-brown boots, face open | spear |
| B | 704 Guard of Baa (Soldier B) | `xm1206` | blue doublet with a white griffin and silver buttons, small silver pauldrons, otherwise as A; sallet-like steel helmet | glaive |
| C | 705 Lieutenant of Baa (Soldier C) | `xm1207` | black steel breastplate and backplate, red striped sleeves, red breeches with an orange stripe, brown boots, black visored close helmet | glaive |

**All three differ in outfit (pattern and detail), not only in colour,** so each gets its own master set
(`references_hd/`, `tier_b/`, `tier_c/`) and its own base-colour paint on the same `mm6_gua` mesh: an emblem, a
breastplate and pauldrons are pattern, which a colour ramp cannot make (CLAUDE_CREATURE_TEXTURES.md, "Bake a separate
base colour for a tier only when it differs in pattern or detail"). The region mask still drives small colour
corrections per tier.

What the R route cannot carry (geometry): B's pauldrons and C's visor and different helmet shapes. The masters paint
them onto the base helmet and mail-hood outlines (C's hood becomes dark steel, so the face reads masked). If the pilot
review wants the real helmet shapes, that is a V step (a helmet part per tier), not a master change.

Weapons are props, not in the masters: A a spear, B and C a glaive. The installed `mm6_gua_halberd.glb` (from
`mm6_gua_rebuild_claude/export/`) is the first candidate for B and C (ORCHESTRATOR.md §4.4 step 4).

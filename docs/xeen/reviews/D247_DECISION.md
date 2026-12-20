# D-247: the second delivery's artifacts, text, installer and ground models

Five deciders, the same brief (`D246_D247_BRIEF.md`), one convergence round (`D246_D247_ROUND2.md`). Converged
2026-12-08 except Q8's cloak route, settled by the user's own ruling (below).

## Ruling

- **Q1 School Magic x1.5:** a new shared effect flag family `HalfLearnedSkill<School>` (the nine magic skills; +half the
  learned skill, `addHalfLearnedSkillBonus`, as the "of <School> Magic" enchant and MM7's artifacts), one doctest.
  Solaris Light, Aether Water, Panacea Body, Hexweave Mind, Malice and Marrow Dark. (5/5)
- **Q2:** Malice `weapon_damage` 12 + PoisonWeaponDamage (12 Body per hit); Marrow HP regen -1.0/s, SP regen +1.0/s
  (Ethric's Staff precedent). (5/5)
- **Q3:** the contributor's numbers, values 20,000 (Artifact) / 30,000 (Relic), Unique|NoRandom|NoShop|World:xeen;
  Whisper a Relic with `recovery_reduction_ticks` 20 (Swift); Harmony also Speed +20 and Accuracy +20 from its text
  (4/5; decider 5 kept it bare). AC as the slot's engine base + the rest. Equinox text unchanged.
- **Q4:** Equinox standalone, not in the Seasons set; Q-C1's reward from the Spring Druid. (5/5)
- **Ids:** artifacts 12800 Solaris, 12801 Equinox, 12802 Glamour, 12803 Hexweave, 12804 Kensei, 12805 Monolith, 12806
  Sentinel, 12807 Overlord, 12808 Harmony, 12809 Whisper, 12810 Malice, 12811 Aether, 12812 Panacea, 12813 Marrow.
  Normal items in blocks of ten: gauntlets 12700, small shields 12710, large shields 12720, cloaks 12730, belts 12740,
  rings 12750, amulets 12760, Wakazashi 12770, Nunchakas 12780.
- **Q5 sources.** Quest gives (global quest Lua, no map rebuild, each once): Kensei Kai Wu at Q-C4's hand-in; Equinox
  the Spring Druid at Q-C1's end; Glamour Danulf at Q-C17; Aether Ellinger at M26's last (stage 4) hand-in; Solaris the
  Pharaoh at M30; Panacea Zelda at M15 with the orb (4/5 early); Whisper Shinobu (T2-CLAN) once after q-c4.done and
  m20.started, no class or promotion needed; Malice the `darzog` death hook (M21); Hexweave the `morgana` death hook
  (Q-D14); Marrow the Q-D23 `release` give with the key. Map items at each map's next scheduled rebuild (D-243):
  Harmony XD-22 top-floor chest, Sentinel XD-13 sword-vault chest, Overlord DD-22 chest, Monolith P3 Earth-test chest.
- **Q6 text:** rings Vertigo Copper Band, Rivercity Pearl Ring, Sandcaster Jeweled Ring, Kalindran Royal Signet (the
  table's names, matching the pictures; flavour texts in order); Wanderer's Belt; the stray amulet fragment dropped;
  Wakazashi/Nunchakas spelled as the original game; cloak AC 1/3/5/7/8/9; "Energy Disks" (5/5); "Kai Wu's monastery"
  for "Kai Wu's Pagoda" (3/5). Artifact names are the single word; the description opens with the subtitle and ends
  with "(Effects: ...)".
- **Q7 installer:** `tools/xeen/armour_art.py` / `armour_art.yml` gain an accessories section. Cloaks: the contributor's
  v1/v2/v5 as `v1a`/`v2a`/`v5a`; doll types 2-3 draw v1a, placed top-centre on the contributor's own v3/v4 box (5/5);
  no engine change. Belts v1-v5. Gauntlets, rings, amulets icon only. Shields and weapons in hand at a grip point
  written as Equip X/Y, checked with engine captures. Inventory boxes (x2 px; reconciled per type by majority):
  ring 64x64 (1x1), amulet 88x88 (1x1), gauntlets 90x150 (1x2), belt 150x90 (2x1), cloak 176x90 (3x1, the engine
  cloaks' width), small shield 150x150 (2x2), large shield 206x276 (3x4), Wakazashi 64x258 (1x4), Nunchakas 120x258
  (2x4).
- **Q8 ground models (70):** relief for ladder body armour, shields, belts, amulets; Blender for rings (ring builder),
  Wakazashi (auto_weapon), Nunchakas (two sticks and a chain); Meshy Smart Topology untextured (5 credits) for the 10
  ladder helms and boots, the 7 gauntlets **and the 8 cloaks**: 25 models, 125 credits, cap 160. Three deciders had
  cloaks on relief; two objected citing the user's own route table (GROUND_ITEM_3D_PLAYBOOK.md section 1: cloaks are
  volumetric, "reliefs of these read as paintings on guessed shapes", user review 2026-10-16). A user ruling stands
  over a decider majority, so cloaks take Meshy. The credits fall under the user's U-21 instruction to build what
  the deciders converge on. On 2026-12-08 the user lifted the credit cap altogether ("i want whats best for
  us"): Meshy wherever it gives the better model, with retries instead of compromises.

## Found on the way (not part of D-247)

- The Four Seasons set (Q-C1) can never be completed: each druid takes the previous token, so the party ends with only
  the Raindrop (deciders 2, 4, 5). A separate call for A2/A3.
- Ladder set names "Darkstone Sentinel" and "Veteran's" sit beside the artifact Sentinel and Veteran Wakazashi; kept.

# D-246 and D-247 brief: the contributor's second item delivery (2026-12-08)

Shared evidence for the deciders of D-246 (the normal items' prices, three deciders) and D-247 (artifacts, text,
installer and ground models, five deciders). Each decider answers only its own question set, read-only.

## The user's rulings that bind you

- **U-1** (2026-11-20): Xeen adds no equipment bases; artifacts wear an MM6-MM8 item's skin.
- **U-20** (2026-12-01): reverses U-1 for the contributor's armour ladder (22 material sets; armour, helm, boots; "later
  6 cloaks and 4 belts"): Xeen-only bases with their own art, `World:xeen`, rolled and sold only in Xeen.
- **D-242** (three deciders, 2026-12-01): the ladder's rules. Keep the contributor's AC; `like` = the non-artifact
  engine item of the same slot, skill and AC; Mod1 the engine base, Mod2 the rest; tier = the like-item's engine tier;
  sold in Xeen's shops. Two of three: value = the like-item's value (cloaks the engine cloak of that AC, belts the engine
  median of their tier); weights = k x the mean random_items vector of the engine's non-artifact items of the same family
  and tier (k = 1/2 body armour, cloaks, belts; 1/5 helms and boots), rounded half up, at least 1 at the peak. MAW: each
  piece takes its like-item's MAW base (`tools/maw/xeen_balance.py`).
- **U-21** (2026-12-08, the user, today): widen U-20 to shields, gauntlets, cloaks, belts, rings, amulets, the Wakazashi
  and Nunchakas lines and the pack's 14 artifacts and relics, all with the contributor's own art. Ids: ladder sets 11-15
  in 12630-12644, everything else 12700-12899. **Nunchakas use the Mace skill.** "In the end we want all xeen items from
  that integrated": every item of the delivery goes in; your rulings decide how, not whether.
- Standing: simple maintainable solutions, no hacks; MM6-MM8 must not regress; engine work is allowed where it is small
  and shared (not Xeen-only special cases); ground items are 3D models, never billboards
  (`devdocs/GROUND_ITEMS_3D_BEHAVIOUR.md`).

## The delivery

Originals, unchanged: `assets_source/worlds/xeen/accessories_contrib/<type>/` (each folder has the contributor's
`item descriptions.txt`: names, flavour text, the contributor's stat table) and
`assets_source/worlds/xeen/armour_contrib/11_silver` … `15_quartz`. The contributor's ladder sheet (AC per set, chest,
helm/boots, cloak column): sets 1-22, cloak AC column 1,1,1,1,1,3,3,3,3,3,3,5,5,5,5,7,7,7,9,9,9,11.

Armour sets 11-15 follow D-242 unchanged and are not part of either question (exact like-items: Noble Chain Mail,
Royal Leather, Siertal Chainmail, Steel Plate Mail, Erudine Chainmail; helms/boots AC 5,6,7,7,8).

### Normal items and their engine like-items (same slot, skill, AC; exact AC match for every armour piece)

| Type | Contributor: name, AC or damage, gold | Like (engine id name, value) |
|---|---|---|
| Gauntlets | Leatherbound Gloves 3 100; Bronze Gauntlets 6 250; Coralweave 8 450; Runic 10 650; Obsidian 12 850 | 1712 Gauntlets 100; 1713 Knight 250; 129 Steel 450; 915 Dragon Hide 650; 1715 Cavalier 750 |
| Small shields (engine base Mod1 2) | Traveler's Buckler 3 50; Sandstrider Shield 5 140; Fairywood Guard 6 260; Skyhunter Buckler 8 420; Obsidian Disc 10 650 | 886 Crude Buckler 50; 1687 Rusty Bronze 150; 887 Bronze Shield 200; 1688 Steel Shield 300; 106 Calvary 400 |
| Large shields (Mod1 4) | Watchman's 6 80; River Ward 8 180; Dwarven Bastion 10 320; Kalindran Tower 12 520; Dragonguard Aegis 14 800 | 1681 Kite 200; 100 Thornbark 300; 1683 Castle 400; 101 Regnan Tournament 500; 1684 Celestial 550 |
| Cloaks (Mod1 1) | Wayfarer's Cape 1 50; Sandstrider's Wrap 3 150; Ferryman's Cape 5 250; Fairywood Veil 7 450; Frostbound Mantle 8 600; Ashen Mantle 9 750 | 122 Traveler's 50; 123 Moon Temple 150; 124 Alvar 350; 1710 Cardinal 500; 910 Elegant 600; 1711 Doom's Day 750 |
| Belts (no AC) | I Wanderer's/Traveler's 40; II Scout's 100; III Ironbound Girdle 225; IV Runekeeper's Sash 600 | engine belts 10-800 (117 Studded 40, 1703 Mercenary 100, 1704 Vanguard 250, 1706 Sovereign 600 …) |
| Rings | 100, 250, 500, 1000 | engine rings 50-2500 (no base stats; value comes from rolled enchants) |
| Amulets | 150, 500, 1000, 2000 | engine amulets 300-1750 |
| Wakazashi (Sword) | 2d4 +0 80; +3 230; +6 380; +9 580 | cutlass line: 814 Cutlass 2d4 40; 815 Goblin Cutlass 2d4+4 390; 1615 Pirate Cutlass 2d4+6 490; 19 Regnan Falchion 2d4+8 790 |
| Nunchakas (Mace) | 2d3 +0 60; +3 210; +6 360; +9 560 | 852 Crude Mace 2d3 25; 853 Spiked Mace 2d3+4 200; 1654 Thunder Mace 2d3+7 350; 69 Reverend Sceptre 2d3+11 550 |

Engine tables: `assets_dev/engine/data_tables/items.txt` (Mod1/Mod2, value), `random_items.txt` (weights per treasure
level). The ladder's rows as built: `assets_dev/worlds/xeen/source/items.yml` `armour`, generator `tools/xeen/gen_items.py`.

### The 14 artifacts and relics (contributor's numbers, see each folder's `item descriptions.txt`)

| Name (contributor's subtitle) | Slot | Contributor's stats | Gold |
|---|---|---|---|
| Solaris (Dragon Pharaoh's Medallion) | amulet, Artifact | Personality +20, SP +30, Light Magic x1.5, Body res +30, disease immunity | 20,000 |
| Equinox (four seasons belt) | belt, Artifact | Endurance +20, HP +25, Fire/Air/Water/Earth res +20 | 20,000 |
| Glamour (Danulf's Faerie Cloak) | cloak, Artifact | AC 12, Luck +30, Mind res +30, Perception +5, paralysis immunity | 20,000 |
| Hexweave (Morgana's Enchanted Cloak) | cloak, Relic | AC 15, Intellect +30, SP +35, Mind Magic x1.5, Endurance -25, Body res -30 | 30,000 |
| Kensei (Kai Wu's Gauntlets) | gauntlets, Artifact | AC 12, Accuracy +20, Unarmed +8, Dodging +5 | 20,000 |
| Monolith (Gauntlets of the Earth Sleeper) | gauntlets, Relic | AC 18, Might +40, Earth res +40, Endurance +20, Speed -25, Accuracy -15 | 30,000 |
| Sentinel (Newcastle's Last Shield) | large shield, Artifact | AC 24, Endurance +30, Shield +5, Body res +20, fear immunity | 20,000 |
| Overlord (Sheltem's Guardian Shield) | large shield, Relic | AC 30, Fire/Air res +50, Earth res +30, missiles -50 %, Mind/Spirit res -40, Personality -25 | 30,000 |
| Harmony | nunchakas, Artifact | 2d3+12 | 20,000 |
| Whisper | wakazashi, "Artifact" in text, Relic in table | 2d4+16, Speed +50, Accuracy +30, increased weapon speed, Endurance -30, Personality -20 | 30,000 |
| Malice (Darzog's blade) | wakazashi, Relic | 2d4+12, Dark Magic x1.5, Body damage 8-16, SP +35, Personality -30, Body res -30 | 30,000 |
| Aether (Ellinger's Arcane Ring) | ring, Artifact | Intellect +20, SP +30, Water Magic x1.5, Meditation +5 | 20,000 |
| Panacea (Zelda's Herbalist Ring) | ring, Artifact | Personality +15, Alchemy +10, Body Magic x1.5, poison immunity | 20,000 |
| Marrow (Sandro's Necromantic Ring) | ring, Relic | Intellect +40, SP +50, Dark Magic x1.5, SP regeneration, Endurance -30, HP regeneration negative | 30,000 |

### What the engine can express today (checked in code)

- Item effect columns (`tools/xeen/gen_items.py` `EFFECT_COLUMNS`, parsed in `game/tables/ItemTable.cpp`): the seven
  stats, max_health, max_sp, armor_class, melee/ranged attack and damage, every resistance, `skill_bonuses`
  ("Unarmed:8|Dodging:5"), `weapon_damage`, `recovery_reduction_ticks` (faster attacks), `health_regen_per_second`
  (a negative value works: `Party.cpp` ~8872 deals the loss as damage), `spell_regen_per_second`, `effect_flags`.
  Negative stats are allowed (MAW artifacts use them).
- Flags (`isSupportedContentEffectFlag`): DiseaseImmunity, ParalysisImmunity, FearImmunity, PoisonImmunity,
  HalfMissileDamage, PoisonWeaponDamage (with `weapon_damage`: that flat amount of the hit is Body damage, as MM9's
  Integris), CarriedPartyEffect, Slaying<Kind> and others.
- **"School Magic x1.5" has no item-row effect.** The engine has it only as the special enchant "of <School> Magic"
  (`special_item_enchants.txt`: "Increases effect of all <School> spells"; implemented in
  `game/items/ItemEnchantRuntime.cpp` ~498 as `addHalfLearnedSkillBonus`: + half the learned skill level). A base item
  row cannot carry a special enchant today; options: a new effect flag (e.g. `HalfLearnedSkill<School>`, a few lines in
  ItemTable.cpp's supported list and ItemEnchantRuntime's content-effect apply, shared by every world), a flat
  `skill_bonuses` instead, or dropping it.
- "Body damage 8-16": a range cannot be expressed; a flat `weapon_damage` with PoisonWeaponDamage can.

### Current Xeen artifacts (scale reference; `source/items.yml` `artifacts`, `devdocs/xeen/MONSTERS_AND_ITEMS.md`)

Elder weapons 12501-12506 +15 one stat each, set +10 all resistances; Four Seasons 12510-12513 (ring, amulet, belt
Snowflake of Winter, cloak) +10 one resistance each, set +10 all stats (quest Q-C1); Roxanne's Tiara +10/+10/+30;
Kalindra's Crown +20 Personality +10 all res; Ector's Ring +10/+10 regeneration; Wyrmfang 4d8+12 +25 Might +20 Fire
res; Xeen Slayer Sword +15/+15. Engine artifacts (MM6-MM8) run to about +20-+40 single stats; MM relics carry real
penalties. All Xeen artifacts are Unique|NoRandom|NoShop and come only from fixed places (map chests, quest rewards):
placing a new one means a map's or a quest's owner puts it somewhere (A6 places hoard items; a placed chest item goes
in at that map's next scheduled rebuild, D-243/D-244: no forced rebuilds). Relevant places in Xeen: Kai Wu's Pagoda,
Darzog's lair, Danulf (Fairy Forest), Ellinger's tower, Zelda (Castleview), Sandro (Necropolis), Morgana (Sandcaster),
Newcastle, Sheltem. Ids free for artifacts: 12531-12539 and 12544-12599 (and 12700-12899 per U-21).

### Contributor text inconsistencies

- Rings: flavour texts are titled Simple Ring, Ornate Ring, Jeweled Ring, Royal Ring; the stat table names them Vertigo
  Copper Band, Rivercity Pearl Ring, Sandcaster Jeweled Ring, Kalindran Royal Signet; the pictures (`xeensimplering`
  a copper band, `xeenornatering` a pearl ring, `xeenjeweledring` a ruby ring, `xeenroyalring` a signet with a lion)
  match the table's names.
- Belt I: "Wanderer's Belt" in the text and file name, "Traveler's Belt" in the table (engine already has
  "Traveler's Cloak"; the ladder already has "Wanderer's Leather Vest/Helmet/Boots", set 4).
- Whisper: "Artifact" in its stat heading, "Relic" in the table (it has relic-style penalties).
- Amulets: a stray fragment "the sun. Its exceptional craftsmanship makes it a prized possession among the wealthy
  inhabitants of Darkside." after the Pyramid Sun Medallion text.
- Spelling "Wakazashi"/"Nunchakas" is the original game's own (keep or correct?). Equinox's text overlaps the Four
  Seasons set's theme.
- Cloak AC 1/3/5/7/8/9 (pack table) against the ladder sheet's cloak column (1, 3, 5, 7, 9, 11 across the sets).

### Art, installer and ground models

- Icons: big transparent originals (rings/amulets/gauntlets 512x512, shields ~1200x1300, cloaks 1747x900, belts
  1536x1024, wakazashi 724x2172, nunchakas 1024x1536). The ladder's installer `tools/xeen/armour_art.py` (+
  `armour_art.yml`) trims, scales to an x2 inventory box and writes `assets_dev/worlds/xeen/icons_x2/xeen_item_<id>.png`
  plus doll layers and offsets (`source/item_dolls.yml`); today it knows armour/helm/boots only.
- Paper doll (`game/gameplay/GameplayScreenRuntime.cpp` `resolveEquippedItemHudTextureName`): armour `vN`/`vNa`,
  cloak **`vNa` only** (doll types 2 and 3 use variant 1), belt/helm/boots `vN`; shields and weapons draw their icon in
  hand at the like-item's hand offsets (`complex_item_pictures.txt`); gauntlets, rings, amulets are not drawn. The pack
  gives cloaks and belts v1-v5 layers (350x756, 2x the doll panel); nothing for the others (none needed).
- Ground models: every item needs one (no billboards). Ladder sets 1-10 used `level_generation/props/items_xeen_claude/`
  (README): body armour as an icon relief (no Meshy), helms and boots Meshy Smart Topology untextured 5 credits each
  (20 x 5 = 100 credits, cap 150 approved then), then Codex paint + mask bake. The user's 2026-11-20 scope note there
  ("ground models only for quest items", artifacts reskinned) predates U-20/U-21's own-art items. This delivery:
  15 ladder pieces + 38 normal items + 14 artifacts = 67 models; flat items (shields, cloaks, belts) suit the relief
  route; rings, amulets, gauntlets, weapons suit Meshy (about 5 credits each). Spending beyond an approved budget
  needs the user.

## Answer format

For every question: DECISION / WHY / WHO ACTS / REVERSIBLE (yes/no, how), then one SUMMARY ROW for DECISIONS.md.
Concrete numbers and names, not ranges or "consider". Do not edit any file.

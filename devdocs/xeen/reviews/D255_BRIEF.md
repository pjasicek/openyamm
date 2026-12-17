# D-255 brief: the contributor's fourth and final item delivery (2026-12-17)

Shared evidence for three read-only deciders. Each decider answers every question below. Do not edit any file.

## The user's rulings that bind you

- **U-20, U-21, U-22** (2026-12-01 … 12-10): the contributor's armour ladder, accessories, weapons and artifacts come
  into Xeen as Xeen-only items with their own art: "in the end we want all xeen items from that integrated". Rulings
  decide how, not whether. Full text: `devdocs/xeen/DECISIONS.md`.
- **U-24** (2026-12-17, the user, today): this delivery ("Xeen Final Items batch") goes in end to end. The two artifact
  boots came with art only (their text file is empty): **"generate bonuses for them"**, and "check the original Xeen for
  the items' descriptions and roughly what it did, and adapt from there".
- The contributor (message with the delivery): "I've tested the Gem traders in Castleview. I think you can change those
  to the new armor pieces accordingly, to give a random enchanted or vanilla piece of that set."
- **D-242** (armour ladder: like = engine item of same slot, skill and AC; value the like's; tier the like's; weights
  k × family mean, k 1/2 body, 1/5 helm/boots), **D-246** (normal items), **D-247** (artifacts: contributor's numbers,
  20,000 / 30,000, Unique|NoRandom|NoShop|World:xeen, single-word names, the description opens with the subtitle and ends
  with "(Effects: …)"; sources one each: a quest give or a chest at the map's next rebuild), **D-248**, **D-249**
  (weapons: like = same slot+skill engine weapon with the nearest average damage, value linear in average damage, tier
  the like's, k = 1; `elemental_damage` column; Energy is Light, Poison is Body). Read `reviews/D247_DECISION.md` and
  `reviews/D249_DECISION.md`. Their methods carry over unless this delivery brings a reason.
- Standing: simple maintainable solutions, no hacks; MM6-MM8 must not regress; engine work is allowed where it is small
  and shared (not Xeen-only special cases), and works in Standard and MAW; ground items are 3D models.

## The delivery (originals, unchanged; read the texts)

- `assets_source/worlds/xeen/armour_contrib/21_diamond/`: **Adamantine Paragon** Plate / Helmet / Boots (Hector the
  Diamond Gemsmith), icons `item761-763.png`, doll layers for doll types 0, 1, 3, 4 (helm/boots) and 0-4 both poses
  (armour). `22_volcanin/`: **Volcanin** Plate / Helmet / Boots (an Ancients' remnant), `item764-766.png`.
  Their AC is the contributor's ladder sheet (`armour_contrib/xeen_armor_distribution_guide.xlsx`): set 21 Diamond,
  Plate 60, helm and boots 14; set 22 "Vulcan Glass · Obsidian", Plate 64, helm and boots 15. Ids by U-20: 12660-12665.
- `assets_source/worlds/xeen/accessories_contrib/great_maces/`: one icon each (941x1672) and `item descriptions.txt`:

  | Name | Contributor | Gold |
  |---|---|---|
  | Great Mace (tier I) | 4d4+0 | 200 |
  | Heavy Morningstar (II) | 4d4+4 | 400 |
  | Dwarven Pulverizer (III; Red Dwarf Mines) | 4d4+8 | 650 |
  | Sovereign Greatmace (IV; Castle Kalindra's guardians) | 4d4+12 | 1,000 |
  | **Dawnbringer**, Artifact two-handed mace | 4d4+15; Personality +25, Fire damage 10-20, Undead Slaying | 20,000 |
  | **The Many-Jawed King**, Relic two-handed mace (Hydra skulls) | 4d4+18; Might +50, Endurance +25, Poison damage 20-40, Speed -25; "Base recovery 100" | 30,000 |

- `assets_source/worlds/xeen/accessories_contrib/artifact_armour/<name>/`: icon, doll layers, text:

  | Name (contributor) | Slot | Contributor's stats | Gold | Region named |
  |---|---|---|---|---|
  | Kabuto, Helm of the Ivory Warlord | Artifact helm | AC 15; Endurance +20, Accuracy +20, Mind res +30, Perception +5, insanity immunity | 20,000 | Kai Wu's Pagoda |
  | Concordia, Kalindra's Crown of Unity | Artifact helm (crown) | AC 15; Personality +35, SP +30, Spirit Magic x1.5, Spirit res +30, curse immunity | 20,000 | Castle Kalindra |
  | Paradox, Lord Xeen's Helm of Immortality | Relic helm | AC 18; Intellect +35, SP +40, Mind res +50, Dark Magic x1.5, insanity and fear immunity, Spirit res -40, Luck -30 | 30,000 | Castle Xeen |
  | Shogun, Armor of the Eastern Warlord | Artifact plate | AC 60; Might +25, Accuracy +30, Speed +20, Sword +5, Armsmaster +5, fear immunity | 20,000 | (none; matches Kabuto) |
  | Dominion, Lord Xeen's Immortal Plate | Relic plate | AC 64; Might +35, Endurance +40, physical damage received -25 %, Dark Magic x1.5, death and eradication immunity, Light res -50, Personality -40 | 30,000 | (Lord Xeen, "above the Clouds") |
  | Silent Lotus Garb, Kai Wu's Silent Armor | Artifact leather | AC 24; Speed +30, Accuracy +25, Dodging +5, Disarm Trap +5, Mace +5, paralysis immunity | 20,000 | Kai Wu's Pagoda |
  | "Sphinx" (text heading) / **midnight pharaoh** (folder and file names) | Relic leather | AC 30; Personality +40, SP +40, Spirit Magic x1.5, Mind res +30, curse immunity, Speed -25, Luck -20 | 30,000 | the Great Pyramid |
  | Warbound, Yog's Chainmail of Fury | Relic chain | AC 46; Might +50, Endurance +30, Armsmaster +5, fear immunity, Intellect -40, Accuracy -20 | 30,000 | (Yog the barbarian) |
  | Galvanus (Falagar's experiment) | Artifact chain | AC 25; Personality +25, SP +25, Electricity res +40, Energy res +20, SP regeneration | 20,000 | (Falagar) |
  | **Zephyr** (file `xeenartifact_zephyr.png`) | Artifact boots | **none**: white and gold boots, blue lining, wind swirls, sapphires | – | – |
  | **Permafrost** (file `xeenrelic_permafrost.png`) | Relic boots | **none**: heavy steel boots, fur trim, ice crystals and icicles | – | – |

  The contributor's AC is the whole AC (D-247: "AC as the slot's engine base + the rest": plate 18, chain 6, leather 3,
  helm/boots 1).

## The original Xeen, for Zephyr and Permafrost (U-24: "adapt from there")

Original Xeen has no named artifacts; its items are a base plus one modifier. Ladders (research:
`devdocs/xeen/research/XEEN_SYSTEMS.md` §3.1, from the game's tables): Cold icy 2/5, frost 4/10, freezing 5/15,
cold 10/20, **cryo 20/25** (weapon damage / armour resistance); Electricity … dyna 20/25; Energy … kinetic 30/25; Speed
prefixes quick … **velocity +30**; Armour protection … divine +2 … +16; boots are 1 AC (40 gold). Mapping (same file
§3.2): Cold → Water, Electricity → Air, Energy → Light (D-249) or the Hesper `energy_resistance` column. The original's
Shrines of Cold/Electricity give +50 resistance; Clouds wells +50 to a stat. Zephyr (the west wind) suggests Speed and
Air; Permafrost suggests Water/cold and a relic's drawback. Engine boots artifacts for scale: 1314 Seven League Boots
(AC 18; Speed), 1331 Hermes' Sandals (AC 23), 2031 Lucius 17, 2046 Hermes 20, 518 Herald's Boots 12. Xeen's own boots
ladder runs to AC 15 (set 22). Engine flags that fit boots: `FeatherFalling`, `WaterWalking`. Write each one's name,
subtitle, flavour text (the contributor's voice: two to five sentences ending in a dry joke, as his other texts) and
effects.

## Existing Xeen items that touch this delivery

- **12521 "Queen Kalindra's Crown"** (Artifact, like 1325's skin, AC not set, Personality +20, all resistances +10,
  15,000; "The Queen's own crown, given after the wedding"): the wedding reward. 12374 "Kalindra's Crown" is the quest
  item (Misc). Concordia is "Kalindra's Crown of Unity", made "in honor of Queen Kalindra and the eventual union of
  Xeen's two worlds". Options: Concordia replaces 12521's skin and stats (as the Slayer Sword took the contributor's
  picture in D-249), or it is a separate artifact found elsewhere.
- **12529 "Dead Paladin's Armour"** (Pellinore's skin, plate 18+57, Endurance +15): the enchanted boulders' reward.
- **12540-12543 the gemsmith gear** (Q-D7, `source/quests/q-d7.yml`): Ruby Broadsword (Linus), Emerald Leather (Simon),
  Sapphire Staff (Toby), Diamond Plate (Hector), each on an MM8 artifact's skin, NoRandom|NoShop; each smith makes one
  per five rocks of his gem plus 2/4/6/10 gems, for ever. Sets 18 Crimson (12651-53), 19 Verdant Sovereign (12654-56),
  20 Celestial Aegis (12657-59) and now 21 Adamantine Paragon (12660-62) are each "crafted by" that smith in the
  contributor's texts. The gemsmiths stand in Castleview (D1) and the rocks come from DD-10A/B/C.
- Kai Wu already gives Kensei (12804, Q-C4's hand-in); Shinobu gives Whisper. The Pharaoh gives Solaris (M30). Lord
  Xeen (M35, Castle Xeen) and the Dragon Pharaoh are in `devdocs/xeen/QUESTS.md`. All artifacts so far:
  `assets_dev/worlds/xeen/source/items.yml` `artifacts` (12500-12530, 12800-12823). Held chests for later rebuilds:
  `devdocs/xeen/CHANGES_FOR_BUILT_MAPS.md` (ART-1..8).

## What the engine can express today (checked in code)

- Item effect columns (`tools/xeen/gen_items.py`; `game/tables/ItemTable.cpp`): the seven stats, max_health, max_sp,
  armor_class, attacks and damage, resistances fire/air/water/earth/mind/body/spirit, `energy_resistance` (Hesper's
  Energy damage type), `skill_bonuses` ("Sword:5|Armsmaster:5"), `weapon_damage`, `recovery_reduction_ticks`,
  `health_regen_per_second`, `spell_regen_per_second` (Marrow, Cataclysm 1.0), `elemental_damage` ("Fire:10-20",
  D-249), `energy_damage_taken_pct` (Hesper's Damping Weave: a percent change of Energy damage taken), `effect_flags`.
- Flags (`isSupportedContentEffectFlag`, ItemTable.cpp ~382; applied in `game/items/ItemEnchantRuntime.cpp` ~1990):
  FearImmunity, InsanityImmunity, ParalysisImmunity, PoisonImmunity, DiseaseImmunity, SleepImmunity, StoneImmunity,
  AllConditionImmunity, AgingImmunity, `HalfLearnedSkill<School>` (x1.5 school magic, every school incl. Spirit and
  Dark), `Slaying<Kind>` (SlayingUndead exists), FeatherFalling, WaterWalking, `PhysicalDamageReduction3Percent`
  (multiplies `physicalDamageTakenMultiplier` by 0.97). Condition immunities go through `addConditionImmunity(member,
  CharacterCondition::X)` into `magicalConditionImmunities` (Party.cpp ~1341 refuses a magical condition then; MAW has
  its own path in `game/rules/maw/MawItemRules.cpp`).
- **Missing:** curse immunity (CharacterCondition::Cursed), death immunity (Dead), eradication immunity (Eradicated),
  a 25 % physical damage reduction, a Light resistance (MM has none; D-249 sent Xeen Energy damage to Light),
  per-weapon "base recovery".
- **Two-handed maces:** no engine item is a Weapon2 Mace (every engine mace is one-handed `Weapon`, 2d3-3d4). The engine
  handles Weapon2 generically (`ItemRules.cpp` twoHanded = equipStat "Weapon2"; MAW `isTwoHanded`); Xeen's Slayer Sword
  is a Weapon2 Club and the first-person view swings it as a two-handed mace (`FirstPersonViewModelKit.cpp` ~41). Engine
  4d4 weapons: 6 Iron Two-Handed Sword 4d4+0 200; 1609 Barbarian Flamberge 4d4+8 800; 9 Dragonning Blade 4d4+16 1500.
  One-handed maces run 2d4+0 50 … 2d5+14 850 (Trollish Maul).
- **Quest gives:** `evt.GiveItem(id)` / `evt.GiveItem(level, type, id)` with an id gives the plain item
  (`createGrantedEventItem`, `ItemGenerationMode::Generic`, no enchantment; existing MM scripts pass a level with an id
  and expect it ignored). Without an id it rolls a random item of a type at a treasure level (enchanted as loot).
  There is no way today to give a fixed item id with a random enchantment.

## Engine prices for sets 21-22 (D-242's method)

Plate AC 60: no engine plate (D-242 set 3500; neighbours 880 Noble Plate 58 3300, 98 Dragoning Plate 64 3800). Plate AC
64: **98 Dragoning Plate 3800**. Helm 14: **113 Dragon Helm 960**; helm 15: **1695 Angelic Helm 1060**. Boots 14:
**136 Dragonning Boots 950**; boots 15: **921 Paladin Boots 1050**. Tiers and weights then follow D-242 mechanically
(the implementing lane computes them as for sets 16-20); you need not recompute them, only rule anything that differs.

## Ids

World range 12000-12999. Ladder fixed: 12660-12665. Free: 12531-12539, 12544-12599, 12784-12799, 12825-12829
(12824 reserved for the held-back relic Plunder, 12890-12899 for the slings). `gen_items.py` checks sections by range
(`ACCESSORY_ID_RANGE` 12700-12799, `OWN_ART_ARTIFACT_RANGE` 12800-12899, weapons 12830-12899).

## Art, paper doll, ground models

- Installer `tools/xeen/armour_art.py` + `armour_art.yml` (boxes per kind; D-247/D-249). Engine two-handed weapons in the
  inventory: 2h swords 120-122 x 434-464 x2 px, 2h axes 104-142 x 356-532, staves 38-154 x 426-576 (9 cells = 576).
- Weapons draw their icon at a grip (`grip: [x, y]` per row, checked on doll types 0-4; D-249 set every grip by hand).
- Ground models (`level_generation/props/items_xeen_claude/README.md`): body armour as icon reliefs; helms and boots
  Meshy Smart Topology (5 credits each); weapons Blender `auto_weapon` from the icon silhouette, Meshy where the shape is
  not a blade on a shaft. The user, U-21: no credit cap, Meshy where it is better.

## Questions

1. **Two-handed maces (4 + 2 artifacts):** equip slot and skill (Weapon2 Mace?), like-item for MAW base and tier when
   no engine two-handed mace exists, value (the contributor's?), tier and weights, ids, sold in Xeen's shops.
2. **Sets 21-22:** confirm D-242 (likes and values above; Plate 60 value 3500 and its like), names ("Adamantine
   Paragon", "Volcanin"), anything that differs.
3. **Artifacts (13):** each one's effects as engine columns and flags. Rule the missing pieces: curse, death and
   eradication immunity; Dominion's -25 % physical damage; "Light resistance" (Dominion -50); Galvanus' Electricity
   (Air?) and Energy resistance (`energy_resistance` or Light?); the Many-Jawed King's "base recovery 100"; Shogun's
   and Dominion's AC split. Name the new flags/columns, or a mapping. Values and rarity.
4. **Zephyr and Permafrost (U-24):** name, subtitle, flavour text and effects for each, from the art and the original
   Xeen's modifiers.
5. **Names and collisions:** "Sphinx" or "Midnight Pharaoh" (or another); Concordia against 12521 Queen Kalindra's Crown
   (replace 12521, or separate); anything else that collides with an existing Xeen or engine name.
6. **Where each artifact comes from** (13; quest give or a held chest at a named map's next rebuild; one each, and no
   NPC giving two unless you say why).
7. **The gemsmiths (Q-D7):** do Linus, Simon, Toby and Hector give a piece of sets 18/19/20/21 instead of 12540-12543?
   Which piece (random of the three?), enchanted how often and at what treasure level, how (the smallest shared engine
   addition: e.g. an options-table field on `evt.GiveItem` that rolls the normal loot enchantment for a fixed id), the
   price in rocks and gems, and what happens to 12540-12543 (rows kept for saves?).
8. **Ids, installer boxes and ground-model routes** for this delivery, and Meshy's credit total.

## Answer format

For every question: DECISION / WHY / WHO ACTS / REVERSIBLE (yes/no, how), then one SUMMARY ROW for DECISIONS.md.
Concrete numbers and names, not ranges or "consider". Do not edit any file. Write your full answer to the file path
your prompt gives you, and return a short summary.

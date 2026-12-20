# D-255: the contributor's fourth and final item delivery (U-24, 2026-12-17)

Three deciders, the same brief ([D255_BRIEF.md](D255_BRIEF.md)), one convergence round on three sources. The
coordinator took the majority (2 or 3 of 3) on every point; the round settled the three split sources. Full answers:
`output/xeen_items_u24/decider_1.md` .. `decider_3.md`, `ROUND2.md`, `round2_decider_*.md`.

## Ruling

### Sets 21-22 (D-242 unchanged)

| Id | Name | AC | Like | Value | Tier | Weights |
|---|---|---|---|---|---|---|
| 12660 | Adamantine Paragon Plate | 18+42 | 880 (nearest plate; no AC 60) | 3500 | 6 | 0,0,0,0,5,11 |
| 12661 | Adamantine Paragon Helmet | 1+13 | 113 Dragon Helm | 960 | 5 | 0,0,0,2,3,3 |
| 12662 | Adamantine Paragon Boots | 1+13 | 136 Dragonning Boots | 950 | 6 | 0,0,0,0,2,3 |
| 12663 | Volcanin Plate | 18+46 | 98 Dragoning Plate | 3800 | 6 | 0,0,0,0,5,11 |
| 12664 | Volcanin Helmet | 1+14 | 1695 Angelic Helm | 1060 | 6 | 0,0,0,0,0,1 |
| 12665 | Volcanin Boots | 1+14 | 921 Paladin Boots | 1050 | 6 | 0,0,0,0,2,3 |

AC from the contributor's ladder sheet (`assets_source/worlds/xeen/armour_contrib/xeen_armor_distribution_guide.xlsx`).

### Two-handed maces (12790-12793, the `accessories` block after the Nunchakas)

Weapon2, skill Mace (a row `skill: Mace` override on the two-handed peer; the unidentified name reads as a two-handed
mace). Like = the engine two-handed weapon with four dice nearest in average damage, which also gives the MAW base
(two hands, four dice). Weights: the D-249 bardiche of the same tier (same dice and bonus). Sold in Xeen's shops.

| Id | Name | Damage | Like | Value | Tier |
|---|---|---|---|---|---|
| 12790 | Great Mace | 4d4+0 | 6 Iron Two-Handed Sword | 200 | 1 |
| 12791 | Heavy Morningstar | 4d4+4 | 809 Great Sword (4d5+2; the composite first said 37, a 3d7 axe, against its own rule) | 450 | 3 |
| 12792 | Dwarven Pulverizer | 4d4+8 | 1609 Barbarian Flamberge | 800 | 4 |
| 12793 | Sovereign Greatmace | 4d4+12 | 810 Heroic Sword | 1000 | 4 |

The contributor's "base recovery 100" is MAW's ordinary Mace recovery: no effect.

### The 13 artifacts (the contributor's numbers; Artifact 20,000 / Relic 30,000; tier 6; Unique|NoRandom|NoShop|World:xeen; own art)

Description: the subtitle, the contributor's text ("Kai Wu's Pagoda" reads "Kai Wu's monastery", D-247 Q6), then
"(Effects: …)". Armour AC = the slot's engine base + the rest. Armour likes give slot, skill and material only.

| Id | Name, subtitle | Rarity | Like | Dmg / AC | Effects |
|---|---|---|---|---|---|
| 12550 | Dawnbringer | Artifact | 810 + skill Mace | 4d4+15 | personality 25; elemental_damage Fire:10-20; SlayingUndead |
| 12551 | The Many-Jawed King | Relic | 810 + skill Mace | 4d4+18 | might 50, endurance 25, speed -25; elemental_damage Body:20-40 |
| 12552 | Kabuto, Helm of the Ivory Warlord | Artifact | 1695 helm | 1+14 | endurance 20, accuracy 20, mind_resistance 30; Perception:5; InsanityImmunity |
| 12521 | Concordia, Kalindra's Crown of Unity (replaces Queen Kalindra's Crown, id kept) | Artifact | 1695 helm | 1+14 | personality 35, max_sp 30, spirit_resistance 30; HalfLearnedSkillSpiritMagic, CurseImmunity |
| 12553 | Paradox, Lord Xeen's Helm of Immortality | Relic | 1695 helm | 1+17 | intellect 35, max_sp 40, mind_resistance 50, spirit_resistance -40, luck -30; HalfLearnedSkillDarkMagic, InsanityImmunity, FearImmunity |
| 12554 | Shogun, Armor of the Eastern Warlord | Artifact | 880 plate | 18+42 | might 25, accuracy 30, speed 20; Sword:5, Armsmaster:5; FearImmunity |
| 12555 | Dominion, Lord Xeen's Immortal Plate | Relic | 98 plate | 18+46 | might 35, endurance 40, personality -40, energy_resistance -50, physical_damage_taken_pct -25; HalfLearnedSkillDarkMagic, DeathImmunity, EradicationImmunity |
| 12556 | Silent Lotus Garb, Kai Wu's Silent Armor | Artifact | 872 leather | 3+21 | speed 30, accuracy 25; Dodging:5, DisarmTraps:5, Mace:5; ParalysisImmunity |
| 12557 | Midnight, Vestments of the Midnight Pharaoh | Relic | 88 leather | 3+27 | personality 40, max_sp 40, mind_resistance 30, speed -25, luck -20; HalfLearnedSkillSpiritMagic, CurseImmunity |
| 12558 | Warbound, Yog's Chainmail of Fury | Relic | 877 chain | 6+40 | might 50, endurance 30, intellect -40, accuracy -20; Armsmaster:5; FearImmunity |
| 12559 | Galvanus | Artifact | 1676 chain | 6+19 | personality 25, max_sp 25, air_resistance 40, energy_resistance 20, spell_regen_per_second 1.0 |
| 12560 | Zephyr, Boots of the Air Sleeper | Artifact | 921 boots | 1+14 | speed 30, air_resistance 25; Dodging:5; FeatherFalling |
| 12561 | Permafrost, Boots of the Water Sleeper | Relic | 921 boots | 1+17 | endurance 40, might 20, water_resistance 50, speed -25, fire_resistance -40; WaterWalking |

- New shared engine (A1): flags `CurseImmunity`, `DeathImmunity`, `EradicationImmunity` (inflicted conditions only;
  death by lost hit points is untouched) and the item-effect column `physical_damage_taken_pct` (Standard and MAW).
- The contributor's "Light" and "Energy" resistance are `energy_resistance` (Xeen's energy attacks; nothing in Xeen
  deals Light damage to the party). Galvanus' Electricity is Air.
- Zephyr and Permafrost (U-24: bonuses generated from the art and the original Xeen's modifiers): the top Speed
  modifier (velocity +30) and the top Electricity armour step (25); the top Cold step doubled to the Shrine of Cold's
  +50 with the opposing element and a heavy boot's Speed as the relic's cost. They complete the elemental sleepers
  beside Inferno (Fire, P1) and Monolith (Earth, P3). Texts: decider 3's, with the effects line of this table.
- Names: "Sphinx" would collide with XD-15 The Sphinx, Q-C9, FD-02 and two Sphinx amulets: the relic leather is
  "Midnight". Concordia takes over 12521, which no quest gave. "Silent Lotus Garb" and "The Many-Jawed King" keep the
  contributor's names.

### Sources (one each; no NPC gives two)

| Item | Source |
|---|---|
| Dawnbringer | Dimitri, at the end of his test (the five liches under Castle Kalindra) |
| Kabuto | the ninja clan master's death hook in the Pagoda (`q-c4.clan_master`) |
| Concordia | Queen Kalindra, at M27's end |
| Shogun | King Burlock's "My brother" topic after M39 |
| Dominion | Lord Xeen's death hook |
| Silent Lotus Garb | Brother Reger at Q-D3's end |
| Warbound | Yog's violent route (Q-D12: Yog's death / burning the camp) |
| Galvanus | Falagar at Q-C11, in place of its treasure-level-3 item |
| Paradox | chest, Castle Xeen (XD-19), next rebuild |
| Midnight | chest, DD-15, next rebuild |
| The Many-Jawed King | chest, X7 (the hydra ground), next rebuild |
| Zephyr | chest, P2 (Plane of Air, the Air test), next rebuild |
| Permafrost | chest, P4 (Plane of Water, the Water test), next rebuild |

### The gemsmiths (Q-D7)

Linus, Simon, Toby and Hector each make one random piece (1/3 each) of sets 18 / 19 / 20 / 21, identified, with the
normal loot enchantment at treasure level 5 (Standard: about 40 % standard, 20 % special, 40 % plain), through the new
`evt.GiveItem(5, 0, id, {enchant = true, identified = true})`. Price unchanged (five rocks plus 2/4/6/10 gems).
12540-12543 stay as rows for saves and are no longer made.

### Art and ground models

- Installer: artifact armour, helms and boots use the ladder's worn-piece path (icon box and doll layers); new kind
  `great_mace` 154x532 (2x8 cells), grips set by hand on doll types 0-4.
- Ids: 12660-12665, 12790-12793, 12550-12561 and 12521 (own art; the own-art artifact range widens to 12500-12599).
- Ground models (23): 8 icon reliefs (the two plates and six artifact body armours); 4 ordinary great maces Blender
  `auto_weapon` (the user prefers Blender-made props); Meshy for the 2 artifact maces and the 9 helms and boots (55
  credits; lease limit 500).

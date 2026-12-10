# D-249 brief: the contributor's third item delivery (2026-12-10)

Shared evidence for three read-only deciders. Each decider answers every question below. Do not edit any file.

## The user's rulings that bind you

- **U-1** (2026-11-20): Xeen adds no equipment bases; artifacts wear an MM6-MM8 item's skin.
- **U-20** (2026-12-01): reverses U-1 for the contributor's armour ladder (22 material sets): Xeen-only bases with their
  own art, `World:xeen`, rolled and sold only in Xeen, ids 12600 + 3 (n - 1) (armour, helm + 1, boots + 2).
- **U-21** (2026-12-08): widens U-20 to the contributor's accessories, weapons and artifacts: "in the end we want all
  xeen items from that integrated". Rulings decide how, not whether.
- **U-22** (2026-12-10, the user, today): the third delivery goes in the same way; **the slings are left out for now**
  ("we will not yet include them": Sling, Hunting Sling, Precision Sling, Pebble, Plunder). "Armours should be fitted
  already, weapons maybe need you to fit them for the respective doll types."
- **D-242** (armour ladder), **D-246** (normal items: like-items, value, tier, weights), **D-247** (artifacts, text,
  installer, ground models) and **D-248** (Master Nunchakas tier 4, Harmony 2d3+16): full text in
  `devdocs/xeen/DECISIONS.md` and `devdocs/xeen/reviews/D246_DECISION.md`, `D247_DECISION.md`. Their methods carry
  over unless you rule otherwise for a reason this delivery brings.
- Standing: simple maintainable solutions, no hacks; MM6-MM8 must not regress; engine work is allowed where it is small
  and shared (not Xeen-only special cases); ground items are 3D models, never billboards.

## The delivery (originals, unchanged)

- `assets_source/worlds/xeen/armour_contrib/16_gold` … `20_sapphire`: ladder sets 16-20 (armour, helm, boots, doll layers
  for all five doll types, both poses). Set 16 is decided below by D-242/D-246 unchanged (not a question).
- `assets_source/worlds/xeen/accessories_contrib/{bardiches,flamberges,glaives,katanas,naginatas,staves}/`: one icon per
  item and the contributor's `item descriptions.txt` (names, flavour text, stat tables). Read them.
- `assets_source/worlds/xeen/accessories_contrib/xeen_slayer_sword/xeenartifact_xeenslayersword.png`: a new picture of the
  Xeen Slayer Sword (a long straight sword with a pale blue crystal blade and a gold-and-blue guard), no text.

### Sets 16-20 (D-242/D-246 applied; for the record)

Plate Mod1 18, helm and boots Mod1 1. Tier and weights reproduce the method on sets 1-15 exactly.

| Set | Item (contributor's name) | AC | Like | Value | Tier | Weights |
|---|---|---|---|---|---|---|
| 16 Gold | Sunforged Plate / Helmet / Boots | 42 / 9 / 9 | 879 Splendid Plate Armor / 1693 Guardian Helm / 1719 Armored Boots | 2200 / 560 / 500 | 5 / 4 / 4 | 0,0,1,4,13,6 / 0,0,2,3,2,0 / 0,0,1,2,3,0 |
| 17 Platinum | Argent Vanguard Plate / Helmet / Boots | 46 / 10 / 10 | 97 Dark Knight Plate (no AC 46; D-242 value 2500) / 894 Phynaxian / 135 Alvarian | 2500 / 660 / 650 | 5 / 4 / 5 | 0,0,1,4,13,6 / 0,0,2,3,2,0 / 0,0,0,1,2,3 |
| 18 Ruby | Crimson Warplate / Helmet / Boots | 50 / 11 / 11 | 97 Dark Knight Plate / 1694 Defender / 1720 Sterling | 2700 / 710 / 700 | 5 / 5 / 5 | 0,0,1,4,13,6 / 0,0,0,2,3,3 / 0,0,0,1,2,3 |
| 19 Emerald | Verdant Sovereign Plate / Helmet / Boots | 54 / 12 / 12 | 1680 Golden Plate Mail / 112 Battle Helm / 920 Knight's Boots | 3000 / 760 / 750 | 6 / 5 / 5 | 0,0,0,0,5,11 / 0,0,0,2,3,3 / 0,0,0,1,2,3 |
| 20 Sapphire | Celestial Aegis Plate / Helmet / Boots | 58 / 13 / 13 | 880 Noble Plate Armor / 895 Mogred / 1721 Ultimate Boots | 3300 / 860 / 850 | 6 / 5 / 6 | 0,0,0,0,5,11 / 0,0,0,2,3,3 / 0,0,0,0,2,3 |

The texts name Simon the Emerald Gemsmith, Linus the Ruby Gemsmith and Toby the Sapphire Gemsmith: the same gemsmiths
as Q-D7 (`assets_dev/worlds/xeen/source/quests/q-d7.yml`), whose crafted gear is 12540-12543. Sunforged comes from
Sandcaster's armourers, Argent Vanguard from Castleview.

### The 24 normal weapons (contributor's numbers)

| Line | Contributor: name, damage, gold |
|---|---|
| Bardiche ("Two-handed Axe") | Bardiche 4d4 200; Steel Bardiche 4d4+4 400; Elite Bardiche 4d4+8 700 (Rivercity); Royal Bardiche 4d4+12 1,000 |
| Flamberge ("Two-handed Sword") | Flamberge 4d6 250; Steel Flamberge 4d6+4 500; Elite Flamberge 4d6+8 850 |
| Glaive ("Two-handed Spear") | Glaive 4d3 80; Steel Glaive 4d3+4 240; Riverguard Glaive 4d3+8 450; Kalindran Glaive 4d3+12 700 |
| Katana (one-handed Sword) | Katana 2d5 100; Tempered 2d5+3 250; Warrior's 2d5+6 450; Master 2d5+9 700 (Kai Wu); Imperial 2d5+12 1,000 |
| Naginata (Spear) | Naginata 5d3 150; Steel 5d3+4 350; Elite 5d3+8 600 (Rivercity); Royal 5d3+12 900 |
| Staff | Wanderer's Staff 2d4 (no gold); Three-Section Nunchakas 2d4+3 (listed as staff tier II, "an unusual weapon … impossible with an ordinary staff", Kai Wu's Pagoda); Amberbark Staff 2d4+5; Astral Conduit Staff 2d4+7 |

"Attack +N" is the flat bonus (Mod2 adds to attack and damage). No engine weapon has 4d4 Axe, 4d6 normal Sword, 4d3 or 5d3
Spear or 2d5 Sword dice, so D-246's "same skill and dice, nearest Mod2" has no exact match outside the staves.
Engine neighbours (`assets_dev/engine/data_tables/items.txt`, `random_items.txt`; equip, dice+Mod2, value):

- Two-handed axes (Weapon2 Axe): 36 Two-Handed Axe 3d6+0 150; 1630 Light Poleaxe 3d7+1 300; 830 Poleaxe 3d7+0 225; 37
  Footman's Axe 3d7+2 450; 831 Warrior's Poleaxe 3d7+3 500; 1631 Heavy Poleaxe 3d6+6 550; 38 Minotaur War Axe 3d7+6 900;
  1632 Grand Poleaxe 3d7+9 1250; 39 Elite Minotaur Axe 3d7+13 1400; 832 Headsman's Poleaxe 3d6+16 1500; 40 Minotaur
  Herdsman Axe 3d7+16 1800.
- Two-handed swords (Weapon2 Sword): 6 Iron Two-Handed Sword 4d4+0 200; 808 Two-Handed Sword 4d5+0 400; 1608 Claymore
  4d5+1 500; 809 Great Sword 4d5+2 600; 7 Dark Elven Bastard Sword 4d5+4 700; 1609 **Barbarian Flamberge** 4d4+8 800;
  8 Minotaur Battlesword 4d5+8 900; 810 Heroic Sword 4d5+10 1000; 1610 Vanquisher 4d5+12 1250; 9 Dragonning Blade
  4d4+16 1500; 10 Headsman's Reaver 4d5+16 2000. (Only the MM7 artifact 1333 Elfbane is 4d6.)
- Spears (all Weapon1or2: the engine's spears and halberds are one- or two-handed): 1d8/1d9 spears, 2d5/2d6 tridents
  (1641 Trident 2d6+1 200; 842 Barbed 2d6+6 400; 53 Lizardman 2d6+8 500; 54 Regnan 2d6+11 700; 1643 Titanic 2d6+14
  900; 55 Triton 2d6+16 1250), 3d5/3d6 halberds (46 Improvised Voulge 3d5+0 100; 838 Old Halberd 3d6+0 200; 1638
  Common 3d6+1 250; 47 Halberd 3d6+3 400; 1639 Massive 3d6+4 450; 839 Weighted 3d6+6 500; 48 Beaked 3d5+10 700; 1640
  Elite 3d6+10 900; 49 Minotaur Campaign Pole-axe 3d6+12 1100; 840 Mighty 3d5+16 1300; 50 Labyrinth Grapple 3d6+16
  1600).
- One-handed swords: longswords 3d3 (1603 Longsword +0 50; 1604 Warrior +4 250; 1605 Crusader +6 400; 806 Graceful
  +9 500; 1606 Conqueror +10 550; 807 Duelist +12 650; 1607 Lionheart +15 750), broadswords 3d4, MM8 swords 3d2/3d3.
  The Wakazashi (D-246) are 2d4 like the cutlass line.
- Staves (Weapon2 Staff), exact matches: 1663 Staff 2d4+0 40; 1664 Emerald Staff 2d4+3 200; 81 Priestly Staff 2d4+5
  300; 865 Wizard Staff 2d4+7 500.
- U-21's Nunchakas are Mace (U-21's own ruling), 12780-12783 2d3, like the mace line.

### The 10 artifacts and relics (contributor's stats; full text in each folder)

| Name, subtitle, region | Weapon | Contributor's stats | Gold |
|---|---|---|---|
| Sundering, The Great Axe of the Clan King, Dwarven Mines | Relic, two-handed axe | 4d4+17; Might +60, Axe +5, Earth damage 10-20, Speed -35, Accuracy -20 | 30,000 |
| Wyrmfang, Fang of the Ancient Wyrm, Dragon Tower | Relic, two-handed axe | 4d4+15; Might +50, Endurance +25, Dragon Slaying, Intellect -30, Fire res -30 | 30,000 |
| Axiom, Corak's Blade | Artifact, two-handed sword | 4d6+13; Intellect +25, Accuracy +30, Sword +5, Armsmaster +5, Energy damage 10-20, Mind res +30 | 20,000 |
| Inferno, Blade of the Fire Sleeper, Elemental Plane of Fire | Relic, two-handed sword | 4d6+17; Might +40, Sword +5, Fire res +50, Fire damage 20-40, fear immunity, Water res -50, Endurance -25 | 30,000 |
| Tidebreaker, The Blade of the Water Dragons | Artifact, two-handed spear | 4d3+16; Might +25, Water res +40, Spear +5, Water damage 10-20 | 20,000 |
| Silverbough, The Glaive of Elvenkind | Artifact, two-handed spear | 4d3+15; Accuracy +25, Speed +25, Spear +5, Earth res +30, health regeneration | 20,000 |
| Destiny, The Blade of Prince Roland | Artifact, one-handed sword (katana) | 2d5+15; Accuracy +25, Luck +30, Sword +5 | 20,000 |
| Scorpion, Sting of Sandcaster | Relic, two-handed spear (naginata) | 5d3+17; Accuracy +35, Speed +25, Spear +5, Poison damage 15-25, poison immunity, Endurance -25, Water res -40 | 30,000 |
| Tranquility, The Silent Blade of Shangri-La | Relic, two-handed spear (naginata) | 5d3+15; Accuracy +40, Speed +30, Spear +5, Meditation +5, Mind res +40, Spirit res +40, insanity and fear immunity, Might -30, Body res -25 | 30,000 |
| Cataclysm, Darzog's Staff of Ruin, Darzog's Tower | Relic, two-handed staff | 2d4+15; Intellect +35, SP +50, Air Magic x1.5, Earth Magic x1.5, SP regeneration, Endurance -30, Luck -25, Body res -30 | 30,000 |

Existing Xeen artifacts for scale and collisions: `assets_dev/worlds/xeen/source/items.yml` `artifacts`. Note:
- **12530 is already named "Wyrmfang"**: the Megadragon's hoard blade (D-58 Q8; Q-D26; D7 hoard chest with the Alamar roof
  key), like 1333 Elfbane's skin (a wavy two-handed sword), 4d8+12, +25 Might, +20 Fire res, 40,000.
- **12500 Xeen Slayer Sword** (D-2.3, D-47 Q12, U-17): like 1303 Iron Feather's skin, 3d10+14, +15 Might/Endurance,
  SlayingDemon, any class, kept (value 0, NoDrop). The new picture is the contributor's art for it.
- Malice (12810, Darzog's blade, the `darzog` death hook, M21) and Hexweave (Morgana) already come from Darzog and Morgana.
- "Inferno" is also the name of a spell, its scrolls and spell books (engine 309, 409, 1111, 1211, 1811, 1913; Xeen's
  spellbook 12910).
- Engine artifacts run about +20-+40 single stats; relics carry real penalties. D-247 gave the second delivery's
  artifacts the contributor's numbers unchanged (values 20,000 / 30,000).

### What the engine can express today (checked in code)

- Item effect columns (`tools/xeen/gen_items.py` `EFFECT_COLUMNS`; `game/tables/ItemTable.cpp`): the seven stats,
  max_health, max_sp, armor_class, melee/ranged attack and damage, every resistance (fire, air, water, earth, mind, body,
  spirit), `skill_bonuses` ("Axe:5|Armsmaster:5"), `weapon_damage` (flat), `recovery_reduction_ticks`,
  `health_regen_per_second` (Ector's Ring 1.0), `spell_regen_per_second` (Marrow 1.0), `effect_flags`.
- Flags (`isSupportedContentEffectFlag`, ItemTable.cpp ~382): FearImmunity, PoisonImmunity, ParalysisImmunity,
  DiseaseImmunity, SleepImmunity, StoneImmunity, AllConditionImmunity, Slaying<Kind> (SlayingDragon exists),
  HalfLearnedSkill<School> (D-247; Air and Earth Magic included), PoisonWeaponDamage / DiseaseWeaponDamage (with
  `weapon_damage`: that flat amount of the hit is resisted as Body damage, `ItemEnchantRuntime::characterWeaponDamageElements`).
  **No InsanityImmunity flag.**
- **Elemental weapon damage ranges** ("Earth damage 10-20", "Fire damage 20-40", "Energy damage 10-20", "Water damage
  10-20", "Poison damage 15-25") have no item-row column. The engine's elemental additions come from special enchants
  ("of Fire" etc., ranges, `specialEnchantElementalDamage`) and a hard-coded MM7 rare-item table
  (`rareItemElementalDamageBonuses`), both in `game/items/ItemEnchantRuntime.cpp` (`forEachAttackElementalDamage`,
  ~2230). The damage struct `ElementalDamageBonuses` (`game/gameplay/GameMechanics.h`) has fire, air, water, body, light,
  dark: **no earth and no energy.** Options: a small shared item-row column or flag family for an element and a min-max
  (shown on the item's card and in the attack range like the enchants), a flat `weapon_damage` with a flag per
  element, mapping Earth/Energy to an existing element, or dropping them.

### Places (for where the artifacts come from)

Quest and map sources: `assets_dev/worlds/xeen/source/quests/*.yml`, `devdocs/xeen/QUESTS.md`, `MAPS.md`,
`CHANGES_FOR_BUILT_MAPS.md` (held chest edits ART-1..4 for D-247), D-247 Q5 (`reviews/D247_DECISION.md`: how its 14 were
placed). All Xeen artifacts are Unique|NoRandom|NoShop and come only from fixed places: a quest give (global quest Lua,
no map rebuild) or a chest placed at the map's next scheduled rebuild (D-243: no forced rebuilds).

### Art, installer, paper doll, ground models

- Icons: originals 887x1774 or 1024x1536 (weapons), the Slayer Sword 793x1984. The installer `tools/xeen/armour_art.py`
  (+ `armour_art.yml`) fits each into an x2 inventory box per kind (`ICON_BOX`; D-247's: Wakazashi 64x258, Nunchakas
  120x258) and writes `assets_dev/worlds/xeen/icons_x2/xeen_item_<id>.png`. Engine icon sizes (x2 px) of the comparable
  engine weapons: two-handed axes 2haxe1 142x356, 2haxe3 104x532, 7item028 140x442; two-handed swords 2hsword1 122x434,
  2hsword2 120x464, item006 64x372; halberds and spears 100-114 x 552-576, spear1 18x576; longswords 80-90 x 368;
  staves staff1 42x426, staff2 38x574, staff3 154x576, item083 140x576; Iron Feather 7item218 72x378. The inventory is
  9 cells high (576 x2 px).
- In hand: a weapon draws its icon at the grip Equip X/Y (`gen_items.py scaled_grip`, the like-item's grip scaled to
  the picture, or a row's `grip: [x, y]`), checked on doll types 0-4 with engine captures (D-247: every Wakazashi and
  Nunchakas needed a hand-set grip).
- Ground models (`level_generation/props/items_xeen_claude/README.md`): body armour relief; ladder helms and boots Meshy
  Smart Topology untextured (5 credits each); the Wakazashi via Blender `auto_weapon` from the icon silhouette; then
  Codex paint + mask bake. Meshy so far 325 credits; lease limit 450 ("U-21, the user 2026-12-08: no cap, best
  result"). This delivery: 15 ladder pieces + 24 weapons + 10 artifacts + the Slayer Sword = 50 models. The Slayer Sword
  today uses the engine model of its skin item.

### Ids

The world's declared item range is 12000-12999 (`assets_dev/worlds/xeen/world.yml`). Used: 12600-12644 (ladder),
12700-12783 (accessories), 12800-12813 (artifacts), 12901-12999 (spellbooks). Sets 16-20 are fixed by U-20:
12645-12659. Free for the rest: 12784-12799 and 12814-12899 (and 12531-12539, 12544-12599). `gen_items.py` checks
sections by range (`ACCESSORY_ID_RANGE` 12700-12799, `OWN_ART_ARTIFACT_RANGE` 12800-12899).

## Questions

1. **Normal weapons (24):** for each line the equip slot (Weapon2 for all the contributor's "two-handed" ones? the
   engine's spears are Weapon1or2), like-item, value, tier and random weights (D-246's k = 1 for weapons?). Give the
   rule you use where no engine weapon has the same dice, and the full table.
2. **Three-Section Nunchakas:** Staff (the contributor's staff table, 2d4+3) or Mace (U-21's Nunchakas), and its name.
3. **Artifacts (10):** each one's effects as engine columns and flags; what to do with elemental damage ranges (Earth,
   Energy, Fire, Water, Poison) and insanity immunity (engine work or mapping, with names); rarity and value.
4. **Name collisions:** the new Wyrmfang against 12530 Wyrmfang (rename which, to what, and do the texts change); Inferno
   against the spell.
5. **Xeen Slayer Sword:** take the contributor's picture (own icon, grip, ground model) for 12500, or keep the Iron
   Feather skin; equip slot and stats unchanged?
6. **Where each artifact comes from** (quest give or a held chest at a named map's next rebuild), one source each.
7. **Ids** for the 24 weapons and the 10 artifacts (blocks of ten as D-247? leave room for the slings later).
8. **Installer and ground models:** the inventory box (x2 px) per weapon kind; the ground-model route per kind
   (relief, Blender `auto_weapon`, Meshy), and Meshy's credit total for this delivery.

## Answer format

For every question: DECISION / WHY / WHO ACTS / REVERSIBLE (yes/no, how), then one SUMMARY ROW for DECISIONS.md.
Concrete numbers and names, not ranges or "consider". Do not edit any file.

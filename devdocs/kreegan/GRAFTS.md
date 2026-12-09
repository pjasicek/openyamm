# Grafts

## Summary

- A Kreegan wears rings and an amulet. Everything else is a graft in one of six sockets, one graft of each kind.
- Kinds: Talons, Carapace, Sinew, Ganglion, Gland, Crown. Tiers: Soft, Hardened, Elder, Royal.
- Grafts are the engine's implant system, built for Hesper, with new rows and nine pieces of new engine work.
- A Spawn hatches with Grafting 1, Soft Talons and Soft Carapace. Grafting has levels, no ranks and no teacher.
- A graft grows once, after enough party kills, and each Grafting level makes its numbers stronger.
- 86 unique grafts: 30 from MM6's artifacts and relics, 56 from trophies. One way; uniques cannot be sold.
- Weapons and armour, gauntlets included, are sold to the Renderer. Rings and amulets are worn.
- Numbers are those of [BALANCE.md](BALANCE.md), "Final numbers". Ids come from IMPLEMENTATION.md.

## What the player sees

- **The graft panel.** On the character screen a button beside the jewellery button opens a picture of the body with
  six sockets (`assets_dev/engine/ui/gameplay/character.yml:1887-1955`, `:2067`). Only a Kreegan has it.
- **Fitting.** Drop a graft on the panel: it goes into its own socket and the old one comes back to the hand. Click a
  socket to take the graft out. Both are free and work anywhere, like any item: the engine has no check of place
  or price (`Party::fitImplant`, `takeImplant`, `game/party/Party.cpp:2090-2156`). The only limit is the socket.
- **Reading a graft.** Right-click shows what it gives now, what it gives when grown, its kills and the reader's
  Grafting level (`game/ui/GameplayPartyOverlayRenderer.cpp:6529-6592`).
- **Rings and amulet.** The usual jewellery panel: six rings, one amulet.
- **Grafting.** An ordinary skill, raised with skill points. Every Spawn has it at 1, which opens all six sockets.
  Each further level makes every graft's numbers a little stronger, up to level 50.
- **Growth.** Every kill credited to the party counts for every fitted graft of every living Kreegan. At its
  threshold a graft grows from stage I to stage II: a line of text, a sound, better numbers. A boss counts as ten
  kills. A defender who comes with a town's bell counts as none. The count stays in the graft when it is taken out
  or handed to another Kreegan.
- **Two words.** A *tier* is how well a graft was made and is a word (Soft, Hardened, Elder, Royal). A *stage* is
  how far it has grown and is a numeral the engine adds to the name: "Elder Carapace II".

## What the engine has today

Rules in force: `level_generation/projects/hesper_hive/concept/implants_ui/REDESIGN_20261126.md`
(`devdocs/hesper/IMPLANTS_SPEC.md` is the older design). Tests: `tests/ImplantTests.cpp`.

| Question | Answer | Where |
|---|---|---|
| Are sockets typed? | Yes: `cranial`, `cardiac`, `spinal`, `dermal`, `optic`, `neural`. A row names its socket and fits no other. All six open at skill level 1 | `game/party/ImplantSocket.h`; `Party.cpp:2090-2110`, `:2364` |
| What can a row carry? | Parts from a fixed list of 13, each a per cent: shares of the wearer's totals (statistics, hit points, spell points, armour class, fire resistance), recovery time, missile speed, reflection, frenzy, leech, statistic conversion | `game/tables/ItemTable.h:88-114` |
| What can it not carry? | Flat amounts, damage dice, other resistances, enchantments, skill bonuses, immunities. The item's `item_effects` row is loaded but never applied to a fitted implant | `Party.cpp:72-131`, `:10029-10094`, `:10196-10210` |
| The skill | Skill 48, no ranks (every class: Normal). A part gives base + per level × level, to level 50 | `game/tables/ClassSkillTable.cpp:352-362`; `ItemTable.h:124` |
| Growth | Two stages. Stage II at the row's `evolve_ii` kills, which may not be 0. The engine adds 1 per party kill; scripts add more | `Party.cpp:2166-2228`; `ItemTable.cpp:1398-1408`; `evt.CreditImplantKills`, `game/events/EventRuntime.cpp:10247` |
| How obtained | Scripts and placed chests only: never random loot, never random shop stock | `game/items/ItemGenerator.cpp:268`; `game/gameplay/HouseServiceRuntime.cpp:500` |
| Is it an item? | Yes: a row of the item table with equip stat `Implant`. Any shop that buys will buy it | `assets_dev/worlds/hesper/data_tables/items.txt`; `HouseServiceRuntime.cpp:1667` |
| Who sees the sockets? | Any character who has the skill or a fitted implant, once any mounted package brings an `implants` table. No race check exists. README wants Kreegans only: N8 | `Party.cpp:2356-2369`; `game/data/GameDataLoader.cpp:5078`; `tests/ImplantTests.cpp:322`, `:1446` |

With no engine work, only grafts made of the 13 parts are possible, and a share of armour class gives a naked body
almost nothing. Claws, flat armour class, resistances and every artifact power need the work in the last table.

## Graft kinds and sockets

Sockets stay typed, as the engine has them: one graft of each kind for each Kreegan.

| Kind | Gives | Engine socket (never shown) |
|---|---|---|
| **Talons** | Claw dice, and a bonus to attack and damage | `optic` |
| **Carapace** | Armour class | `dermal` |
| **Sinew** | Might, Endurance, Accuracy, Speed | `spinal` |
| **Ganglion** | Intellect, Personality, Luck, spell points | `neural` |
| **Gland** | Resistances | `cardiac` |
| **Crown** | One special power. No plain version | `cranial` |

- **Common**: plain numbers. Five kinds, four tiers. Bought, given or cut from beasts.
- **Crown**: a power. Four are given at the Molts, seven are sold.
- **Unique**: made from an artifact, a relic or a trophy. Numbers and often a power. Any kind.

## Common grafts

What a fresh one gives (BALANCE.md).

| | Soft | Hardened | Elder | Royal |
|---|---|---|---|---|
| Talons: claw dice; bonus to attack and to damage | 1d3; +1 | 2d3; +3 | 2d4; +6 | 3d4; +9 |
| Carapace: armour class | +8 | +18 | +32 | +50 |
| Sinew: Might, Endurance, Accuracy, Speed | +5 | +10 | +18 | +28 |
| Ganglion: Intellect, Personality, Luck; spell points | +5; +10 | +10; +25 | +18; +45 | +28; +75 |
| Gland: every resistance | +5 | +10 | +20 | +30 |
| Price in gold | 600 | 3,000 | 12,000 | 40,000 |
| Party kills to grow | 100 | 200 | 300 | 400 |
| On sale from | Act 1 | Act 2 | Act 3 | Act 4 |

| Rule | Common graft | Unique graft |
|---|---|---|
| Grown | × 1.5 | × 1.25 |
| Each Grafting level, to level 50 | + 2 % | + 1 % |
| Kills to grow | By tier | 500 |
| Never scaled | Claw dice, skill bonuses, powers | The same |

- The two multiply. Royal Carapace, grown, Grafting 10: 50 × 1.5 × 1.2 = 90.
- Claw dice replace the fixed 1 to 3 of an unarmed blow (`game/gameplay/GameMechanics.cpp:1366-1398`). A body
  with no Talons keeps 1 to 3. What Might and Unarmed add is in BALANCE.md and CLASSES.md.

## Crown grafts

A Crown follows the Unique column above: it grows at 500 kills, and its numbers are then × 1.25. Its powers never
scale, so a Crown that is only a power gains nothing.

| Crown | Gives | Grown | Price in gold |
|---|---|---|---|
| Warrior's Horns (First Molt) | +10 % hit points | +12.5 % | Given |
| Warlord's Horns (Second Molt) | +20 % hit points, hit point regeneration | +25 % | Given |
| Herald's Crest (First Molt) | +10 % spell damage, +20 spell points | +12 %, +25 | Given |
| Hierarch's Crest (Second Molt) | +20 % spell damage, +40 spell points, spell point regeneration | +25 %, +50 | Given |
| Regrowth Node (Act 2) | Hit point regeneration | Nothing | 8,000 |
| Mirror Scales (Act 2) | One physical missile in ten is sent back | Nothing | 8,000 |
| Venom Sac (Act 2) | 4 poison damage on a claw hit, poison immunity | 5 poison damage | 8,000 |
| Frenzy Knot (Act 2) | +10 % claw damage, −10 % hit points | +12 % claw damage | 8,000 |
| Leech Maw (Act 3) | 3 % of all damage dealt returns as hit and spell points | Nothing | 25,000 |
| Quickening Coil (Act 3) | Recovery 10 % shorter | Nothing | 25,000 |
| Ember Gullet (Act 3) | +15 % spell damage | +18 % | 25,000 |

- Damage per cents are whole numbers in the engine (`game/tables/ItemTable.cpp:502-504`) and round down.
- **Frenzy Knot** pays with a cost the engine has: a negative `max_health` part, as Hesper's Adrenaline Gland
  does (`game/tables/ItemTable.h:96`, `ItemTable.cpp:1376-1381`). The cost stays −10 % when the Knot grows. Its
  claw damage is the `melee_damage_pct` column (`GameMechanics.cpp:2850-2853`), applied by N1.

## Special effects available on grafts

| Effect | Status |
|---|---|
| Leech; recovery shorter by a per cent; reflection; faster spells; more or fewer hit points by a per cent | Existing parts `siphon`, `recovery`, `reflect`, `projectile_speed`, `max_health` |
| Flat statistics, hit points, spell points, armour class, resistances, attack, recovery ticks, regeneration | Existing `item_effects` columns; need N1 |
| Skill bonus; spell damage per cent; claw damage per cent | Existing columns `skill_bonuses`, `spell_damage_pct`, `melee_damage_pct`; need N1 |
| Life steal: heals 20 % of claw damage | Existing flag `Vampiric`; needs N1 |
| On a claw hit: reel, stun, fear, ignore armour one hit in five, halve armour, never miss | Existing flags `ReelOnHit`, `StunOnHit5`, `FearOnHit10`, `BypassArmorChance20`, `HalveTargetArmor`, `PerfectAccuracy`; need N1 |
| Half missile damage; more armour class against missiles or against spells | Existing flags `HalfMissileDamage`, `MissileArmor30`, `MagicArmor20`; need N1 |
| Immunity to poison, disease, fear, sleep, paralysis, stone, ageing, or every condition | Existing flags; need N1 |
| No harm from water | Existing flag `WaterWalking` (`Party.cpp:3429`); needs N1 |
| Claw dice | **New work (S)**, N2 |
| Poison, fire or lightning damage on a claw hit; double damage to one kind of monster | **New work (M)**, N3 |

- The on-hit flags are read from the character, not from a weapon (`GameMechanics.cpp:3252-3350`), so they work
  for claws once a graft can set them. Added damage and slaying are read from the weapon in hand
  (`game/items/ItemEnchantRuntime.cpp:2182-2256`, `:261`), so claws need N3.
- Not used: `KillOnHit10`. It kills one target in ten outright, bosses included (`GameMechanics.cpp:3315`).
- Not used: the `berserk` part. Its drain is a fixed 5 % of hit and spell points a second (`ItemTable.h:128`),
  made for bonuses of 55 % and more.
- No graft gives a ranged attack: that needs an item in the bow slot
  (`game/gameplay/GameplayActionController.cpp:552`).
- `spell_damage_pct` raises damage spells of every school (`game/party/PartySpellSystem.cpp:946`).
- **How enchantments are stored.** A standard enchantment ("of Might") is a row of
  `assets_dev/engine/data_tables/standard_item_enchants.txt`; the item holds the row number and a power. A special
  one ("Vampiric") is a row of `special_item_enchants.txt`; the item holds its id (`game/party/InventoryItem.h`).
  Artifact powers are code keyed by item id (`applyRareItemBonus`, `ItemEnchantRuntime.cpp:835`). The nearest
  data form is an `item_effects` row of flat columns and named flags (`game/tables/ItemTable.cpp:358-439`).
  Unique grafts use that.

## Unique grafts from artifacts

1. The socket follows what the power does, not what the item was: 7 Talons, 6 Sinew, 6 Ganglion, 4 Carapace,
   4 Crown, 3 Gland.
2. The numbers start from the engine's own for that artifact (`ItemEnchantRuntime.cpp:1267-1443`, `:805-833`,
   `:157-201`) and are cut to BALANCE.md's limits: Talons average at most 17 (9 if found in Act 2); added damage
   on a claw hit 5; Carapace +60; armour class on another kind +15; recovery 10 ticks; skill bonus +3.
   Statistics, hit points and spell points are not cut.
3. A weapon that becomes Talons strikes with its own dice. An armour piece keeps its armour class.
4. Drawbacks scale with the rest.

**Where MM6 puts them.** Five are fixed: Mordred in a chest in Dragoons' Keep (`6d10`); Excalibur in the stone in
Eel Infested Waters (`assets_dev/worlds/mm6/events/maps/oute1.lua:153`), for a character with 200 Might;
Guinevere, Igraine and Morgan in the obelisk chest in Dragonsand (`outb3.lua:249-278`). The other 25 only roll at
random: seven chest slots always hold one (`6t6`, `6t7`, `cd1`, `cd2`, two in `cd3`, `pyramid`; from the chest
records of the scene files), and treasure level 6 loot can roll one (`ItemGenerator.cpp:313-330`). No MM6 monster
drops one. MM7 and MM8 artifacts cannot drop on these maps: each rolls only in its own world
(`devdocs/LOOT_POOL.md:16-21`). One game sees about a dozen. The obelisks and their chest work as in MM6 (README),
and its three artifacts convert like any other.

DUNGEONS_MID.md asks for a graft from Mordred and DUNGEONS_LATE.md for one from Excalibur. They are the rows
below; there is no second graft.

| Item (id) | Graft | Kind | Effect as a graft |
|---|---|---|---|
| Mordred (2020) | Mordred's Fang | Talons | Claws 2d3 +5. Heals 20 % of claw damage |
| Thor (2021) | Thor's Knuckle | Talons | Claws 2d5 +11. +75 Might. Every hit reels the target |
| Conan (2022) | Conan's Rend | Talons | Claws 3d7 +5. +75 Might. Double damage to dragons and titans † |
| Excalibur (2023) | Excalibur's Edge | Talons | Claws 3d4 +9. +30 Might. Double damage to dragons |
| Merlin (2024) | Merlin's Root | Ganglion | +40 spell points, spell point regeneration, recovery 10 ticks shorter |
| Percival (2025) | Percival's Tendon | Sinew | +40 Speed, recovery 10 ticks shorter, claw hits add 5 fire damage † |
| Galahad (2026) | Galahad's Hide | Carapace | +60 armour class, +25 hit points, half damage from missiles |
| Pellinore (2027) | Pellinore's Shell | Carapace | +60 armour class, +30 Endurance, hit point regeneration |
| Valeria (2028) | Valeria's Gaze | Crown | +15 armour class, +30 Accuracy, half damage from missiles |
| Arthur (2029) | Arthur's Crest | Crown | +10 to all seven statistics, +25 spell points, +5 armour class |
| Pendragon (2030) | Pendragon's Veil | Crown | +30 Luck, +3 Disarm Trap, poison immunity, +13 armour class † |
| Lucius (2031) | Lucius' Stride | Sinew | +30 Speed, +15 armour class |
| Guinevere (2032) | Guinevere's Shade | Ganglion | +30 spell points, spell point regeneration, +3 Void † |
| Igraine (2033) | Igraine's Balm | Ganglion | +25 spell points, spell point regeneration, +3 Brood † |
| Morgan (2034) | Morgan's Ember | Ganglion | +20 spell points, spell point regeneration, +3 Hellfire † |
| Hades (2035) | Hades' Barb | Talons | Claws 3d3 +11. Hits add 5 poison damage. +20 Luck, +3 Disarm Trap. The wearer slowly loses hit points |
| Ares (2036) | Ares' Brand | Talons | Claws 2d4 +12. Hits add 5 fire damage. +25 fire resistance |
| Poseidon (2037) | Poseidon's Fury | Sinew | +20 Might, Endurance and Accuracy. −10 Speed, −10 armour class |
| Cronos (2038) | Cronos' Heart | Gland | +100 hit points, −50 Luck |
| Hercules (2039) | Hercules' Thew | Sinew | +50 Might, +20 Endurance, −30 Intellect |
| Artemis (2040) | Artemis' Spark | Talons | Claws 6d2 +8. Hits add 5 lightning damage. −10 to fire, air, water and earth resistance |
| Apollo (2041) | Apollo's Scale | Carapace | +52 armour class, +20 to every resistance, +20 Luck, −30 Endurance |
| Zeus (2042) | Zeus' Bulk | Carapace | +60 armour class, +50 hit points, +50 spell points, +50 Luck, −50 Intellect |
| Aegis (2043) | Aegis' Mirror | Crown | +15 armour class, cannot be turned to stone, half damage from missiles, +20 Luck, −20 Speed |
| Odin (2044) | Odin's Ward | Gland | +50 to fire, air, water and earth resistance, +10 armour class, −40 Speed |
| Atlas (2045) | Atlas' Burden | Sinew | +100 Might, +15 armour class, −40 Speed |
| Hermes (2046) | Hermes' Haste | Sinew | +100 Speed, +15 armour class, −40 Accuracy |
| Aphrodite (2047) | Aphrodite's Grace | Ganglion | +100 Personality, −40 Luck |
| Athena (2048) | Athena's Lobe | Ganglion | +100 Intellect, −40 Might |
| Hera (2049) | Hera's Calm | Gland | +50 hit points, +50 spell points, +50 Luck, −50 Personality |

† Changed in translation:

- Conan slew devils and dragons. Devils are the party's kin, so titans take their place.
- Percival's exploding arrows have no arrow to ride on. Its fire damage moves to the claws.
- Pendragon's Stealing bonus is dropped: no one trades with a Kreegan.
- Guinevere, Igraine and Morgan raised human schools. Light and Dark become Void; Body, Mind and Spirit become
  Brood; the four elements become Hellfire.

The six jewellery pieces (2032 to 2034, 2047 to 2049) can also simply be worn. Converting one frees a finger and
lets it grow, and for the first three it is the only way to get the school bonus.

## Unique grafts from trophies

1. A trophy is what a named boss drops, or a prize a quest names. It cannot be sold. The script puts it in the
   corpse (`evt.AddMonsterLoot`, `EventRuntime.cpp:11062`) or the chest already holds it.
2. The kind follows what the graft does, as for artifacts.
3. The numbers are the common graft of the boss's act, a little above it, usually with one power. The limits are
   those of the artifacts. Talons from Act 3 stay between Elder and Royal. A small boss gives a small graft:
   about the common graft of its act, with one small extra.
4. A boss who taught a skill a Kreegan can learn gives +3 to it.
5. Commanders, generals and the bosses listed in this table drop a trophy. Other named humans drop a ring or an
   amulet. A Master teacher who is in this table keeps his trophy.

Sources: TOWNS.md ("Trophies for GRAFTS.md", 24, and Archibald's Shard), the lists that end DUNGEONS_EARLY.md (8),
DUNGEONS_MID.md (9) and DUNGEONS_LATE.md (10), and the Four at Victory (4, BATTLES.md). The names in this table are
the reference for the other chapters.

| Act | Boss | Where | Trophy | Graft | Kind | Effect |
|---|---|---|---|---|---|---|
| 1 | Bram Holloway | New Sorpigal `oute3` | Holloway's Horn | Holloway's Call | Crown | Recovery 5 % shorter |
| 1 | Goblin chief | Goblinwatch `6d01` | Chief's Tusk | Chief's Brawn ‡ | Sinew | +8 Might, +5 Endurance |
| 1 | Queen Spider | Abandoned Temple `6d02` | Spider Queen's Heart (item 2101) | Broodmother's Gland ‡ | Gland | +5 to every resistance. Claw hits add 2 poison damage. Poison immunity |
| 1 | Damian, captain of the Dragoons | Dragoons' Caverns `6d06` | Captain's Gauntlet | Dragoon's Grip ‡ | Talons | Claws 1d4 +3. +5 Might |
| 2 | Albert Newton | Mist `oute2` | Newton's Prism | Newton's Facet | Ganglion | +10 Intellect and Personality, +25 spell points, +10 % spell damage |
| 2 | Captain Blake | Bootleg Bay `outd2` | Blake's Compass | Blake's Bearing | Crown | Water does not hurt the wearer. +10 Speed |
| 2 | Burton Rutherford | Darkmoor `outc3` | Rutherford's Spearhead | Rutherford's Lunge | Sinew | +10 Might, Accuracy and Speed. +8 to attack |
| 2 | Snergle, if killed | Snergle's Caverns `6d05` | Snergle's Axe (item 2118) | Snergle's Edge ‡ | Talons | Claws 2d3 +4. One hit in five ignores armour |
| 2 | Lieutenant Jarvis | Silver Helm Outpost `6d07` | Jarvis's Helm | Jarvis's Brow ‡ | Carapace | +18 armour class, +10 mind resistance |
| 2 | Fallen Defender | Hall of the Fire Lord `6d04` | Defender's Core | Defender's Core ‡ | Carapace | +20 armour class, +20 more against spells |
| 2 | None: the Evil Crystal, carried home | Temple of the Fist `6t2` | Evil Crystal | Hungering Shard ‡ | Crown | One claw hit in ten makes the target afraid. +10 Might |
| 2 | Abbot of the Sun | Temple of the Sun `6t4` | Abbot's Sun Disc | Abbot's Warmth | Gland | +10 to every resistance, +20 hit points |
| 2 | Rogue Leader | Shadow Guild `6d08` | Rogue Leader's Hand | Rogue's Sleight ‡ | Sinew | +12 Speed and Accuracy, +2 Disarm Trap |
| 2 | The Prince of Thieves, if killed | Free Haven Sewer `sewer` | The Prince's Signet | Prince's Luck ‡ | Crown | +20 Luck, +3 Merchant, +3 Disarm Trap |
| 2 | Ethric | Tomb of Ethric `6d14` | Ethric's Skull (item 2084) | Ethric's Skull | Ganglion | +12 Intellect and Personality, +35 spell points, +3 Meditation |
| 2 | None: a chest | Blackshire `outb2` | Lord Kilburn's Shield (item 2119) | Kilburn's Crest ‡ | Carapace | +24 armour class, +15 Endurance |
| 3 | None: a chest | Corlagon's Estate `6d11` | Crystal of Terrax (item 2077) | Shard of Terrax ‡ | Gland | +20 to every resistance, +15 more to fire, +3 Hellfire |
| 3 | Corlagon, if broken | Corlagon's Estate `6d11` | Corlagon's Phylactery | Corlagon's Phylactery ‡ | Ganglion | +60 spell points, spell point regeneration |
| 3 | None: Marcus opens the vault | Gharik's Forge `6d18` | Hourglass of Time (item 2053) | Hourglass Heart ‡ | Sinew | +18 Speed and Accuracy, recovery 10 ticks shorter |
| 3 | Loretta Fleise | Silver Cove `outd1` | Fleise's Oaken Circlet | Fleise's Wreath | Crown | Hit point and spell point regeneration. +20 Endurance |
| 3 | Jasper Rice | Silver Cove `outd1` | Rice's Staff Cap | Rice's Cudgel | Talons | Claws 2d4 +6. One hit in twenty stuns |
| 3 | Thane Roper | Silver Cove `outd1` | Roper's Circlet | Roper's Quiet | Ganglion | +18 Intellect and Personality, +45 spell points. Cannot be made afraid |
| 3 | Revee Botania | Silver Cove `outd1` | Botania's Heartstone | Botania's Stonehide | Carapace | +34 armour class, +40 hit points, +20 earth resistance |
| 3 | Anthony Stone | White Cap `outc1` | Stone's Sunburst | Stone's Mercy | Gland | +20 to every resistance, +3 Brood |
| 3 | Erik Von Stromgard | Castle Stromgard `outc1` | Stromgard's Quiver Ring | Stromgard's Cinder | Sinew | +18 Accuracy and Speed. Claw hits add 5 fire damage |
| 3 | Guy Hampton | Blackshire `outb2` | Hampton's Edge | Hampton's Draw | Talons | Claws 2d5 +6. +10 to attack |
| 3 | Desmond Weller | Kriegspire `outb1` | Weller's Eye | Weller's Sight | Sinew | +25 Accuracy, +10 Speed, +3 Perception |
| 3 | Ki Lo Nee | Eel Infested Waters `oute1` | Ki Lo Nee's Lantern | Ki Lo Nee's Glow | Gland | +30 to mind, body and spirit resistance. Cannot be put to sleep |
| 3 | Kergmond the Warlord | Warlord's Fortress `6d16` | Kergmond's Gauntlet | Warlord's Gauntlet ‡ | Talons | Claws 2d6 +6. +15 Might |
| 3 | Werewolf Leader, if killed | Lair of the Wolf `6d17` | Pearl of Putrescence (item 2078) | Wolf's Blood | Gland | +20 to every resistance. Hit point regeneration |
| 3 | Sir Aldous Harrow | Devil Outpost `zdwj02` | Harrow's Gorget | Harrow's Collar ‡ | Carapace | +32 armour class, +15 Might |
| 3 | The Hermit on the Mountain | The Hermit's Hut, Kriegspire `outb1` | Hermit's Weatherglass | Hermit's Frost ‡ | Gland | +15 to every resistance, +25 more to air and water |
| 3 | Agar, if he yields | Agar's Laboratory `6d19` | None: he grows it | Agar's Eye ‡ | Ganglion | +18 Intellect and Personality, +40 spell points. Cannot be turned to stone |
| 3 | Lurch, if killed | Castle Kriegspire `cd3` | Lurch's Horn | Lurch's Horn ‡ | Sinew | +35 Might, +25 Endurance, −15 Intellect |
| 3 | Magister Orlan Thrace | Castle Alamos `cd1` | Thrace's Signet | Thrace's Study ‡ | Ganglion | +15 Intellect and Personality, +40 spell points, +2 Learning |
| 3 | Lich King, if the Book is kept | Castle Darkmoor `cd2` | Phylactery Shard | Phylactery Shard ‡ | Carapace | +36 armour class. Immune to poison, disease and ageing |
| 3 | Longfang Witherhide | Dragon's Lair `zddb01` | Dragon Claw (item 2075) | Witherhide's Claw ‡ | Talons | Claws 3d4 +6. Hits add 5 fire damage. +20 fire resistance |
| 4 | Su Lang Manchu | Paradise Valley `outa2` | Manchu's Black Pearl | Manchu's Dark | Ganglion | +25 Intellect and Personality, +60 spell points, +3 Void |
| 4 | Osric Temper | Free Haven `outc2` | Temper's Gauntlet | Temper's Fist | Crown | Every claw hit reels the target. +25 Might |
| 4 | Winston Historian | Free Haven `outc2` | The Historian's Pommel | The Historian's Flurry | Talons | Claws 3d4 +9. Recovery 10 ticks shorter |
| 4 | Forrest Suthers | Free Haven `outc2` | Suthers' Plate | Suthers' Wall | Carapace | +60 armour class, +30 more against missiles |
| 4 | Zodahn Delphi | Free Haven `outc2` | Delphi's Storm Glass | Delphi's Storm Gland | Gland | +40 air resistance, +20 fire, water and earth. Cannot be paralysed |
| 4 | Chadwick Blackpoole | Free Haven `outc2` | Blackpoole's Spur | Blackpoole's Gallop | Sinew | +40 Speed, +20 Accuracy |
| 4 | The Earl of Grey | Castle Ironfist `outd3` | Grey's Medal | Grey's Spine | Sinew | +40 Might, +25 Endurance, +3 Bodybuilding |
| 4 | Helen Teal | Castle Ironfist `outd3` | Teal's Bowstring | Teal's Aim | Crown | Claws never miss |
| 4 | Ansel Thorne | Castle Ironfist `outd3` | Thorne's Focus | Thorne's Well | Ganglion | +100 spell points, spell point regeneration |
| 4 | Bishop Iquisitorio | Castle Ironfist `outd3` | The Bishop's Censer | The Bishop's Breath | Crown | Cannot be given any condition |
| 4 | Wilbur Humphrey | Castle Ironfist `outd3` | The Regent's Seal | The Regent's Mandate | Gland | +40 to every resistance, +50 hit points |
| 4 | Q | Temple of the Snake `6t8` | Horn of Ros (item 2055) | Horn of Ros | Crown | The target's armour class counts as half. +3 Identify Monster |
| 4 | None: Archibald's statue, if shattered | King's Library, Castle Ironfist `outd3` | Archibald's Shard | Archibald's Shard ‡ | Carapace | +50 armour class, +20 more against spells. Cannot be turned to stone |
| 4 | Captain Varga and Goliath | Caves of the Dragon Riders `6d20` | Goliath's Gland | Goliath's Gland ‡ | Gland | +30 to every resistance. Claw hits add 5 poison damage. Poison immunity |
| 4 | None: one of the twelve blasters | Control Center `sci-fi` | Blaster (item 1666) | Ancients' Lens ‡ | Crown | One physical missile in three is sent back at its shooter. The wearer's spells fly half again as fast |
| 5 | Zoltan | The siege `outa1`, `hive` | Zoltan's Blade | Zoltan's Charge | Talons | Claws 2d6 +10. +30 Might and Endurance. Recovery 10 ticks shorter |
| 5 | Roderick | The siege `outa1`, `hive` | Roderick's Shield | Roderick's Dome | Carapace | +60 armour class, +20 more against spells. Half damage from missiles |
| 5 | Serena | The siege `outa1`, `hive` | Serena's Beads | Serena's Vigil | Gland | +35 to every resistance, +3 Brood. Spell point regeneration |
| 5 | Alexis | The siege `outa1`, `hive` | Alexis's Staff | Alexis's Storm | Ganglion | +30 Intellect and Personality, +80 spell points, +15 % spell damage |

‡ A quest names it as its reward, so it costs no fee (README). Every other trophy pays the fee of its act.

By kind: 8 Talons, 9 Carapace, 9 Sinew, 9 Ganglion, 11 Gland, 10 Crown. With the artifacts: 15 Talons, 13 Carapace,
15 Sinew, 15 Ganglion, 14 Gland, 14 Crown.

What differs from what the other chapters asked for, and why:

- **Holloway's Horn** was a haste once a day and **the Bishop's Censer** a cure once a day. A graft cannot be
  used like a wand, so both are always on.
- **Newton's Prism** raises all spell damage: the engine has no bonus for one school. Hellfire is the school
  it serves.
- **Ki Lo Nee's Lantern**: the engine has no Light resistance.
- **Teal's Bowstring** was "spells never miss". Spells do not roll to hit, so it is the claws.
- **Stone's Sunburst** and **Manchu's Black Pearl** make Brood and Void stronger through the skill, +3.
- **Hungering Shard**: no flag weakens a target. Fear is the nearest.
- **Hermit's Weatherglass**: the engine's cold is Water resistance; the storm adds Air.
- **Ancients' Lens** was a ranged energy attack. No graft gives one, so the Lens is two parts the engine has,
  `reflect` and `projectile_speed` (Hesper's Mirror Carapace and Kinetic Coil,
  `assets_dev/worlds/hesper/data_tables/implants.txt`). It needs no engine work.

## Where grafts come from

**By act** (BALANCE.md). The Queen's one special reward is a tier ahead of the Fleshwright.

| Act | The Fleshwright sells | Quest rewards | Story |
|---|---|---|---|
| 1 | Soft | Soft; one Hardened from the Queen | First Molt: Warrior's Horns or Herald's Crest |
| 2 | Hardened; four Crowns at 8,000 | Hardened; one Elder, see below | |
| 3 | Elder; three Crowns at 25,000 | Elder; one Royal, see below | Second Molt: Warlord's Horns or Hierarch's Crest |
| 4 | Royal | Royal | |
| 5 | Royal | Royal, or one free conversion | |

- A reward is written `Graft: Elder Carapace`. A unique graft is written by its name in this chapter.
- At most 8 common grafts are quest rewards in one act.
- The Elder graft of Act 2 is for bringing Prince Nicolai home from the second meeting with the Four. The Royal
  graft of Act 3 is for keeping the fourth crystal. Each is of the kind the party chooses (BATTLES.md).
- A graft the Queen gives as a quest reward is ready to fit and costs nothing (README).

**The Fleshwright's shop.** No house type can sell implants: random shop stock and random loot both refuse them
(`HouseServiceRuntime.cpp:500-504`, `ItemGenerator.cpp:268-270`). The fixed-stock tables do not: a `vendor_stock`
row is refused only for a `NoShop` flag, an artifact or relic, tier 7 or a set
(`game/tables/HouseTable.cpp:1229-1259`), and a row can wait for a number of story objectives (`min_objectives`,
`HouseTable.cpp:1018`; the `objectives` list of `world.yml`, `game/content/ContentManifest.cpp:471`). The cheapest
form: one `vendors` row with an existing stock profile and the `Ledger` list view, commons in the `standard` lane,
Crowns in the `special` lane. No new profile, shelf or art. **New work (S)**, N6.

The world's `objectives` list is the four act starts in order: Act 2, 3, 4 and 5 begin (STORY.md, "What starts
each act"). SPELLS.md uses the same list.

| Objectives done | On sale |
|---|---|
| 0, from the start | Soft |
| 1, Act 2 has begun | Hardened; the four Crowns at 8,000 |
| 2, Act 3 has begun | Elder; the three Crowns at 25,000 |
| 3, Act 4 has begun | Royal |

**Drops.** The engine never rolls a graft as loot, so drops are a script on the kill, as in Hesper
(`assets_dev/worlds/hesper/events/common/hesper_common.lua:293-345`). Only beasts and monsters give grafts, not
humans, undead, elementals or machines. One kill in 60 gives a common graft of a random kind, of the tier on sale
in that act. After four in one act the chance is one in 240.

**Conversion.** A dialogue topic of the Fleshwright. The script checks for the item, takes the gold, removes the
item and gives the graft (`evt.PartyMemberHasItem`, `evt.RemovePartyMemberItem`, `evt.GivePartyMemberItem`,
`EventRuntime.cpp:11114-11120`). The MAW Workbench cannot do it: its Crafting tab exists only when a ruleset
declares operations, and Standard declares none (`devdocs/maw/CRAFTING_BENCH_DESIGN.md:21`, `:162`).

| Converted | Fee in gold | Or sold to the Renderer for |
|---|---|---|
| Artifact | 15,000 | 5,000 |
| Relic | 20,000 | 7,500 |
| Trophy of Act 1, 2, 3, 4 or 5 | 300, 1,500, 6,000, 20,000, 20,000 | Cannot be sold |

- One way: the item is destroyed. An artifact or relic may be sold instead.
- No fee for a trophy that a quest names as its reward (‡ in the trophy table).
- Each artifact converts once. A second copy can only be sold.
- A unique graft has no price, is never stocked and cannot be sold (N7).

**Removal and swapping.** Free, anywhere, at once. A graft in the pack gives nothing and does not grow. It keeps
its kills and can be handed to another Kreegan. Common and Crown grafts sell to the Renderer like any item.

## Ordinary loot

| The party finds | What happens |
|---|---|
| Weapons, bows, wands, shields, armour, helmets, belts, cloaks, boots, gauntlets | Cannot be worn. Sold to the Renderer: a house that buys takes every item that has a value (`HouseServiceRuntime.cpp:1667-1681`) |
| Rings (six) and an amulet (one) | Worn. Useful enchantments: statistics, hit points, spell points, armour class, resistances, "of Dodging", "of the Fist" (Unarmed), "of Protection", "of the Gods", immunities, "of Regeneration", "of Mana", "of Shielding", "of Power" |
| Rings of a human school ("of Fire Magic") | Do nothing for a Kreegan. Sold |
| Artifacts and relics | Converted or sold. Jewellery ones may be worn |
| Trophies | Converted |

**The paperdoll type.** What a body may wear is a row of `assets_dev/engine/data_tables/doll_types.txt` with seven
switches: Bow, Armor, Helm, Belt, Boots, Cloak, Weapon. Type 5, the dragon, has all seven off.
`isRestrictedByDollType` (`GameMechanics.cpp:894-937`) checks only those seven, so rings, amulets and gauntlets all
pass type 5. The Kreegan row needs all seven off and an eighth switch for gauntlets. **New work (S)**, N5.

## Data layout

The rows go in the campaign's package, `assets_dev/worlds/kreegan/data_tables/`, with item ids from its range
14000 to 14999 (IMPLEMENTATION.md): about 165, `K` below being the first. The formats are Hesper's, in
`assets_dev/worlds/hesper/data_tables/`.

| Table | Rows | Notes |
|---|---|---|
| `items` | 117 grafts (20 common, 11 Crown, 30 from artifacts, 56 from trophies) and 45 new trophies | Equip stat `Implant`, skill group `Misc`. `Not identified name` is the kind ("Carapace Graft"). `Value` is the price. Talons: `Mod1` dice, `Mod2` bonus, as a weapon (N2). Flags: common and Crown `NoRandom`; uniques `NoRandom\|NoShop\|NoSell` |
| `item_effects` | One for each graft with flat numbers or flags | Existing columns. Applied to a fitted graft by N1 |
| `implants` | One for each part of each graft | Socket, part, growth kills, sounds. The `maw_` columns stay empty |
| `vendors`, `vendor_stock` | One vendor; 27 stock rows | `min_objectives` 0 to 3 |
| Lua data | Three lists | Artifact id to graft id; trophy id to graft id and fee; which monsters give drops |

**How to read an `implants` row.** One row is one part of one graft. After the item id come the socket, the part,
then four numbers: the per cent at stage I and what each Grafting level adds to it, and the same two for stage II.
The last number is the kills that grow the graft. So `optic flat 100 2 150 3 300` is a part in the Talons socket:
100 % plus 2 % for each Grafting level; grown, at 300 kills, 150 % plus 3 %.

`flat` is the one new part name (N1): "this graft gives its `item_effects` row at this per cent". Skill bonuses and
flags are given whole. Every other part is one of the engine's 13 (`game/tables/ItemTable.h:88-114`).

```text
# implants: item_id socket effect base_i per_level_i base_ii per_level_ii ... evolve_ii
K+2    optic    flat    100  2     150  3      300    # Elder Talons (dice 2d4 in items Mod1)
K+7    dermal   flat    100  2     150  3      300    # Elder Carapace
K+24   cranial  siphon  3    0     3    0      500    # Leech Maw: works today
K+40   optic    flat    100  1     125  1.25   500    # Mordred's Fang

# item_effects: only the columns that are not empty
K+7    armor_class 32
K+40   melee_attack 5, melee_damage 5, effect_flags Vampiric
```

## New engine work

| Id | Item | Size | Where | Why |
|---|---|---|---|---|
| N1 | Part `flat`: a fitted graft applies its `item_effects` row, numbers scaled by stage and Grafting; negative numbers allowed; lines in the inspect popup. Its statistics count as worn-item bonuses, so Sinew's Endurance counts for Master Bodybuilding | **M** | `Party.cpp:72-131`, `:10196-10210`; `ItemTable.h:88`; loader `ItemTable.cpp:1273`; popup `GameplayPartyOverlayRenderer.cpp:6529`; `game/gameplay/MasteryTeacherDialog.cpp`; `tests/ImplantTests.cpp` | Today's parts are shares of totals. A body with no armour has nothing to multiply |
| N2 | Claw dice: an unarmed blow uses the fitted Talons' dice and bonus | **S** | `GameMechanics.cpp:1366-1398` | Unarmed damage is a fixed 1 to 3. The rest of the claw rule is IMPLEMENTATION.md's E6 |
| N3 | Claw hits take added damage and slaying from every fitted graft | **M** | `forEachAttackWeapon`, `ItemEnchantRuntime.cpp:2182-2256`, `:261` | Poison, fire, lightning and slaying are read only from a weapon in hand |
| N4 | Names and art from the package: skill shown as Grafting, six socket names, "graft" in status and popup texts, the panel's body picture | **S** | `game/party/SkillData.cpp:310`; `ImplantSocket.h:29`; `character.yml:1887` | The names are code and say "Implants", "Optic" |
| N5 | Doll type with a gauntlets switch, and the Kreegan row | **S** | `doll_types.txt`; `game/tables/CharacterDollTable.cpp:162-188`; `GameMechanics.cpp:894` | Gauntlets pass every doll type today. The same item as IMPLEMENTATION.md's E5 |
| N6 | The Fleshwright as a fixed-stock vendor, cheapest form: a headless scenario that buys a graft from a `Ledger` vendor and fits it, and what it shows to be missing | **S** | `HouseTable.cpp:158-185`, `:961-1020`; `HouseServiceRuntime.cpp:991-1058` | Never tried with implants. A lane with `min_objectives` shows one page of the earned rows for each restock, so the page must hold all 20 commons |
| N7 | A `NoSell` item flag | **S** | `HouseServiceRuntime.cpp:1667-1681` | Value 0 would also make a graft a quest item (`game/rules/ItemRules.cpp:356-362`) |
| N8 | Sockets by race. An `implants` table may name a race. Its rows fit only that race, and for that race the panel, the button and the skill show by race. For every other character these rows do not exist, so Hesper's implants and a normal MM6 game are untouched | **S** | `Character::showsImplantSockets`, `implantSocketOpen`, `Party.cpp:2356-2369`; `fitImplant`, `:2090`; `GameDataLoader.cpp:5078`; `SkillData.cpp:195`; `ClassSkillTable.cpp:352` | Implants are switched on for the whole game by any mounted package. Replaces IMPLEMENTATION.md's E10 |
| N9 | A kill that gives no experience gives no graft growth | **S** | `game/indoor/IndoorWorldRuntime.cpp:16480`; `game/outdoor/OutdoorWorldRuntime.cpp:19745` | Bell defenders must not grow grafts (BALANCE.md). Every party kill counts today |

Not engine work: the conversion topics, the drop script, the item rows, about 165 icons.

## Open questions

None. Two things the lead settled last:

- A Crown takes the whole Unique column, the + 1 % for each Grafting level included. A grown Hierarch's Crest at
  Grafting 50 gives +37 % spell damage; that is the reward for fifty levels of the skill.
- The Shard of Terrax stays: at the Hierarch Molt the Queen keeps the mind in the crystal and hands the stone
  back as this graft (DUNGEONS_MID.md, "The Mind in the Crystal").

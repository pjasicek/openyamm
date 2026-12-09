# Balance

The numbers of the Kreegan campaign. Everything is for Standard rules, a party of four, no buff spells on either
side. The section "Final numbers" is what the other chapters copy; the sections after it say how each number was
reached.

## Summary

- "Final numbers" settles every number the chapters share; where a chapter differs, this file wins (README.md).
- With every monster hostile, kills alone end Acts 1–4 at levels 12, 26, 56 and 70; the bands follow that.
- Claws: the Talons carry the dice, no class has its own, and Unarmed adds its level once up to Master.
- A claw hit is 99–126 % of a sword hit at the five checkpoints and recovers like a one-handed sword.
- Toughness is 10 and 12 hit points a level plus flat Carapace: 70–100 % of a plate Knight from level 30.
- Hellfire keeps Fire's numbers; Mend heals 5 + 3 / 5 / 7 / 9 a point because the hit point pools are bigger.
- A typical party spends 80–99 % of each act's income; Royal grafts at 40,000 keep gold short in Act 4.
- Town bosses have 500–14,000 hit points; the Four have 400–12,000 at levels 20, 35, 55 and 80.

## Final numbers

### Act bands

Each act's level band, the event that begins it (STORY.md, "What starts each act"), the class, and what goes on
sale when it begins.

| Act | Levels | Begins when | Class | Fleshwright sells | Keeper of Whispers sells |
|---|---|---|---|---|---|
| 1 | 1–12 | The party hatches | Spawn | Soft grafts | Basic books |
| 2 | 12–28 | The first character takes the first Molt | Warrior or Herald | Hardened grafts; four Crowns | Expert books |
| 3 | 28–55 | The second meeting with the Four ends | Warlord or Hierarch from the second Molt, at about level 40 | Elder grafts; three more Crowns | Master and Grandmaster books; a Grandmaster book needs a Hierarch to read it |
| 4 | 55–70 | The defence of the fourth crystal ends | Warlord or Hierarch | Royal grafts | Nothing new |
| 5 | 70 and up; the game ends at 73–81 | The party takes the Queen's topic "Let them come" | Warlord or Hierarch | Nothing new | Nothing new |

### Classes

Rows for `class_multipliers.txt`; starting statistics stay as CLASSES.md has them (Might and Speed 14/30).

| Class | Base HP | HP per level | Base SP | SP per level | Claw dice of its own | Training tier |
|---|---|---|---|---|---|---|
| Spawn | 35 | 4 | 10 | 2 | None | 1 |
| Warrior | 35 | 10 | 10 | 2 | None | 2 |
| Warlord | 35 | 12 | 10 | 2 | None | 3 |
| Herald | 35 | 4 | 10 | 4 | None | 2 |
| Hierarch | 35 | 5 | 10 | 5 | None | 3 |

The claw, the same rule for all five classes.

| Part | Value |
|---|---|
| Dice and bonus | The fitted Talons' (a body with no Talons keeps the engine's 1–3) |
| Might | The statistic's bonus, as the engine has it |
| Unarmed, damage | Skill level × 0 / 1 / 1 / 2 at Normal / Expert / Master / Grandmaster (the engine has 0 / 1 / 2 / 2) |
| Unarmed, attack | Skill level × 1 / 1 / 2 / 2, as the engine has it; the Talons' bonus adds to attack too |
| Armsmaster | No damage. Attack × 0 / 1 / 1 / 2, as the engine has it |
| Recovery | 90 ticks − Speed bonus − Unarmed level from Expert − Armsmaster level (twice that at Grandmaster); never under 30. This is a one-handed sword's rule (CLASSES.md); the engine's unarmed blow starts from 60 |
| Grandmaster Unarmed | Evades Unarmed level % of melee hits, as the engine has it |

The skill caps the numbers depend on (B Basic, E Expert, M Master, G Grandmaster); all other caps are CLASSES.md's.

| Skill | Spawn | Warrior | Warlord | Herald | Hierarch |
|---|---|---|---|---|---|
| Unarmed | E | M | G | E | E |
| Dodging | E | M | M | E | E |
| Armsmaster | B | M | G | B | B |
| Bodybuilding | E | M | M | E | M |
| Meditation | E | E | M | M | G |
| Hellfire, Brood, Void | B | E | E | M | G |

### Checkpoints

Warrior path: the skills its points buy, the graft tier of its act, the Molt Crown counted fresh, and rings worth
0 / 4 / 12 / 18 / 24 armour class and 0 / 0 / 0 / 3 / 5 claw damage.

| Level | Class | Skills | Grafts | Claw hit | Share of the sword hit | Attack | Recovery | Damage per second, share of the Knight | Armour class | Hit points | Toughness, share of the Knight |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | Spawn | Unarmed 4 E, Dodging 4, Grafting 1 | Soft Talons, Soft Carapace | 12 | 109 % | 8 | 1.42 s | 157 % | 13 | 67 | 69 % |
| 15 | Warrior | Unarmed 7 M, Dodging 7 M, Bodybuilding 4 E, Grafting 3 | Hardened; Warrior's Horns | 20 | 119 % | 22 | 1.33 s | 137 % | 47 | 346 | 194 % |
| 30 | Warrior | Unarmed 11 M, Dodging 10 M, Bodybuilding 7 M, Armsmaster 4 E, Grafting 5 | Elder; Warrior's Horns | 31 | 99 % | 40 | 1.15 s | 123 % | 83 | 676 | 70 % |
| 50 | Warlord | Unarmed 15 G, Dodging 13 M, Bodybuilding 8 M, Armsmaster 10 G, Grafting 8 | Royal; Warlord's Horns | 60 | 120 % | 69 | 0.78 s | 128 % | 123 | 1,237 | 85 % |
| 70 | Warlord | Unarmed 19 G, Dodging 17 M, Bodybuilding 10 M, Armsmaster 11 G, Grafting 10 | Royal, grown; Warlord's Horns | 78 | 126 % | 86 | 0.67 s | 117 % | 174 | 1,626 | 100 % |
| 5 / 15 / 30 / 50 / 70 | Knight, sword and shield | | | 11 / 17 / 31 / 50 / 61.5 | Limit 130 % | 7 / 21 / 34 / 58 / 71 | 1.98 / 1.52 / 1.37 / 0.80 / 0.58 s | | 23 / 49 / 97 / 156 / 187 | 75 / 175 / 441 / 747 / 963 | |

Herald path: the same for a character whose points go into the three schools; its Talons are one tier behind,
and spell damage includes the Crest, counted fresh.

| Level | Class | Skills | Grafts | Spell points | Main spell, damage | Mend | Claw hit | Armour class | Hit points |
|---|---|---|---|---|---|---|---|---|---|
| 5 | Spawn | Hellfire 4, Brood 3, Meditation 3 | Soft Talons, Carapace, Ganglion | 46 | Hell Bolt, 8 | 14 | 4 | 12 | 59 |
| 15 | Herald | Hellfire 7 E, Brood 6 E, Void 4 E, Meditation 4 E, Dodging 3, Grafting 3 | Hardened Carapace and Ganglion; Herald's Crest | 172 | Fire Orb, 27 | 35 | 7 | 29 | 107 |
| 30 | Herald | Hellfire 10 M, Brood 9 M, Void 7 M, Meditation 7 M, Dodging 4 E, Grafting 5 | Elder Carapace and Ganglion; Herald's Crest | 316 | Black Sun, 63 | 68 | 14 | 61 | 175 |
| 50 | Hierarch | Hellfire 14 G, Brood 12 G, Void 10 G, Meditation 10 G, Dodging 6 E, Grafting 8 | Royal Carapace and Ganglion; Hierarch's Crest | 682 | Cremate, 152 | 113 | 19 | 96 | 320 |
| 70 | Hierarch | Hellfire 18 G, Brood 15 G, Void 12 G, Meditation 12 G, Dodging 8 E, Bodybuilding 5 E, Unarmed 4 E, Grafting 10 | Royal Carapace and Ganglion, grown; Hierarch's Crest | 890 | Cremate, 191 | 140 | 28 | 139 | 480 |
| 5 / 15 / 30 / 50 / 70 | Sorcerer; Cleric's Heal | | | 45 / 102 / 261 / 559 / 727 | 8 / 28 / 76 / 143 / 175 | 13 / 26 / 45 / 75 / 95 | | | Sorcerer 131 / 197 / 260 from level 30 |

### Grafts

Common grafts: what a fresh one gives, its price, and the party kills that grow it.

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

Growth and the Grafting skill; the two multiply.

| Rule | Common graft | Unique graft | Crown graft |
|---|---|---|---|
| Grown | × 1.5 | × 1.25 | × 1.25; a Crown that is only a power gains nothing |
| Each Grafting level, to level 50 | + 2 % | + 1 % | Nothing |
| Kills to grow | By tier, above | 500 | 500 |
| Never scaled | Claw dice, skill bonuses, powers | The same | Powers |
| Example | Royal Carapace, grown, Grafting 10: 50 × 1.5 × 1.2 = 90 | A +60 Carapace, grown, Grafting 10: 60 × 1.25 × 1.1 = 82 | Warlord's Horns, grown: +25 % hit points. Venom Sac, grown: 5 poison. Regrowth Node: no change |

Crown grafts: the four given at the Molts and the seven the Fleshwright sells.

| Crown | Gives | Price |
|---|---|---|
| Warrior's Horns (first Molt) | +10 % hit points | Given |
| Warlord's Horns (second Molt) | +20 % hit points, hit point regeneration | Given |
| Herald's Crest (first Molt) | +10 % spell damage, +20 spell points | Given |
| Hierarch's Crest (second Molt) | +20 % spell damage, +40 spell points, spell point regeneration | Given |
| Regrowth Node, Mirror Scales (Act 2) | As GRAFTS.md | 8,000 |
| Venom Sac (Act 2) | 4 poison damage on a claw hit, poison immunity | 8,000 |
| Frenzy Knot (Act 2) | +10 % claw damage; the drain as GRAFTS.md | 8,000 |
| Leech Maw (Act 3) | As GRAFTS.md | 25,000 |
| Quickening Coil (Act 3) | Recovery 10 % shorter | 25,000 |
| Ember Gullet (Act 3) | +15 % spell damage | 25,000 |

Limits for unique grafts from artifacts, relics and trophies, and what they cut from the engine's own values.

| What | Limit | Cut |
|---|---|---|
| Talons: average of dice and bonus | 17 (Royal is 16.5); 9 if found in Act 2 | Thor 2d5 +14 → 2d5 +11. Conan 3d7 +14 → 3d7 +5. Excalibur 3d4 +15 → 3d4 +9. Hades 3d3 +18 → 3d3 +11. Ares 2d4 +16 → 2d4 +12. Artemis 6d2 +15 → 6d2 +8. Mordred 2d3 +10 → 2d3 +5. Snergle's Edge: 2d3 +4 |
| Added element damage on a claw hit | 5; 2 in Act 1 | Hades 20, Ares 30, Artemis 20, Percival 20 → 5 |
| Carapace: armour class | +60 | Pellinore 86, Zeus 74, Galahad 64 → 60 |
| Armour class on a graft of another kind | +15 | Aegis 32, Valeria 20, Hermes 20, Atlas 18, Lucius 17 → 15 |
| Shorter recovery | 10 ticks | Merlin 20, Percival 20 → 10 |
| Skill bonus | +3; never Unarmed, Armsmaster or Grafting | Guinevere, Igraine, Morgan +5 → +3. A teacher's trophy: +2 or +3 |
| Statistics, hit points, spell points | None needed | +75 and +100 stay: +100 Might is 4 or 5 damage. Cronos' +100 hit points stays |

### Spells

The spell numbers this file sets or confirms; every other number is SPELLS.md's, and Hellfire keeps the damage
rows of Fire.

| Spell | Final |
|---|---|
| Hell Bolt | Fire Bolt's copy: 1–3 Fire per point for 2 spell points. Its damage per spell point is 3.4 times Cremate's, which is accepted for the cheap single-target bolt |
| Cinders | Three cinders at every rank, each 2 + 1 per point, for 6 spell points; not Sparks' 3 / 5 / 7 / 9 pieces |
| Mend | 5 + 3 per point (5, 7, 9 by rank); 2 spell points |
| Brood Tide | 15 + 9 per point; 30 spell points |
| Broodlings of Hatch | Level 15 / 23 / 38 with 67 / 121 / 258 hit points and hits of 2D4 / 3D6+3 / 4D8+7 by rank; not the Devil rows |
| Soar | Void, Expert, 8 spell points, 1 hour per point; outdoors only; the whole party flies |
| Hold on a named boss or one of the Four | The engine's `boss` rule, not half of Hold's 3 minutes per point: 2.4 seconds a cast at Master and 3 at Grandmaster, shorter on each recast within 20 seconds, then none for a while. At most 14 seconds of a 30 to 45 second fight, for 12 to 15 casts |

### Prices

One list for the whole campaign; "value" is the item's value in `items.txt`.

| What | Price in gold |
|---|---|
| The Renderer buys | 25 % of value (house value 2); Merchant improves it |
| A Baa factor at a nest buys | 20 % of value (house value 3) |
| The Renderer buys an artifact; a relic | 5,000; 7,500 |
| Training one level at the Hive | Level × 20 × training tier; no level limit |
| Training one level at a nest | Level × 30 × training tier |
| Nest training limits | `6d02` 15. `6t1` 30. `6t7`, `6t6` 60. Fallen town: New Sorpigal 15; Mist, Bootleg Bay, Darkmoor 30; White Cap, Blackshire, Kriegspire 45; Silver Cove, Paradise Valley, Free Haven, Castle Ironfist 60 |
| Learning a skill | 500 |
| Teaching Unarmed, Dodging, Armsmaster, Learning | Expert 2,000, Master 5,000, Grandmaster 8,000 |
| Teaching Hellfire, Brood, Void | 1,000, 4,000, 8,000 |
| Teaching Bodybuilding, Regeneration, Meditation, Perception, Identify Monster, Identify Item, Disarm Trap, Alchemy | 500, 2,500, 6,000 |
| Teaching Merchant | Expert 2,000 |
| Grafting | Nothing: it has no ranks |
| Spell book | Basic 250 (from Act 1), Expert 750 (from Act 2), Master 2,000 and Grandmaster 5,000 (from Act 3) |
| Common graft | Soft 600, Hardened 3,000, Elder 12,000, Royal 40,000 (from Acts 1, 2, 3 and 4) |
| Crown graft | 8,000 (the four of Act 2), 25,000 (the three of Act 3) |
| Converting an artifact; a relic | 15,000; 20,000 |
| Converting a trophy | Half the tier price of the boss's act: 300, 1,500, 6,000, 20,000 |
| Healing at the Brood Pool; at a Baa nest or a Temple Baa house in a standing town; at a town nest | 5; 10; 15 |
| Raising the dead, undoing stone | 25; 50; 75 |
| Restoring the eradicated | 50; 100; 150 |
| The Trough at the Hive (house value 10) | A sleep 10; filling the packs with food 10 |
| A nest (house value 15) | A sleep 23; filling the packs with food 34 |
| Lurch's price for the crystal in `cd3` | 50,000, as the data has it: 2.5 times Act 3's Large gold |

### Quest rewards

Experience is for each character, gold is for the party; "experience" with no size means the size of the gold.

| Act | Experience Small / Medium / Large | Gold Small / Medium / Large | Graft given as a reward | Quest, raid and garrison experience in the act, each character |
|---|---|---|---|---|
| 1 | 500 / 1,500 / 4,000 | 300 / 800 / 2,000 | Soft. One Hardened: the reward of "The house on the road" (`6t1`) | 30,000 |
| 2 | 2,500 / 7,500 / 20,000 | 1,000 / 3,000 / 8,000 | Hardened. One Elder, of the kind the party chooses: for bringing Prince Nicolai home from the second meeting | 150,000 |
| 3 | 5,000 / 12,000 / 30,000 | 3,000 / 8,000 / 20,000 | Elder. One Royal, of the kind the party chooses: for keeping the fourth crystal | 250,000 |
| 4 | 7,500 / 20,000 / 50,000 | 6,000 / 15,000 / 40,000 | Royal | 300,000 |
| 5 | 10,000 / 25,000 / 60,000 | 10,000 / 25,000 / 60,000 | Royal, or one free conversion | 200,000 |

Fixed rewards, limits and clocks.

| What | Number |
|---|---|
| First Molt; second Molt | 15,000; 40,000 experience |
| A town falls | Large experience and Large gold of its act; its bank vault 2 × Large gold |
| A raid objective | Medium experience and gold of its act |
| A house broken open in a raid | At most Small gold of its act, once |
| Meeting the Four, 1 and 2 | Large experience of the act when the fight ends: 4,000; 20,000 |
| The fourth crystal | 60,000 experience; 30,000 if the crystal is lost |
| The siege | 120,000 experience |
| The Almighty Head in `6t7` | 30,000 experience (the original event gives 50,000) |
| The Silver Helm Stronghold `6d12` | Stays an Act 2 place. Only Gerrard and his sorcerers are friendly; the order's swordsmen and fighters are fought (README.md). The act's budget counts none of its 131,000 kill experience (33,000 a character), so it is on the safe side: a party that cuts through all the knights ends Act 2 up to one level higher. "The Order Stays Ours" pays Large experience; the act's 150,000 does not change |
| Archibald's Signet (TOWNS.md, the King's Library) | A ring with +10 to all seven statistics, worth about what Archibald's Shard becomes |
| Prince Nicolai's tribute | 3,000 gold a week while he is held, for 30 weeks at most (90,000); it ends sooner if Castle Ironfist falls |
| The Arena | The engine's level × 50 / 100 / 200 / 500 a win, but at most the act's Medium gold a visit: 3,000 / 8,000 / 15,000 / 25,000 in Acts 2 to 5. The ring opens one day in seven |
| Common grafts as quest rewards | At most 8 in an act; with drops (one beast kill in 60, then one in 240) about 10 of the 20 a party fits |
| "On a set day" | 14 days after the quest is given |
| Deadline in `6t1`; in `6d07` | 12 game hours; 8 game hours (24 and 16 minutes of play; one rest spends 8 hours) |

### Enemies

Defender squads by town tier and act. A defender who comes with the bell gives no experience, no loot and no
graft growth; the standing garrison gives them the first time only. A spent reserve and a dead garrison are whole
again 24 game hours after the raid ends, and not before.

| Tier, act | Towns | Party level | Squads (TOWNS.md) | Levels | Hit points each | Lift on the rows | Wave | Every | Alive at once | Reserve, waves |
|---|---|---|---|---|---|---|---|---|---|---|
| Easy, 1 | New Sorpigal | 8–12 | Militia | 9–11 | 35–45 | None | 4 | 60 s | 10 | 6 |
| Low, 2 | Bootleg Bay | 12–20 | Militia of sailors | 14–22 | 61–114 | None | 4 | 60 s | 10 | 6 |
| Medium, 2 | Mist, Darkmoor | 15–28 | Town guard; Mages, Act 2 | 17–25 | 79–137 | None | 5 | 50 s | 12–14 | 6 |
| Low, 3 | Kriegspire | 28–40 | Knights | 29–35 | 171–227 | None | 4 | 60 s | 8 | 6 |
| Hard, 3 | White Cap, Blackshire | 35–45 | Knights; Mages | 29–50 | 180–400 | Knights: hit points × 1.5 | 6 | 45 s | 16 | 8 |
| Very hard, 3 | Silver Cove | 45–55 | Knights; Mages | 30–50 | 180–400 | Knights: +10 levels, hit points × 1.5 | 7 | 40 s | 20 | 12 |
| Medium, 4 | Paradise Valley | 55–65 | Royal guard | 45–60 | 337–540 | None | 5 | 45 s | 12 | 6 |
| Very hard, 4 | Free Haven, Castle Ironfist, the siege | 58–75 | Royal guard; Knights; Mages | 45–60 | 270–540 | Knights: +20 levels, hit points × 2. Magician, Priest of the Sun: +15 levels, × 1.5 | 8 | 30–35 s | 24 | 12 |

Bosses and named elites. A commander lasts 20 to 35 seconds of the whole party's damage at the middle of his band
(14 / 35 / 74 / 213 / 293 a second at the checkpoint levels), the last two about 50; a blow takes 8–12 % of a
Warrior's hit points.

| Tier, act | Commander: level, hit points | General: level, hit points | Named elite, master teachers included | A boss's blow (an elite's is three quarters) |
|---|---|---|---|---|
| Easy, 1 | 14, 500 | | 11, 150 | 7–10 |
| Low, 2 | 24, 1,000 | | 20, 400 | 30–40 |
| Medium, 2 | 30–32, 1,600–1,800 | | 26, 600 | 35–55 |
| Low, 3 | 42, 2,500 | | 37, 1,000 | 60–85 |
| Hard, 3 | 44–46, 3,600–4,000 | | 40, 1,400 | 80–120 |
| Very hard, 3 | 52, 7,500 | 46, 3,800–4,500 | 44, 1,800 | 100–145 |
| Medium, 4 | 58, 5,000 | | 52, 2,000 | 115–170 |
| Very hard, 4 | 72–75, 13,000–14,000 | 60–68, 6,000–9,000 | 55–56, 2,500–2,800 | General 120–180, commander 150–200 |
| A named dungeon boss | As the commander of its act: Act 1 150–500, Act 2 1,000–1,800, Act 3 2,500–7,500, Act 4 5,000–9,000 | | | As the commander's |

The Four at the four meetings; before the siege a hero leaves at a quarter of his hit points.

| Meeting | Party level | Their level | Hit points: Zoltan / Roderick / Serena / Alexis | Zoltan's blow | Roderick's blow | Alexis, one target / all | Serena, one target | Armour class, same order |
|---|---|---|---|---|---|---|---|---|
| 1, Act 1 | 8–12 | 20 | 800 / 700 / 450 / 400 | 4D6+16 (30) | 4D5+12 (24) | 25 / 15 | 12 | 40 / 35 / 25 / 15 |
| 2, Act 2 | 22–28 | 35 | 2,400 / 2,100 / 1,400 / 1,200 | 5D8+32 (55) | 5D7+24 (44) | 60 / 35 | 30 | 60 / 50 / 35 / 25 |
| 3, Act 3 | 42–52 | 55 | 5,500 / 5,000 / 3,400 / 3,000 | 6D10+77 (110) | 6D8+61 (88) | 120 / 70 | 60 | 80 / 70 / 50 / 35 |
| 4, the siege | 70–75 | 80 | 12,000 / 10,000 / 7,000 / 6,000 | 8D10+136 (180) | 8D8+108 (144) | 200 / 110 | 100 | 100 / 85 / 60 / 45 |

Falagar at the siege, sized as a fifth hero: while he lives, a hero at a quarter of his hit points cannot be hurt.

| Level | Hit points | Armour class | Damage | Blessings |
|---|---|---|---|---|
| 80 | 8,000 | 45, as Alexis | 150 to one target (Lightning Bolt, Implosion): three quarters of Alexis' | None reach him |

## Where the monsters are

Method: for each map, the spawn points and placed actors in `assets_dev/worlds/mm6/maps/<stem>.scene.yml` were
combined with the families and difficulty in `map_stats.txt` and the rows in `monster_data.txt`. Levels are
mean / 90th percentile / highest. "Fair party" runs from 0.6 × the mean level to the 90th percentile level.
Experience is for one clear, in thousands, for the whole party. The act is the one of the map's region.

| Act | Map | Main families | Level | Mean HP | Fair party | XP (k) |
|---|---|---|---|---|---|---|
| 1 | `oute3` New Sorpigal | Goblin, Apprentice Mage | 5 / 10 / 11 | 17 | 3–10 | 22 |
| 1 | `6d01` Goblinwatch | Rat, Blood Sucker, Goblin | 3 / 4 / 10 | 9 | 2–4 | 9 |
| 1 | `6d02` Abandoned Temple | Bat, Spider, Cobra | 4 / 5 / 12 | 15 | 3–5 | 15 |
| 1 | `outd3` Castle Ironfist | Follower of Baa, Lizard Man | 3 / 4 / 17 | 11 | 2–4 | 21 |
| 1 | `6d03` Shadow Guild Hideout | Thief, Thug | 12 / 22 / 22 | 52 | 7–22 | 17 |
| 1 | `6t1` Temple of Baa | Spider, Skeleton, Acolyte of Baa | 8 / 14 / 25 | 34 | 5–14 | 38 |
| 1 | `6d06` Dragoons' Caverns | Thug, Ooze, Fighter | 13 / 22 / 35 | 57 | 8–22 | 49 |
| 1 | `6d11` Corlagon's Estate | Ghost, Skeleton, Lich | 12 / 19 / 40 | 51 | 7–19 | 58 |
| 1 | `6d05` Snergle's Caverns | Dwarf, Bat | 11 / 20 / 30 | 51 | 7–20 | 61 |
| 2 | `oute2` Misty Islands | Follower of Baa, Cutpurse | 4 / 5 / 25 | 12 | 2–5 | 11 |
| 2 | `6d07` Silver Helm Outpost | Swordsman, Monk, Guard | 14 / 24 / 33 | 67 | 9–24 | 27 |
| 2 | `outd2` Bootleg Bay | Cannibal, Lizard Man | 6 / 8 / 11 | 22 | 4–8 | 19 |
| 2 | `6t2` Temple of the Fist | Monk, Rat | 11 / 27 / 27 | 51 | 7–27 | 13 |
| 2 | `6t3` Temple of Tsantsa | Cobra, Cannibal | 8 / 10 / 14 | 30 | 5–10 | 30 |
| 2 | `6d04` Hall of the Fire Lord | Goblin, Ogre, Defender of VARN | 10 / 20 / 35 | 45 | 6–20 | 66 |
| 2 | `6t4` Temple of the Sun | Monk, Minotaur | 19 / 27 / 79 | 121 | 12–27 | 14 |
| 2 | `outc2` Free Haven | Apprentice Mage, Archer | 6 / 10 / 29 | 24 | 4–10 | 33 |
| 2 | `sewer` Free Haven Sewer | Rat, Acolyte of Baa, Thief | 6 / 12 / 25 | 25 | 4–12 | 21 |
| 2 | `6t5` Temple of the Moon | Cobra, Druid, Medusa | 18 / 35 / 45 | 96 | 11–35 | 73 |
| 2 | `6d10` Dragoons' Keep | Fighter, Rat | 13 / 24 / 35 | 67 | 8–24 | 66 |
| 2 | `6d14` Tomb of Ethric the Mad | Skeleton, Lich, Ghost | 17 / 40 / 40 | 89 | 10–40 | 48 |
| 2 | `outc3` Mire of the Damned | Skeleton, Ghost, Harpy | 10 / 14 / 19 | 39 | 6–14 | 82 |
| 2 | `6d09` Snergle's Iron Mines | Dwarf, Ooze, Devil Spawn | 18 / 30 / 40 | 93 | 11–30 | 59 |
| 2 | `outd1` Silver Cove | Gargoyle, Druid | 14 / 22 / 35 | 70 | 9–22 | 83 |
| 2 | `6d12` Silver Helm Stronghold | Swordsman, Fighter, Sorcerer | 20 / 24 / 50 | 101 | 12–24 | 131 |
| 2 | `6d13` The Monolith | Druid, Rock Beast, Water Beast | 19 / 28 / 40 | 101 | 12–28 | 39 |
| 2 | `6d16` Warlord's Fortress | Thug, Fighter, Death Knight | 30 / 60 / 80 | 223 | 18–60 | 210 |
| 3 | `outc1` Frozen Highlands | Archer, Harpy, Magyar | 16 / 29 / 37 | 81 | 10–29 | 170 |
| 3 | `6d15` Icewind Keep | Ogre, Guard | 18 / 28 / 33 | 93 | 11–28 | 84 |
| 3 | `6d08` Shadow Guild | Thief, Cutpurse, Genie | 11 / 18 / 33 | 46 | 6–18 | 21 |
| 3 | `oute1` Eel Infested Waters | Agar's Pet, Sea Serpent | 19 / 28 / 48 | 102 | 12–28 | 130 |
| 3 | `cd1` Castle Alamos | Magyar, Sorcerer, Dust Devil | 28 / 37 / 50 | 170 | 17–37 | 569 |
| 3 | `outb2` Blackshire | Dust Devil, Wolfman, Fire Lizard | 23 / 40 / 60 | 136 | 14–40 | 147 |
| 3 | `6d17` Lair of the Wolf | Wolfman, Swordsman, Ooze | 22 / 30 / 40 | 119 | 13–30 | 258 |
| 3 | `6t8` Temple of the Snake | Medusa, Red Dragon | 35 / 45 / 100 | 247 | 21–45 | 132 |
| 3 | `cd2` Castle Darkmoor | Flying Eye, Ogre, Lich | 29 / 40 / 50 | 179 | 17–40 | 482 |
| 3 | `outb1` Kriegspire | Minotaur, Rock Beast, Flame Drake | 33 / 39 / 79 | 220 | 20–39 | 151 |
| 3 | `cd3` Castle Kriegspire | Minotaur, Flame Drake | 36 / 59 / 79 | 270 | 22–59 | 187 |
| 3 | `6d19` Agar's Laboratory | Flying Eye, Agar's Pet, Lich | 30 / 50 / 50 | 203 | 18–50 | 127 |
| 3 | `6t7` Superior Temple of Baa | Acolyte of Baa, Druid, Sorcerer | 18 / 28 / 50 | 91 | 11–28 | 191 |
| 3 | `6d18` Gharik's Forge | Sorcerer, Fire Beast | 30 / 50 / 50 | 200 | 18–50 | 167 |
| 3 | `6t6` Supreme Temple of Baa | Acolyte of Baa, Devil Spawn | 20 / 39 / 60 | 119 | 12–39 | 226 |
| 3 | `outa3` Hermit's Isle | Sea Serpent, Hydra, Titan | 54 / 75 / 95 | 482 | 32–75 | 1,215 |
| 3 | `6d20` Caves of the Dragon Riders | Death Knight, Wyrm | 65 / 80 / 80 | 631 | 39–80 | 542 |
| 4 | `pyramid` Tomb of VARN | Defender of VARN, Genie | 44 / 65 / 70 | 337 | 26–65 | 930 |
| 4 | `outa2` Paradise Valley | Hydra, Titan, Red Dragon | 60 / 80 / 100 | 559 | 36–80 | 673 |
| 4 | `sci-fi` Control Center | Patrol Unit | 64 / 90 / 90 | 630 | 38–90 | 802 |
| 4 | `outb3` Dragonsand | Red Dragon, Fire Lizard, Wyrm | 69 / 100 / 100 | 716 | 41–100 | 1,189 |
| 5 | `outa1` Sweet Water | Devil Spawn, Devil Captain | 32 / 50 / 70 | 223 | 20–50 | 95 |
| 5 | `hive` The Hive | Devil Captain, Devil Spawn | 48 / 70 / 100 | 402 | 29–70 | 410 |

`oracle`, `zarena`, `znwc` and the `z*` test maps hold no campaign monsters. `6d18` is entered from New Sorpigal.

### Verdict on the act bands

| Act | Band | Monsters | Kill XP (k) | Level from kills alone | What the maps offer |
|---|---|---|---|---|---|
| 1 | 1–12 | 1,968 | 289 | 12.5 (11.4) | Level 3–5 outdoors; 12 needs all three hard dungeons, else kills end at 8 |
| 2 | 12–28 | 2,892 | 1,026 | 26.2 (23.3) | Regions at level 4–14; only `6d16` fits the top of the band |
| 3 | 28–55 | 3,704 | 4,797 | 55.8 (51.2) | Mostly level 16–36; `outa3` and `6d20` are level 54–65 |
| 4 | 55–70 | 892 | 3,601 | 70.2 (65.0) | Level 44–69: the only act whose monsters match the party |
| 5 | 70 and up | 194 | 505 | — | All of it is the party's own side |

The figure in brackets uses the original game's rule of one monster at a fixed-tier spawn point. OpenYAMM spawns a
full group there (`game/indoor/IndoorWorldRuntime.cpp`, `game/outdoor/OutdoorWorldRuntime.cpp`; compare
`SpawnEncounter` in `reference/OpenEnroth-git/src/Engine/Objects/Actor.cpp`).

- **Act 2's regions are no opposition.** A level-12 party walks through them. The towns' garrisons carry the act.
- **Act 3 is rich.** Castle Alamos and Castle Darkmoor alone give 1.05 million. Kills end at 47 without
  Hermit's Isle and the Dragon Riders, at 56 with them.
- **Act 4 is a cliff.** It is the first time ordinary monsters are level-equal.
- **Baa's people are friendly** (README.md). That removes up to 59,000 of Act 1's kill experience (`6t1`, the
  followers in `outd3`) and 417,000 of Act 3's (`6t7`, `6t6`). Kills alone then end the acts at 11.2, 25.6,
  53.6 and 68.5.
- **Two dungeons moved.** STORY.md uses `6d11` and `6d16` for the second Molt in Act 3: 58,000 leaves Act 1 and
  210,000 leaves Act 2.
- **The Silver Helm Stronghold is counted as friendly** (`6d12`, DUNGEONS_MID.md): 131,000 more leaves Act 2.
  Only its sorcerers really are, so this is the cautious count. With all three changes kills alone end the acts
  at 10, 21, 53 and 68.
- **The quest budgets cover it.** With three quarters of the monsters killed and the quest, raid and garrison
  experience of "Final numbers", the acts end at about 12, 27, 55 and 70, and the game at 73; a full clear ends
  at 81. The Stronghold costs Act 2 one level; its quest's Large experience is inside the act's 150,000.

## Reference curves

### Formulas used

| What | Formula | Where |
|---|---|---|
| Total XP for level N | 500 × N × (N − 1) | `game/rules/ExperienceRules.cpp` |
| Skill points per level | 5 + level / 10; kill XP is split equally | `game/party/Party.cpp` |
| Stat bonus | Steps: 15 → +1, 25 → +5, 50 → +9, 100 → +11, 200 → +15 | `parameterBonus`, `game/gameplay/GameMechanics.cpp` |
| Unarmed damage | Might bonus + 1–3 + Unarmed × (0 / 1 / 2 / 2); Armsmaster adds none | `resolveClassicMeleeDamageSkillBonus`, same file |
| Unarmed attack | Accuracy bonus + Unarmed × (1 / 1 / 2 / 2) + Armsmaster × (0 / 1 / 1 / 2) | `resolveMeleeAttackSkillBonus`, same file |
| Dodging | Armour class + Dodging × (1 / 2 / 3 / 3) | same file |
| Recovery, the engine | Base (Unarmed 60, Sword 90 ticks) + armour − Speed bonus − Armsmaster (× 2 at Grandmaster) − Sword from Expert; floor 30; 60 ticks = 1 s. The campaign's claw takes the sword's rule ("Final numbers") | `baseRecoveryTicksForSkillName`, same file |
| Party hits | (2 × attack + 14) / (AC + 2 × attack + 30) | `characterAttackHitsArmorClass`, same file |
| Monster hits | (2 × level + 5) / (AC + 2 × level + 10) | `monsterAttackHitsArmorClass`, same file |
| Evade | Unarmed Grandmaster: Unarmed level % of melee hits | `characterEvades`, `game/rules/CombatRules.cpp` |
| Plate | Master halves physical damage | `resolveCharacterIncomingDamage`, `GameMechanics.cpp` |
| Hit points | Base + per level × (level + Endurance bonus + Bodybuilding × (1 / 2 / 3 / 5)) | `calculateBaseCharacterMaxHealth`, same file |
| Master Bodybuilding | Needs 50 Endurance; worn items count | `game/gameplay/MasteryTeacherDialog.cpp`, `resolveCharacterDisplayedBasePrimaryStat` |
| Heal | 5 + Body × (2 / 3 / 4 / 5) for 2 SP | `standardHealAmount`, `game/party/PartySpellSystem.cpp` |
| Prices | Sell value / (house value + 2); training level × house value × class tier; tavern sleep value² / 10, food value³ / 100 | `game/items/PriceCalculator.cpp` |
| Teaching | Fixed per skill and rank | `masteryTeacherCost`, `game/gameplay/MasteryTeacherDialog.cpp` |
| Chest slot | 1–5 rolls: 20 % nothing, 40 % gold, 40 % an item | `game/gameplay/ChestRuntime.cpp` |

The four numbers in brackets are Normal / Expert / Master / Grandmaster.

Two measures are used below. **Effective damage** is damage per hit × hit chance ÷ recovery, against a monster
of armour class 10 / 18 / 30 / 40 / 60 at the five levels. **Toughness** is hit points ÷ the chance that a
level-equal monster's blow lands, doubled where Plate Master halves it.

### Weapon user: Knight, sword and shield

Assumed: stats 25 / 30 / 40 / 60 / 100 Might (the same for the claw user), skills bought from the points a
character has (20 / 76 / 178 / 350 / 562), shop gear of the level, no rings.

| Level | Gear | Damage per hit | Attack | Recovery | Effective damage per second | Armour class | Hit points | Toughness |
|---|---|---|---|---|---|---|---|---|
| 5 | Longsword, Chain Mail, Kite Shield | 11 | 7 | 1.98 s | 2.9 | 23 | 75 | 215 |
| 15 | Warrior or Crusader Sword, Plate Mail | 17 | 21 | 1.52 s | 7.0 | 49 | 175 | 445 |
| 30 | Conqueror Sword, Steel Plate (Cavalier) | 31 | 34 | 1.37 s | 14.5 | 97 | 441 | 2,266 |
| 50 | Lionheart Sword, Golden Plate (Champion) | 50 | 58 | 0.80 s | 43.7 | 156 | 747 | 3,785 |
| 70 | Excalibur, Golden Plate, Olympian Shield | 61.5 | 71 | 0.58 s | 70.9 | 187 | 963 | 4,476 |

Two swords from Sword Master add about 40 % damage and cost the shield's 34–42 armour class.

### Caster: Sorcerer, Fire Magic

| Level | Skill | SP | Main spell | Damage | SP cost | Damage per SP | Damage per second |
|---|---|---|---|---|---|---|---|
| 5 | 4 Normal | 45 | Fire Bolt | 8 | 2 | 4.0 | 4.4 |
| 15 | 8 Expert | 102 | Fireball (each target) | 28 | 8 | 3.5 | 16.8 |
| 30 | 12 Master | 261 | Fireball; Implosion (Air) | 42; 76 | 8; 20 | 5.2; 3.8 | 28; 46 |
| 50 | 16 Grandmaster | 559 | Incinerate | 143 | 30 | 4.8 | 95 |
| 70 | 20 Grandmaster | 727 | Incinerate | 175 | 30 | 5.8 | 117 |

Dark for comparison: Toxic Cloud 113 for 15 SP at skill 16 (7.5 per SP); Dragon Breath 208 to every target for 50 SP.

### Healer: Cleric, Body Magic

| Level | Skill | SP | Heal | Per SP | Per second | Share of the Knight's hit points |
|---|---|---|---|---|---|---|
| 5 | 4 Normal | 45 | 13 | 6.5 | 7.8 | 17 % |
| 15 | 7 Expert | 102 | 26 | 13 | 15.6 | 15 % |
| 30 | 10 Master | 251 | 45 | 22.5 | 27 | 10 % |
| 50 | 14 Grandmaster | 460 | 75 (Power Cure 80 to all, 30 SP) | 37.5 | 45 | 10 % |
| 70 | 18 Grandmaster | 600 | 95 (Power Cure 100 to all) | 47.5 | 57 | 10 % |

## The claw curve and the gap

The engine today, with no grafts and no rings: Unarmed, Dodging and Bodybuilding at the levels a character can
afford (Unarmed 4 / 7 / 11 / 15 / 19, Expert until 30), and the Monk's hit point row.

| Level | Damage per hit | Attack | Recovery | Effective damage, share of the Knight | Armour class | Hit points | Toughness, share of the Knight |
|---|---|---|---|---|---|---|---|
| 5 | 7 | 7 | 0.98 s | 127 % | 4 | 75 | 56 % |
| 15 | 15 | 12 | 0.95 s | 119 % | 15 | 175 | 62 % |
| 30 | 32 | 29 | 0.90 s | 150 % | 33 | 383 | 27 % |
| 50 | 41 | 39 | 0.87 s | 67 % | 47 | 699 | 32 % |
| 70 | 51 | 48 | 0.85 s | 50 % | 60 | 915 | 37 % |

- **Offence needs little.** At the engine's 60 ticks an unarmed blow swings twice as fast as sword and shield;
  the Knight overtakes only when Armsmaster Grandmaster and Sword cut his recovery to 0.6 s. This is why the
  campaign's claw recovers like a one-handed sword (CLASSES.md).
- **Defence is the gap.** The Knight has 19 to 127 more armour class and, from Plate Master, takes half damage.

## How the final numbers were reached

### Claws

The claw hit as a share of the sword hit, with the Warrior-path skills and rings of the checkpoints.

| Rule | 5 | 15 | 30 | 50 | 70 |
|---|---|---|---|---|---|
| The first drafts: class dice, Armsmaster damage and larger Talons | 155 % | 222 % | 182 % | 204 % | 204 % |
| Final Talons, the engine's Unarmed rule (× 2 from Master) | 109 % | 160 % | 134 % | 120 % | 126 % |
| Final | 109 % | 119 % | 99 % | 120 % | 126 % |

- **Class dice are cut to nothing.** The first drafts gave the class and the Talons dice each; only the Talons
  have them now.
- **Talons are cut by about a third.** A fresh graft is worth 3 / 7 / 11 / 16.5 damage by tier (the first draft
  had 4 / 10 / 18 / 26), so each tier adds 4 to 5.5.
- **Armsmaster adds no claw damage**, as in the engine. A Warlord's Grandmaster rank adds to attack and
  recovery only: skill 11 is 22 attack and 22 ticks.
- **Unarmed adds its level once at Master.** A Warrior may take Master at skill 7, at the first Molt. The
  engine's doubling then gives a bare claw 22 against the sword's 17 at level 15: the limit is reached before
  any Talons. Attack keeps the doubling. Without this rule Hardened and Elder Talons would have to add nothing.
- **Crowns and uniques count too.** Venom Sac, Frenzy Knot and the element bonuses of unique Talons are held to
  about a tenth of a hit; no graft raises Unarmed.
- **Per second** the Warrior path does 157 / 137 / 123 / 128 / 117 % of the Knight's effective damage with the
  sword's 90 ticks. With the engine's 60 it was 226 / 192 / 170 / 188 / 156 %. The early lead that is left is
  the weight of his shield and plate (1.98 s at level 5); Grandmaster Armsmaster keeps the Warlord level late.

### Toughness

- **No graft gives a share of hit points** (six kinds), so the first draft's +30 % is gone. The Molt Horns give
  +10 % and +20 % through the existing per-cent part (`ImplantEffect`, `game/tables/ItemTable.h`), and +12.5 %
  and +25 % once grown, which the checkpoints do not count.
- **Carapace stays as GRAFTS.md has it.** With Dodging at Master from level 12 the total is armour class 13 /
  47 / 83 / 123 / 174. From level 15 that is above the first draft's targets of 14 / 25 / 75 / 107 / 135, which
  makes up for the hit points.
- **Result:** 69 / 194 / 70 / 85 / 100 % of the Knight's toughness. Level 15 is high because his Plate Master
  comes later; Act 2's enemies are the campaign's own and are sized to 350 hit points.
- **Bodybuilding.** A Kreegan starts with at most 25 Endurance. Elder Sinew (+20 at Grafting 5) and one ring
  reach the 50 that Master needs by about level 30. Grandmaster would give a Warlord 600 hit points at skill 10
  where Master gives 360, so the Warlord stops at Master.
- **Statistics** rise 25 → 100 as for the Knight. He gets them from enchanted gear, a Kreegan from Sinew and
  Ganglion (Royal, grown, Grafting 10: +50).

### The Herald path and the three schools

- A Herald has one SP pool and one action for three schools. Hellfire therefore keeps Fire's damage per SP
  (4.0–5.8) and has no equal of Dragon Breath.
- **Spell points.** Rows of 4 and 5 a level with Grandmaster Meditation give 555 and 715 at levels 50 and 70,
  the Sorcerer's 559 and 727. Royal Ganglion and the Crest lift that to 122 %. The first draft's 6 a level
  gave 856.
- **Mend** heals more than Heal because the Warrior path has 1.5 to 2 times a Knight's hit points: 35 / 68 /
  113 / 140 is 9–10 % of a Warrior, as Heal is 10–15 % of a Knight.
- **Broodlings** are per caster, up to five at Grandmaster. Two Hierarchs field ten of the 16 allies a battle
  allows, so each is weak: one caster's Broodlings are sized to add about a sixth to the party's damage.

## Economy

### What an MM6 party earns

Method: monster gold is the dice in `monster_data.txt` × the expected monsters. Chest gold and items follow the
chest slot rule on every random slot in the scene files. Item value is the average `items.txt` value per treasure
level (75 / 203 / 440 / 722 / 1,095 / 2,437), sold at 25 %. Quest gold is summed from the decompiled scripts
(161,000 in `GLOBAL.lua`, 250,000 in Dragonsand, 47,000 in dungeons) and spread by estimate.

| Act | Monster gold | Chest gold | Items, base value | Items sold | Quest gold | Total (k) |
|---|---|---|---|---|---|---|
| 1 | 29 | 46 | 66 | 17 | 20 | 110 |
| 2 | 148 | 187 | 234 | 59 | 50 | 440 |
| 3 | 579 | 476 | 890 | 222 | 90 | 1,370 |
| 4 | 515 | 129 | 653 | 163 | 300 | 1,110 |

About 3.0 million for a full clear, 2.1 million for a typical one. Wave defenders add nothing; the party keeps
its gold on death. Garrison loot and broken houses are extra and bounded by "Quest rewards".

What MM6 charges: training 660 / 18,000 / 71,000 / 112,000 per character in the four acts (halls × 10 to × 50);
teaching 500–2,000 for Expert, 2,500–5,000 for Master, 6,000–8,000 for Grandmaster; books 100 to 5,000 by spell
level × 2–3 at the guild; temples 10–50 a cure. About 1.8 million in all, so gold stops mattering in Act 3.

Selling every weapon and piece of armour adds almost nothing: 52–67 % of dropped value is such gear, but an MM6
party sells nearly all of it too. Grafts are the new sink.

### Check of the price list

A party of two Warrior-path and two Herald-path characters, buying half of its common grafts (6 Soft, then 10 of
each tier); rewards and drops give the rest. In thousands.

| Act | Income, typical to full | Shopping list | Share of income |
|---|---|---|---|
| 1 | 75–110 | 65: training 5, skills 16, teaching 30, books 8, grafts 4, other 2 | 87–59 % |
| 2 | 310–440 | 257: training 50, teaching 105, books 27, grafts 30, Crowns 16, conversions 21, other 8 | 83–58 % |
| 3 | 960–1,370 | 768: training 234, teaching 140, books 66, grafts 120, Crowns 50, conversions 143, other 15 | 80–56 % |
| 4 | 780–1,110 | 773: training 223, grafts 400, conversions 130, other 20 | 99–70 % |

- **Training** at value 20 costs a character 1,320 / 12,480 / 58,380 / 55,800 in the four acts and 21,600 from
  70 to 75. A value of 10 halves that; MM6 charges 660 / 18,000 / 71,000 / 112,000.
- **Royal grafts carry Act 4.** At the first draft's 20,000 the act's list is 573 (73 % of a typical income)
  and gold is spare. At 40,000 a typical party cannot buy all twenty: that is 1,173.
- **Tribute, the Arena and Lurch.** Game time is free: a week of rests costs only food. So the tribute stops at
  90 in all, 5 % of a typical income in Acts 3 and 4, and an Arena visit pays one Medium reward. Lurch's 50 is
  5 % of Act 3's typical income; killing him instead pays Large gold and a trophy.
- **Converting must cost more than selling earns.** The Renderer pays 5,000 for an artifact; a fee of 5,000 made
  a unique graft cost 10,000 in all, a quarter of a Royal one.
- **A full clear still banks 30–44 % of each act**, 1.2 million by the end of Act 4. The second ten Royal
  grafts take 400 of it and Act 5's training 86.
- **New work (S):** `classTierForClassName` in `PriceCalculator.cpp` returns tier 1 for unknown classes.
- `masteryTeacherCost` returns 0 for a skill it does not know; the three schools need `Req. Gold` in
  `teacher_topics.txt`.

## How the enemies were sized

- **Monster rows** follow two rules in `monster_data.txt`: hit points = level × (level + 30) / 10, experience =
  level × (level + 10). TOWNS.md's squads use existing rows; the lifts bring them to 5–10 levels under the party.
- **Party damage** is two Warrior-path characters clawing and one Herald casting, with the other healing: 14 /
  35 / 74 / 213 / 293 a second at the five levels. With the engine's 60-tick claws and Master Armsmaster it
  was 18 / 43 / 87 / 215 / 287. No change is over a quarter, so no enemy number moved.
- **Waves.** One wave's hit points ÷ its interval is 9–31 % of the party's damage in easy, low and medium
  towns, 22–36 % in the hard and very hard towns of Act 3 and 34–40 % in Free Haven and Castle Ironfist. One or
  two of every five defenders shoot.
- **The reserve** lets a raid end: 6 waves are 24 to 30 defenders in 5 or 6 minutes, 12 waves in Free Haven are
  96 defenders in 7. After that the commander has only what is left of his garrison. Both are whole again after
  24 game hours, 48 minutes of play: a party may go home, heal and come back, but not wait a week.
- **Bosses.** TOWNS.md's commanders last 20 to 35 seconds of the party's damage at the middle of their bands,
  the last two about 50, and a general 18 to 33. The first elites, at eight times a top row (1,656 for a
  Captain in an Act 2 town, 3,200 for a Warlock), matched or outweighed the commanders of their towns.
- **Hold.** Hold is 3 game minutes a point, 60 seconds of play at skill 10: half of that would cover a whole
  boss fight. The engine's `boss` modifier already replaces it under Standard rules (`devdocs/MONSTER_MODIFIERS.md`,
  `game/rules/CrowdControlDiminishing.cpp`): Paralyze's base of 3 game minutes × 0.8 at Master, halved, shorter on
  each recast within 20 seconds. A Herald who casts nothing else holds a boss 14 seconds of a 30 or 45 second
  fight for 240–300 spell points. The fights stand if every named boss and each of the Four carries `boss` and
  Hold reaches that rule as Paralyze.
- **Garrisons** are new placement: Castle Ironfist (`outd3`) holds mean level 3 today, Free Haven (`outc2`) 6.
  Paid once, the largest (Castle Ironfist, 41 defenders) is worth about 25,000 experience a character.
- **The Four, meetings 1–3.** Two heroes must be brought to a quarter. Serena and Alexis hold 640, 1,950 and
  4,800 hit points above that line: 22–32, 28–37 and 22–30 seconds of the party's whole damage, before
  Serena's healing. Her 6 % of a hero every 6 seconds undoes a quarter to under a half of that damage on
  Zoltan. Her own spells do half of Alexis' one-target damage.
- **The Four at the siege** have 35,000 hit points together and up to 40 % more with four blessings.
- **Falagar.** BATTLES.md's first figure, level 56 with 2,800 hit points, was an elite's: ten seconds of the
  party's damage for the man who keeps the Four alive. At 8,000 he lasts 27 seconds, between Serena and
  Roderick; with him the siege's last stage is two and a half minutes of the party's damage.
- **Zoltan's blow** is a third of a Spawn or a Herald-path character at every meeting and, from the second
  meeting, a tenth of a Warrior-path one.

## Soar

| | Fly in MM6, this engine | Soar |
|---|---|---|
| School and rank | Air, Master (`spells.txt`); Sorcerers cap at Expert, so it needs the Wizard promotion | Void, Expert |
| Skill points | 27 (skill 7) | 9 (skill 4) |
| Gold | Book 3,000 × 3 at Free Haven, Master 4,000, Expert 1,000: about 14,000 | Skill 500, Expert 1,000, book 750: 2,250 |
| SP | 25 | 8 (a level-15 Warrior has 44) |
| Party level | 18–25 | 12, after the first Molt, when Expert books go on sale |
| Who flies | The party | The party (README.md) |
| Where | Outdoors only (`isSpellOutdoorOnly`, `PartySpellSystem.cpp`) | The same |

The gate is the first Molt, not gold. Soar lets the party pass melee defenders, which is why every squad has
an archer or a caster.

## Assumptions and what must be measured in play

- One clear of each map. MM6 maps refill (New Sorpigal after 168 days), so experience and gold are not finite.
- The spawn rule differs from the original game; it moves Acts 1–2 by 20 % of their experience.
- Chest artefacts and the Hive's own 505,000 experience are not counted. Loot rolls from the merged item pool.
- Quest gold per act is an estimate; the sums are exact.
- The second Molt is taken at about level 40. No Bless, Heroism, Haste or Stoneskin, and none of their Kreegan
  copies, on either side.
- Molt Crowns are counted fresh in the checkpoints. Grown, the Horns give +12.5 % and +25 % hit points, the
  Crests +12.5 % and +25 % spell damage and 25 and 50 spell points.
- Monster armour class 10 / 18 / 30 / 40 / 60 is typical, not measured.
- Ring bonuses are placed rewards. Random rings roll "of the Fist" and "of Dodging" once in 28 each
  (`standard_item_enchants.txt`); whether two such rings add up is not checked.
- Recovery cannot go below 30 ticks. A level 70 Warlord is at 40 with Grandmaster Armsmaster 11, so
  Quickening Coil and a unique graft's 10 ticks together put him on the floor.
- Thor's reel on every hit lands every 0.7 s with a Warlord's claws.
- Game time is free: a party can rest through weeks for the price of food. Tribute and the Arena are capped
  for that reason; the clocks on quests are the only cost of waiting.
- Assassins on the Misty Islands can kill outright (DUNGEONS_EARLY.md). Act 2 has no Raise: Master books open in
  Act 3. A death there costs a trip through the Hive Gate and 25 gold.

To measure with headless scenarios: the time a Warrior and a Knight each need to kill, and the damage each takes,
against the same monsters at levels 15, 30 and 50; level and gold on hand at the end of each act; the length of
each boss fight and of each meeting with the Four.

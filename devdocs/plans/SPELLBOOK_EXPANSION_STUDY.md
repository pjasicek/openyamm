# Spellbook expansion study: MM6, MM7 and MM9 spells, a second page, an Arcane school

## Implemented on 2026-12-12

Fire, Spirit and Dark each have 13 illustrations on their original page. Light has 12. The first 11 IDs are
unchanged. Use `schoolSpellIds` to enumerate a page and `spellTierSlot` for the equivalent learning tier.
Keep the actual ID for costs, damage, effects, targeting and save data.

| School | Added spells | Learning tiers |
|---|---|---|
| Fire | 163 Ring of Fire, 164 Fire Blast | Expert, Expert |
| Spirit | 165 Spirit Arrow, 166 Guardian Angel | Normal, Normal |
| Light | 167 Create Food | Normal |
| Dark | 169 Finger of Death, 170 Moon Ray | Normal (Master in MAW), Master |

Books in spell order start at 2246 in MM8, 2254 in MM7, 2262 in MM6 and 10881 in MM9. Scrolls start at
2270 in MM8, 2278 in MM7 and 2286 in MM6. MM9, Xeen and Hesper share the MM8 scrolls. World flags keep
only one design per spell in each loot pool. Spell 168 and its item slots stay unused.
MAW uses each spell's tier for sealed books and progression. Its Ascension damage dice
apply to Ring of Fire, Fire Blast, Spirit Arrow, Finger of Death wounds and Moon Ray damage. Moon Ray
healing keeps its original dice. Spirit Arrow rolls 1–3 per point of Spirit Magic in Standard.
Create Food is limited to one outdoor cast per party per day in modes where saves can cost food.

Finger of Death rolls on the host. Standard follows MM6, with 3%, 4% and 5% per Dark Magic rank at
Normal, Expert and Master. Grandmaster keeps the Master rate. A failed roll does no damage. Base cost is
80 SP with 130 recovery ticks. The cursor shows the combined odds. Constructs are immune in both rulesets.
MAW keeps 2% and 2.5% per rank at Master and Grandmaster, with 180 and 150 recovery ticks. A failed roll
or a hit on a protected target such as a boss can still inflict the ordinary wound in MAW.

The MM6 executable in `reference/Misc-MM8Patch-2.5.7/MMPatches/Install/MM6patch/Files/` (SHA-256
`fe3adb9ed62cb300f979ef337a9c093a0115d656ebf9ed758408532699ebf4d7`) sets the chance at `0x4235f8`,
stores mana and recovery at `0x4be2a2`, rolls the skill chance at
`0x45d623`, then calls `0x421e90` with resistance type 1, Magic. The second roll succeeds with probability
`30 / (30 + target level + Magic resistance)`, or zero at resistance 200 or above. Standard uses the same
roll with Dark resistance in place of MM6's Magic resistance. MAW uses its own resistance divisor
including map affixes in place of that second roll.

Guardian Angel lasts one hour per point of Spirit Magic. The next defeat returns the party to the last
temple doorway visited, or the usual respawn point if none is known. Normal restores 1 HP, Expert half HP
and Master or Grandmaster full HP. The party keeps 90% of carried gold at Grandmaster and 50% at lower ranks,
rounded down. Worlds that already keep all gold still do. An angel appears beside Fly and Water Walk while
the ward lasts.

Save version 226 records Guardian Angel and the party's Create Food day. Version 227 adds the last temple.
Earlier saves start without the corresponding records. Co-op protocol 32 carries spell results and effects.
See `tests/scenarios/restored_spells/`
and `tests/scenarios/coop/net_restored_spells.yml`.

## Original study

Question from 2026-12-07: which MM6, MM7 and MM9 spells does MM8 (our
spell table) lack, how would they fit our schools (perhaps on a second page per school), would an Arcane school work,
and where would the effects and sounds come from.

## 1. Sources

- Spell ids per game: `reference/MMExtension/Scripts/Core/ConstAndBits.lua` (`const.Spells`, lines 1636-1861;
  GrayFace's constants for MM6, MM7 and MM8). This gives the full MM6 list in order and the MM7/MM8 differences.
- Our table: `assets_dev/engine/data_tables/spells.txt` (the MM8 list).
- MM9: `mm9/extracted/DATA/DATA/SPELL.txt` (49 rows, with the developers' own FX notes and cast/impact WAV names);
  sounds in `mm9/extracted/SOUNDS/SOUNDS/SPELLS/` (58 WAVs).
- MM6 effects: DG Dobrev, "The Complete Guide to Might and Magic VI" (2001),
  <https://www.cheathappens.com/text/mm6guide.zip.txt>. Read through a summary, so the numbers are approximate. The
  Moon Ray and Dark Containment rows are the least certain.
- MM9 as shipped: Carg85's spell notes, <https://camilleb.mijnweb.site/MM9/MM9_spell_notes.htm>.
- Fandom and Celestial Heavens refuse automated fetches; neither was read.

## 2. What MM8 lacks

### MM7 (two spells; the rest of MM7 is MM8's list)

| School | MM7 | MM8 in its place | Effect |
|---|---|---|---|
| Light 82 | Summon Elemental | Summon Wisp | Summons an elemental ally (fire, air, water or earth by mastery) |
| Dark 96 | Sacrifice | Dark Grasp | Kills a hired follower to fully heal the party |

### MM6 (the spells with no MM8 equivalent)

MM6 had a cheap "arrow" in five schools (Flame Arrow, Static Charge, Cold Beam, Magic Arrow, Spirit Arrow), free at
Master, and single-stat buffs that MM7 folded into Day of the Gods and potions.

| School (MM6) | Spell | Effect | Fit today |
|---|---|---|---|
| Fire | Flame Arrow | 1-8 damage bolt, inaccurate, free at Master | Duplicate of Fire Bolt |
| Fire | Ring of Fire | Ring of flame around the party, hurts monsters only | New: point-blank area |
| Fire | Fire Blast | Fan of 3/5/7 fire streaks in the facing direction | New: shotgun |
| Air | Static Charge | 2-6 damage, always hits | Duplicate of Sparks / Lightning Bolt |
| Water | Cold Beam | 2-6 damage, always hits | Duplicate of Ice Bolt |
| Earth | Magic Arrow | 3-8 magic damage bolt, free at Master | **Arcane** (section 4) |
| Earth | Turn to Stone | Petrifies one monster (out of the fight, invulnerable) for minutes | New |
| Spirit | Spirit Arrow | 1-6 damage bolt | Optional: Spirit has few attacks |
| Spirit | Healing Touch | Small heal | Duplicate of Heal |
| Spirit | Lucky Day | +Luck, party at Master | New single-stat buff |
| Spirit | Guardian Angel | Lasts hours: a dead party is revived (1 HP / half / full by mastery) | New: softens party death |
| Mind | Meditation | +Intellect and Personality, party at Master | New single-stat buff |
| Mind | Precision | +Accuracy, party at Master | New single-stat buff |
| Mind | Feeblemind | Target cannot cast spells | **Arcane** as Silence (section 4) |
| Body | First Aid, Cure Wounds | Small heals | Duplicates of Heal |
| Body | Speed | +Speed, party at Master | New single-stat buff |
| Body | Power | +Might and Endurance, party at Master | New single-stat buff |
| Light | Create Food | Food for the party | New utility (our rest uses food) |
| Light | Golden Touch | Turns an item into gold (40/60/80 % of value); may break it | New utility |
| Dark | Mass Curse | Curses every monster in sight | New |
| Dark | Finger of Death | Chance to slay one creature outright (3-5 % per skill point) | New |
| Dark | Moon Ray | Damages monsters in sight and heals the party; outdoors at night | New |
| Dark | Dark Containment | Traps a dark force in the target with random effects | New (vague in the sources) |

MM6 also placed Slow in Light, Telekinesis in Mind, Protection from Magic in Earth and Day of Protection in Dark; all
four exist in MM8, in other schools.

### MM9 (a different system)

MM9 has four schools (Elemental, Spirit, Light, Dark) and most spells need two or three of them (Chain Lightning:
Master Elemental and Normal Light). Spells MM8 lacks:

| MM9 spell | Effect (data and Carg85's notes) | Fit today |
|---|---|---|
| Arms of Earth | Arms rise from the ground, hold and slow monsters in an area; GM adds damage | New (Earth) |
| Chain Lightning | Bolt that jumps to every monster within a radius | New in Standard; MAW already calls Lightning Bolt (18) Chain Lightning |
| Column of Fire | Pillar of fire falls on one target | New (Fire) |
| Curse | Lower to-hit; GM halves attack rate and stops casting on screen | Merge with Mass Curse (Dark) |
| Death's Touch | A reaper taps the target | Merge with Finger of Death |
| Disease | Diseases a monster, slow damage | New (Dark) |
| Elemental Aura | Damage shield with its own HP | New (Earth or Arcane) |
| Elemental Bolt, Elemental Protection | Element-cycling bolt; resistances | Duplicates |
| Elemental Blast | Fast wall of energy outward from the party | New (Air, "Thunderclap") |
| Enrage, Fear, Wrath of Bugs, Wound, Poison Cloud | Monsters fight each other; flee; swarm; damage; cloud | Duplicates of Berserk, Mass Fear, Deadly Swarm, Harm, Toxic Cloud |
| Eye of Leggib | Look round corners and through closed doors | New (scouting) |
| Eye of the Storm | Once a day, storm around the caster, damage grows with the crowd | New (Air GM) |
| Faith | One attack does fixed bonus damage; party at Master | New (Spirit) |
| Fleet Foot | Faster movement | New (Body) |
| Magic Mine | Item becomes a mine at the party's feet | Reborn as a rune trap (Arcane) |
| Natural Armor | Armour class bonus, no metal armour (not enforced in MM9) | New (Earth, druid flavour) |
| Phantom Fighter | A sacrificed one-handed blade fights on its own | New (Spirit summon) |
| Poison | Bolt plus damage over time | New (Water) |
| Power Draw | Drains spell points | Arcane |
| Purify, Resist Death | Cure disease; death protection | Duplicates of Cure Disease, Preservation |
| Spell Reaver | Strips the target's enchantments; the only Light-resisted spell | Arcane (breaks our energy shields) |
| Transfusion | Moves life from a monster to a member | New (Body) |

Note: `MM9_RUDE_SCR_INTEGRATION.md` rules out MM9 spells inside the MM9 world. This study is about the engine's own
spell list borrowing MM9 ideas, which would be a separate decision.

## 3. Second page per school

Keeping the new spells and dropping the duplicates leaves about 35. Every school would get a second page:

| School | Page 2 (origin) |
|---|---|
| Fire | Ring of Fire (6), Fire Blast (6), Column of Fire (9) |
| Air | Thunderclap (9 Elemental Blast), Eye of the Storm (9), Chain Lightning (9; Standard only) |
| Water | Poison (9), Frost beam (6 Cold Beam, if channelled rather than a duplicate) |
| Earth | Turn to Stone (6; or left to Arcane Cage), Arms of Earth (9), Natural Armor (9) |
| Spirit | Spirit Arrow (6), Lucky Day (6), Faith (9), Phantom Fighter (9), Guardian Angel (6) |
| Mind | Meditation (6), Precision (6), Eye of Leggib (9) |
| Body | Speed (6), Power (6), Fleet Foot (9), Transfusion (9) |
| Light | Create Food (6), Golden Touch (6), Summon Elemental (7) |
| Dark | Curse / Mass Curse (6, 9), Finger of Death (6, 9 Death's Touch), Disease (9), Moon Ray (6), Sacrifice (7), Dark Containment (6) |

Pages 2 are uneven (2-6 spells). Recommendation: a page-2 layout for six spells with larger pictures, filled in
mastery order, so a short page does not look half empty; new spells can be added later. Navigation by a page-turn
corner on each school page (bottom right), not a second row of tabs: the tab column is already full with nine schools
plus racial pages. (New schools are a different matter: since 2026-12-11 they take the left tab column, section 8.)

What exists to build on:
- The MAW class books (`devdocs/maw/CLASS_SPELLBOOKS.md` §7) already draw pages from data: per page its art and each
  spell's picture and position (`SpellRules::spellbookSkin`, `game/ui/SpellbookUiLayout`). Page 2 is the same
  format, generalised from "MAW class skin" to "pages from data".
- The same study made pages, medallions, tabs and 20 spell pictures with Codex image generation in the original
  book style (`level_generation/ui/maw_class_spellbooks_20261108/`). Page 2 art and the new icons follow that route.

What a new spell costs (the "rejected" list of CLASS_SPELLBOOKS §3 applies here as a real cost, not a reason to stop):
- A new id block after the Shoot ids (133-137) in `game/party/SpellIds.h` and `spells.txt`; the 104-132 racial
  "Unused" slots stay with their pages.
- Behaviour per spell in `PartySpellSystem.cpp` (cast cases), mana and damage previews, quick-cast targeting.
- Spell books and scrolls in `items.txt`, guild stock, loot tables; tooltips and descriptions.
- Effects (`engine/effects/*.yml`, `ParticleRecipes`), projectile objects, `sounds.txt`.
- Shared systems that switch on spell id: battle orders, turn-based combat, co-op cast replication, solo action mode,
  combat log and statistics, MAW's spell rules.
- MAW: syncs with upstream by spell id; new ids do not collide, but MAW decides on its own whether to show them
  (a ruleset patch can hide the rows).

Most new spells reuse mechanics we have (projectiles, fans of projectiles, area damage, timed buffs, monster
conditions, summons, inventory-target spells like Enchant Item). New mechanics: monster petrification as a state,
monster silence, party-death hook (Guardian Angel), placed rune traps, follower sacrifice, the Eye of Leggib camera,
time-of-day gating (Moon Ray), next-hit bonus (Faith).

## 4. Arcane school

Arcane is "magic itself": counter-magic, force, spell points, time. No current school touches enemy magic or spell
points, which leaves room for a tenth school. The game already draws violet "arcane" effects (`arcane_bolt`,
`arcane_burst`, `arcane_pulse` for monster blink).

Design rounds with the user (2026-12-07):
- Round 2: no Mana Shield (a MAW skill), no Blink (a solo action talent); Arcane Missiles channelled; Time Stop a few
  times a day, scaling with skill.
- Round 3: no Arcane Sight (only a Wizard Eye parallel); Silence lets physical missiles through; Spell Reaver an area
  spell that halves resistances (energy shields are Hesper only); Arcane Prison becomes an area hold (Arcane Cage)
  under diminishing returns; Mana Storm must not scale with the mana pool; Power Draw's leech once per monster, its
  damage every cast; a rotation, not one spell spammed; MAW numbers; resistance as the average of the columns.
- Round 4: Arcane Missiles the top single-target spell, since the channel roots the caster.
- Round 5: Arcane Missiles a volley (no root: a channel would root the whole party), so back below Dragon Breath.
  Then the art, effects and sounds (section 8); Time Stop must feel like an ultimate, with a countdown.

### How to make it a school

| Option | What it is | For | Against |
|---|---|---|---|
| A. Tenth magic skill (recommended) | "Arcane Magic" skill, own page, masteries, teachers | Plays like every other school; clear class identity | A skill column in the class table, trainers and a guild per world, race bonuses, respec, starting skills, items with +Arcane, a save version bump |
| B. Composite school (MM9 style) | No skill; each Arcane spell needs two existing skills (Mind plus an element, say) | No new skill, no trainers | Scaling and mastery unclear; MM9's version of this is widely disliked; the book has no natural tab |

Classes (option A, first proposal):

| Mastery cap | Classes |
|---|---|
| Grandmaster | Archmage, Dark Archmage, Master Wizard |
| Master | Wizard, Lich, Warlock, Arch Druid, Patriarch |
| Expert | Sorcerer, Necromancer, Druid, Great Druid, Dark Elf, Warrior Mage, Master Archer |
| Normal | Archer, Cleric line, Vampire line |
| none | fighters, Monk, Thief, Troll, Minotaur, Dragon, Peasant |

The Sorcerer line becomes the Arcane school's owner; Liches keep Dark as their peak. Teachers: one Arcane guild per
world in its main mage town (world content; the skill is engine content).

### Arcane resistance: the average of the magic columns

Arcane resistance = the sum of the monster's nine magic resistances (Fire, Air, Water, Earth, Mind, Spirit, Body,
Light, Dark; not Phys) divided by nine, with Imm counted as 200 (MAW's cap, "divide by 4"). It then goes through the
ruleset's normal resistance step: Standard's halving rolls (chance res / (res + 30), up to four), MAW's
`dmg / 2^(res/100)` on the level-scaled values.

Measured over the 655 rows of `monster_data.txt`
(`python3 devdocs/plans/spellbook_expansion/arcane_resist.py assets_dev/engine/data_tables/monster_data.txt`):

| Rule | Damage kept, Standard | Damage kept, MAW | Monsters immune (Standard) | Resistance 50 or more |
|---|---|---|---|---|
| Fire alone | 80.7 % | 87.8 % | 8.1 % | 11.6 % |
| Light alone | 87.1 % | 91.8 % | 5.3 % | 9.0 % |
| Average of 4 elements | 78.8 % | 86.0 % | 0 | 27.9 % |
| **Average of 9 magic (proposed)** | **77.3 %** | **84.5 %** | **0** | 23.2 % |
| Average of all 10 | 77.6 % | 84.9 % | 0 | 21.4 % |
| Lowest of 9 | 93.8 % | 96.3 % | 0 | 3.1 % |

Averaging removes immunity without making Arcane stronger on average: it keeps slightly less than Fire. Arcane is
the school that always does something, never the school that does most. "Lowest of nine" would be a hidden buff;
leave it to Dragon Breath.

### Spells (Standard)

Recovery is ticks / 60 seconds; one game minute is two real seconds.

| Lv | Spell | SP (N/E/M/GM) | Recovery | Effect |
|---|---|---|---|---|
| 1 N | Magic Arrow | 2/2/1/0 | 100/90/80/70 | A dart that always hits: 2 + 1-2 per skill point. Free at Grandmaster. The filler you cast while moving |
| 2 N | Force Wave | 3 | 100 | Monsters in a 90° cone within 4 m are pushed back 2/3/4/5 m and stagger 0.5 s; 1 per skill point damage. The mage's answer to melee (`pushActor` exists in both worlds and in co-op) |
| 3 N | Silence | 3 | 100 | One monster cannot cast spells or fire magical missiles (fire, lightning, acid, energy...) for 1 / 1.5 / 1.5 / 1.5 game minutes per skill point; arrows, bolts, thrown rocks and melee still work. Master: breaks a cast in progress. GM: every monster within 5 m of the target. Diminishing returns: control group |
| 4 N | Arcane Mark | 4 | 90 | The target takes +10/15/20/25 % damage from spells of every school for 1 game minute per skill point; one mark per monster. GM: when it dies the mark jumps to the nearest monster |
| 5 E | Spell Reaver | 10 | 100/90/80 | A burst centred on the target monster (aimed as Implosion is; quick cast takes the monster in view; 2026-12-08), radius 3/4/5 m (E/M/GM): 2 + 1-2 per skill point, and every monster hit has its nine magic resistances **halved** for 1 game minute per skill point. Master: also strips monster buffs. Energy shields take triple damage (Hesper) |
| 6 E | Arcane Missiles | 5 per missile | the volley, then 60 | A volley of 3/5/7 homing missiles, one every 0.4/0.35/0.3 s, each 2 + 1-4 per skill point. Fire and forget: nobody is rooted. Rules below |
| 7 E | Warding Rune | 10 | 150 | A floor rune; a monster within 2 m sets it off: a 3 m blast of 1-6 per skill point and a 2/3/4 s root. Up to 1/2/3 runes, until the party leaves the map |
| 8 M | Power Draw | 15 | 100 | 10 + 1-6 per skill point **every cast**. The first time it hits a given spellcasting monster, half the damage also returns as spell points, shared among the party's casters below full, at most 30. Later casts on that monster are only damage |
| 9 M | Arcane Cage | 20 | 120 | A cage of light at the target point, radius 3 m (M) or 4 m (GM): every monster inside is held (no moving, attacking or casting; it can be hurt) for 2 s + 0.1 s per skill point (M) or 0.15 (GM), at most 6 s. Diminishing returns: paralysis group; bosses hold half. A 15 s cooldown per caster beside the recovery (spells.txt Cooldown Seconds; 2026-12-08) |
| 10 M | Mana Storm | 30 | 110 | A violet storm in a 60° cone up to 7 m (GM: 90°, 9 m): 15 + 2-6 per skill point to every monster in it (Inferno 12 + 2; user, 2026-12-08: a shorter reach, a harder blow). Fixed cost; nothing scales with the mana pool |
| 11 GM | Time Stop | 50 | 250 | 1 + 1 per 10 skill points casts a day, at most 3; 3 s + 0.2 s per skill point, at most 10 s. Rules below |

Arcane Sight, Mana Shield, Blink and the first Mana Storm (spend all spell points) are out. Arcane Cage replaces
Arcane Prison; MM6's Turn to Stone stays a candidate for Earth's page 2.

### Strength (Standard, skill 20, Grandmaster)

| Spell | Damage | SP | Recovery | Damage per second | Damage per SP |
|---|---|---|---|---|---|
| Fire Bolt | 40 | 2 | 1.5 s | 27 | 20 |
| Lightning Bolt | 90 | 10 | 1.17 s | 77 | 9 |
| Implosion | 120 | 20 | 1.5 s | 80 | 6 |
| Incinerate | 175 | 30 | 1.5 s | 117 | 5.8 |
| Sunray (outdoors, daytime) | 230 | 50 | 2.25 s | 102 | 4.6 |
| Dragon Breath (plus splash) | 260 | 50 | 1.67 s | 156 | 5.2 |
| Inferno, everything in view | 52 each | 25 | 1.67 s | | |
| **Magic Arrow** | 32 | 0 | 1.17 s | 27 | free |
| **Arcane Missiles**, 7 missiles | 364 | 35 | 3.1 s with the volley | 117 | 10.4 |
| **Power Draw** | 80 | 15 (first hit on a caster refunds up to 30) | 1.67 s | 48 | 5.3 |
| **Mana Storm**, a cone of 7 m (9 m) | 95 each | 30 | 1.83 s | | |

Round 4 made Missiles the strongest single-target spell because a channel roots the caster; round 5 (user, 2026-12-07)
chose the volley (no root, section "Arcane Missiles: the volley"), so with no price left it sits level with
Incinerate and below Dragon Breath:

| Tier, skill | Arcane Missiles | Best other single target |
|---|---|---|
| Expert, 7 | 3 × 19.5 = 58.5 over 2.2 s: 27 per second, 15 SP | Lightning Bolt 31.5 over 1.67 s: 19 per second |
| Master, 15 | 5 × 39.5 = 198 over 2.75 s: 72 per second, 25 SP | Dragon Breath 195 over 2 s: 98 per second |
| Grandmaster, 20 | 7 × 52 = 364 over 3.1 s: 117 per second, 35 SP | Dragon Breath 260 over 1.67 s: 156 per second |

What it keeps over Incinerate: Arcane resistance (never fully resisted), homing and retargeting (no overkill on a dying
target), and it is available from Expert.

Arcane Mark (+25 %) and Spell Reaver (halved resistances) multiply all of it, and every other caster's damage too.

### Rotation

A character has one recovery timer and spells have no cooldowns, so without a reason to switch the player spams the
best spell. Arcane gives reasons through windows, once-per-target effects and shapes, not through a hidden resource:

- **Windows.** Mark and Reaver last a minute or so and must be renewed; everything cast inside them is worth more.
- **Once per target.** Power Draw's refund rewards opening on each new caster, then it is just an average nuke.
- **Shapes.** Missiles lock the caster for three seconds; Storm needs monsters in front and close; Arrow is quick;
  Runes work before the fight; Cage and Force Wave buy time.
- **Daily.** Time Stop.

Typical sequences:

| Situation | Sequence |
|---|---|
| A boss or a big single monster | Mark → Reaver → Power Draw (if it casts) → Missiles, Missiles... → Arrow while repositioning → renew Mark and Reaver as they fade |
| A pack closing in | Reaver into the pack → Mana Storm, Storm → Cage when they arrive → Force Wave → back off with Arrow |
| Casters at range | Silence the worst one → Power Draw each caster once → Missiles |
| A doorway or corridor | Runes in the door → pull → Storm into the cone as they stack on the runes |
| Going wrong | Time Stop → Cage → reposition → Storm |

In a party Arcane is the support damage school: Mark and Reaver raise every caster's output. Its own damage is steady
rather than peak: Fire, Air and Dark keep the higher raw numbers.

Solo play: the mage's weakness is melee range, where Mana Storm is best. Force Wave, Cage and Runes are there so a
solo mage can stand in Storm's range for a moment. The numbers are not balanced around solo.

### Arcane Missiles: the volley

Round 4 proposed a channel (moving cancels); round 5 (user, 2026-12-07) chose the volley, because in party play one
member's channel would root the whole party. The options weighed were: A, the party holds (moving cancels every
channel); B, the volley; C, different rules by mode; D, a hit on the caster interrupts.

- One cast fires 3/5/7 missiles, one per interval; the caster's recovery covers the volley plus 60 ticks. Nobody is
  rooted; the party moves freely.
- The interval scales with everything that speeds up casting (Haste, MAW's Speed and haste items), as recovery does.
- The whole cost is paid at the cast. A volley ends early only if the caster is disabled or no target is left; the
  missiles not fired are not refunded.
- A missile whose target died goes to the nearest visible monster.
- Turn-based combat: one action that fires every missile.
- Co-op: the server fires the volley; each missile replicates like any projectile.

### Time Stop: rules

| Skill | Casts a day | Seconds |
|---|---|---|
| 10 (the usual Grandmaster) | 2 | 5 |
| 20 | 3 | 7 |
| 35 | 3 | 10 (cap) |

- Every monster on the map freezes: movement, animation, AI, casting and its missiles in flight. Map-wide is simpler
  and more honest than "in view" (a monster behind the door would otherwise walk in).
- The party acts normally; recovery keeps running. Damage lands at once; a monster killed during the stop dies when
  the stop ends.
- Bosses freeze for half the time. Another cast during a stop is refused.
- Per caster, reset at dawn, like Armageddon's counter (`armageddonCastsToday`, 3 a day, 4 at Grandmaster).
- Turn-based: the party gets 1 + 1 per 15 skill points free rounds, at most 3.
- Co-op: one stop for all players, run by the server.

### MAW numbers

MAW damages spells through one pipeline (`CLASSES_SPELLS_SPEC.md` §1.2, `COMBAT.md` spell path): add + dice per
skill point, Ascension scaling of dice and add, × (1 + max(Int, Per)/1000), crit, plus the weapon enchant add
(÷ 2.5 on area spells), then resistance. Arcane needs only base numbers in that shape, set against MAW's own:

| MAW reference | Cost | Damage (add + dice per point) |
|---|---|---|
| Fire Bolt | 2 | 8 + 1-2 |
| Ice Bolt | 4 | 6 + 1-7 |
| Chain Lightning (18) | 10/10/20/30 | 12 + 1-8, up to 4 hits |
| Implosion | 20 | 20 + 1-12 |
| Incinerate | 30 | 19 + 1-21 |
| Psychic Shock | 25 | 25 + 1-25 |
| Inferno, everything in view | 50 | 12 + 1-7 |
| Dragon Breath | 50 | 0 + 1-28 |

| Arcane spell | MAW cost (N/E/M/GM) | MAW delay | MAW damage | Notes |
|---|---|---|---|---|
| Magic Arrow | 2/2/2/1 | 100/90/80/70 | 6 + 1-3 | Not free: MAW's mana regeneration makes a free filler pointless |
| Force Wave | 4 | 100 | 2 + 1-2 | Area: enchant ÷ 2.5 |
| Silence | 6 | 120 (CC) | | MAW's `calcDebuffDuration`, group 2 |
| Arcane Mark | 6 | 90 | | Joins the "additive multipliers after resistance" stage, as Spear GM stacks do |
| Spell Reaver | 15 | 100/90/80 | 5 + 1-3 | Area. Halves the level-scaled resistances (200 → 100: ÷4 becomes ÷2) |
| Arcane Missiles | 7 per missile | the volley, then 60 | 5 + 1-6 per missile | Int and crit per missile; the **enchant add once per volley**, not per missile, or 7 missiles carry it 7 times |
| Warding Rune | 15 | 100 | 8 + 1-8 | Area |
| Power Draw | 20 | 100 | 15 + 1-10 | Refund at most twice the cost, once per monster |
| Arcane Cage | 30 | 120 (CC) | | Group 3 (paralysis); the same 15 s cooldown (MAW keeps the spells.txt column) |
| Mana Storm | 50 | 110 | 10 + 1-11 | Area, cone of 7 m (GM 9 m); about 1.5× Inferno (10 + 1-5) per target in a much smaller area |
| Time Stop | 60 | 250 | | Same casts a day and seconds; MAW's boss rule halves it |

Per skill point at Grandmaster (the dice part, which dominates late; Ascension scales every spell's dice alike):

| MAW spell | Per point per cast | Seconds | Per point per second |
|---|---|---|---|
| Incinerate | 11 | 1.5 | 7.3 |
| Psychic Shock | 13 | 1.67 | 7.8 |
| Dragon Breath | 14.5 | 1.67 | 8.7 |
| Sunray (outdoors, daytime) | 30.5 | 2.25 | 13.6 |
| Arcane Missiles | 7 × 3.5 = 24.5 | 3.1 | 7.9 |

Level with Incinerate and Psychic Shock, below Dragon Breath, as in Standard.

### Looks and sounds per spell

Palette: the existing violet (`arcane_bolt` light 170,100,255), a white core, cyan accents, crisp geometry (rings,
glyphs, hexagonal shards); Dark is black-violet and smoky.

| Spell | Visual | Sound |
|---|---|---|
| Magic Arrow | thin violet dart, cyan streak (procedural projectile) | MM6's own `35magicarrow01` (cast) and `35magicarrow03` (impact), already in `sounds.txt` |
| Force Wave | a translucent violet wall rippling outward, dust kicked up | generated low "thump" |
| Silence | a violet rune over the head, a ring at mouth level (Codex texture, spun) | MM9 `SPELLREAVER` muted, or generated |
| Arcane Mark | a slowly rotating sigil above the target | generated "brand" chime |
| Spell Reaver | a burst of hexagonal shards; resistances shown as a cracked glyph on each monster | MM9 `SPELLREAVER` |
| Arcane Missiles | small homing bolts, cyan trail, a hand glow during the volley | a rising charge, a pop per missile (generated) |
| Warding Rune | a floor decal of a rune circle (Codex texture), pulsing | MM9 `MINE03` |
| Power Draw | violet threads pulled from the target to the party | MM9 `POWERDRAW` |
| Arcane Cage | a rune ring on the floor, bars of light dropping from above into a dome, bars shattering at the end | generated glass-and-metal clang |
| Mana Storm | a cone of violet wind and arcs, arcs jumping to each monster | MM9 `STORM` layered |
| Time Stop | the world desaturates to a cold violet, a ring of clock runes around the party, world sounds low-passed | generated deep "whoom", reversed at the end |

### Open questions

- Arcane in Standard only, or also in MAW; whether the MAW Sorcerer changes.
- These numbers are a first pass: check them with MAW's balance harness (`devdocs/maw/harness`, `solo_sim`) and a
  Standard comparison before building.

## 5. Effects (VFX)

Our layered projectile system (core, head, trail, body tone, accents; `PROJECTILE_VFX_ALL_PROPOSAL.md`) covers most
new projectiles by recolouring and re-weighting: Magic Arrow, Spirit Arrow, Fire Blast's fan, Arcane Missiles, Poison,
Column of Fire (falling like Starburst and Meteor Shower). Generated by `tools/fx/generate_projectile_textures.py` and
`generate_projectile_effects.py`. For the rest, by kind:

| Kind | Route | Spells |
|---|---|---|
| Projectiles and bursts | Procedural layers, school palette | arrows, Fire Blast, Arcane Missiles, Column of Fire, Chain Lightning arcs |
| Flat magical shapes | Codex image generation of single textures (rune circles, sigils, glyphs, a screaming face), animated procedurally (spin, scale, noise dissolve, scroll) | Warding Rune, Arcane Cage, Time Stop, Curse, Silence, Spell Reaver, Death's Touch |
| Physical things | 3D models through the existing Meshy/Blender routes; shells with UV scroll for fire and wind (the elemental route) | Arms of Earth (stone hands rising, an animated clip), Phantom Fighter (the sacrificed weapon with a ghost shader), Ring of Fire and Column of Fire shells, Turn to Stone crust |
| Screen and portrait effects | Existing aura and portrait bindings (`spell_auras.yml`, `spell_fx.txt`) | all buffs, Guardian Angel, Fleet Foot, Mana Shield |

Image generation suits single textures, not flipbooks: frame-to-frame coherence and clean alpha are poor, so motion
comes from the procedural side.

Arcane palette: the existing violet (`arcane_bolt` light 170,100,255) with a white core and cyan accents, drawn with
crisp geometric shapes (rings, glyphs, hexagonal shards). Dark is black-violet and smoky; the shape language, not
only the hue, keeps them apart.

Online sources, under the project rule (commit only CC0/CC-BY or our own art; paid packs are reference only):
- Kenney's particle pack (CC0) for generic sparks, smoke and flares.
- OpenGameArt, filtered to CC0/CC-BY.
- Original series art: MM9's `CLIENTFX` and sprite textures, as for other MM9 content.

## 6. Sounds (SFX)

In order of preference:
1. Original series sounds. Our `sounds.txt` already carries some MM6 spell sounds (`08fireblast03`, `24coldbeam03`,
   `63feeblemind02`, `95fingerofdeath01`, `Sacrifice2`, `40stonetoflesh03`), all present in
   `assets_dev/engine/audio/`. MM9 has
   cast and impact WAVs for its spells: `ARMSOFEARTH01/03`, `COLUMN01/03`, `CURSE`, `DEATHSTOUCH`, `DISEASE`,
   `EBLAST01/03`, `ELEMENTALAURA01/03`, `FAITH`, `FLEETFOOT`, `LEGGIB(LOOP)`, `MINE03`, `NATARMOR`, `PHANTOMFIGHTER`,
   `POISON01/03`, `POWERDRAW`, `PURIFY`, `RESISTDEATH`, `SPELLREAVER`, `STORM`, `SWARM`, `TRANSFUSION`.
2. ElevenLabs sound effects (already used for the Lizardfolk voices) for what has no original: the Arcane set
   (Blink, Mana Shield hum, Time Stop, Mana Storm), Ring of Fire whoosh, Guardian Angel. Check that the plan's terms
   allow redistribution in our open repository.
3. Layering existing MM sounds with `sox` (pitch, reverse, layer, filter) for variants of one family.
4. CC0 libraries: freesound.org filtered to CC0, Kenney audio packs. Sonniss GDC bundles are royalty-free in games,
   but the raw files may not be redistributed, so reference only.

Every new sound is levelled to the MM loudness of its neighbours.

## 7. Suggested order

1. Decisions: which spells (section 3), Arcane option A or B, Standard only or also MAW, and whether MM9 ideas are
   welcome in the engine list.
2. Mockup: page 2 for two schools and the Arcane page, with new icons by Codex image generation, in a viewer page
   (the MAW class-book route).
3. Engine plumbing: spell id block, pages from data with a page-turn corner, books and scrolls, guild stock.
4. Pilot four spells end to end, with effects and sounds: Ring of Fire, Turn to Stone, Lucky Day, Magic Arrow.
5. The rest, school by school; Arcane last, since it needs the skill.

## 8. Arcane art, effects and sounds (made 2026-12-07)

Review page: the Artifact "Arcane school review" (spellbook page, in-game captures per spell, every sound variant, a
playable Time Stop mock-up). Study folder: `level_generation/ui/arcane_school_20261207/` (its README lists the
scripts and how to rebuild each part).

- **Spellbook page.** Eleven pictures, the medallion and the tab by Codex image generation from the original pages.
  The pictures sit in a two-by-three grid per page in reading order (the medallion takes the left page's first
  cell), Novice to Grandmaster, nudged by `scripts/layout_page.py` so gaps are even (`layout.json`; the user found
  the Fire page's slots left free spots while some pictures crowded). The engine's spell elements take the centres
  from `mockup/page.json`, not the Fire page's. Runtime x2 icons are in the study's `runtime_x2/` (`sbar000`,
  `sbar01a/b`..`sbar11a/b`, `stard/staru`), installed 2026-12-08.
- **Tab place (decided 2026-12-11, the user's request).** The Arcane tab first sat in the right column under Dark (a
  tenth fixed place), which left the racial pages closing up on a debug character with every page. The user marked the
  left page's edge strip (the book's left 38 px, from the top down to the four buttons) for the new schools: Arcane
  and Summoning (and a later school, a possible Witch, say) now stack there from the top, only those the member has,
  as 40 x 35 left-facing tabs (`stard_l/staru_l`, `stsmd_l/stsmu_l`: the original tab mirrored with the emblem coin
  pasted back unmirrored; Summoning got its own emblem, a paw in a summoning circle, by Codex image generation).
  The right column keeps Fire to Dark at nine fixed places (`SpellbookFixedTabCount` 9) and stacks the racial pages
  below at full pitch. The school definitions carry the column (`SpellbookSchoolUiDefinition::column`) and list the
  right column top-down, then the left: MAW's Tab key, the first page a member sees and the Battle Orders spell
  list follow that order (Arcane now after the racial pages). The MAW class books share the frame, left strip
  included, so their tabs do the same. Study and captures: `level_generation/ui/spellbook_left_tabs_20261211/`.
- **Effects.** 24 effects in `engine/effects/authored/projectile_library.yml` (`arcane_school_effects()` in
  `tools/fx/generate_projectile_effects.py`) and five sprites (`arcane_rune_circle`, `arcane_clock_ring`,
  `arcane_mark_sigil`, `arcane_silence_sigil`, `arcane_shard`). Nothing binds them until the spells exist.
  Force Wave and Mana Storm point along local +X: spawn them with the caster's yaw.
- **Sounds.** 19 ElevenLabs jobs × 3 variants (891 credits) in `level_generation/sounds/arcane_school_20261207/`;
  the user picks by ear in the review page (`choice:` in `picks.yml`). Magic Arrow keeps MM6's `35magicarrow01/03`.
- **Time Stop presentation (engine work with the spell).** Cast: `time_stop_cast` sound, a white-violet screen
  pulse. Held: the world drained to a cold violet with darkened edges, the dial (`hud_time_stop_dial.png`,
  `hud_time_stop_hand.png`) top centre, its hand sweeping once over the stop and the number counting down,
  `time_stop_loop` under it, `time_stop_tick` each second and `time_stop_tick_final` for the last three. End:
  `time_stop_end`, a pulse, colour back. The dial is a HUD draw ([HUD rendering](../HUD_RENDERING.md)).
- **Renderer limit found.** An effect sprite whose centre is behind the camera is dropped, and one covering most of the
  view fades. A floor ring centred on the party is therefore drawn in pieces (`ground_ring`, `ground_ticks`), and
  floor sprites sit 18-26 units up so short grass does not hide them (tall grass still does).

## 9. Guilds, spellbooks and teachers (decided 2026-12-07; after release 3.12)

Not for 3.12; built in a later release. The buildings, their sites and the teacher houses are a level project:
[Arcane guilds](../../level_generation/projects/arcane_guilds/README.md) (models, textures, sites, the map build).

### User decisions

| World | Arcane guilds (new buildings) | Expert | Master | Grandmaster |
|---|---|---|---|---|
| MM6, Enroth | Free Haven, New Sorpigal | 2 teachers | one teacher for Master and Grandmaster together | (same) |
| MM7, Antagarich | Harmondale, the Bracada Desert | 2 | 1 | 1 |
| MM8, Jadame | Ravenshore | 2 | 1 | 1 |
| MM9, Chedian | none | the elemental magic teachers teach Arcane too | (same) | (same) |

- Each world gets its own building style (MM6, MM7 and MM8 towns look different): new BModels with textures by
  Codex image generation, appended to the town maps.
- MM6's teachers move into empty houses (MM6 towns have doors with no occupant).
- Teachers are new NPCs, one skill each, like every MM teacher; existing teachers do not take the Arcane topics.

### Teacher houses and solo rules (user, 2026-12-08)

The user accepted the survey's teacher houses (`level_generation/projects/arcane_guilds/survey/<world>/sites.yml`)
with one change, and asked for the whole school to be implemented (skill, spells, Standard and MAW numbers, solo-play
rules, guilds, books, teachers):

| World | Expert | Expert | Master | Grandmaster |
|---|---|---|---|---|
| MM6 | New Sorpigal: a new female teacher, second resident in the house of the Expert Fire Magic teacher | Eel Infested Waters, house 1241 | Silver Cove, new house 1613 (Master and Grandmaster; first Paradise Valley 1386, moved 2026-12-08: too dangerous) | (same) |
| MM7 | Harmondale, Bowes Residence (1105) | the Bracada Desert, Benson Residence (1119) | Steadwick, Eversmyle Residence (932) | the School of Sorcery (`7d14.blv`) entrance hall |
| MM8 | Ravenshore, the Hostel (900) | Dagger Wound, Aislen's House (879) | Shadowspire, House of Benefice (594) | Alvar, Greydawn Residence (533) |
| MM9 | the elemental magic teachers Peterk Olin (Guberland) and Bryan Hrutssen (Thronheim), Expert and Master | (same) | (same) | Gudlaug Eitrissen (Lindisfarne) |

Solo play (solo action mode) differs from party play in two spells:
- **Time Stop:** in solo play the recovery after the cast is very short, so the lone hero can act during the stop; in
  party play it is long (a support spell: the rest of the party acts while the caster recovers).
- **Arcane Missiles:** solo play has its own rule (section 4, "Arcane Missiles: the volley", solo row).

### What was weighed (the answer before the decisions)

- Guild stock follows the house type in code (`HouseServiceRuntime.cpp`, `guildMagicSchools`; the skills a
  house teaches in `HouseTable.cpp`, `deriveOfferedSkillsForHouseType`): Jadame's Elemental Guild sells the four
  elements, the Self Guild the three self schools, a "Spell Shop" type (all nine) exists in code but no house uses it.
  Enroth and Antagarich have one guild type per school. Jadame's four Elemental Guilds sell up to spell 4 (Dagger
  Wound), 7 (Ravenshore), 10 (Regna) and 11 (Alvar); `house_rules.txt` "Spellbook shops" holds the levels.
- Selling Arcane in Jadame's Elemental Guilds (no map work) was the first proposal; the user chose an Arcane guild in
  Ravenshore instead, so the three worlds work alike.
- Selling Arcane in the Light guilds was rejected: Celeste opens only to Light-path parties, which would lock Arcane
  Grandmaster books behind the Light/Dark choice.
- Teachers are data: `teacher_topics.txt` (topic, skill, mastery, text), the NPC rows in `npc.txt` (each world has
  its own named set; Jadame and Antagarich share the topic rows 336-362, Enroth has 1537-1554: Antagarich's Expert Light
  teacher is Ethan Lightsworn in Bracada, Jadame's is Archibald Dawnsglow in Ravenshore, and Jadame's teachers each
  live alone in a house named after them; in Antagarich Grandmaster Light and Dark are also taught by story figures,
  Gavin Magnus and Archibald Ironfist), `teacher_autonotes.txt`, the Ledger
  of Teachers (`teacher_ledger.yml`) and `trainer_places.txt` (generated by `tools/trainer_places.py`).

### Engine and data work (with the spells)

1. A house type "Arcane Guild": school 9 in `guildMagicSchools`, "ArcaneMagic" (and Learning) in
   `deriveOfferedSkillsForHouseType`, the spellbook house list (`isSpellbookHouseType`), the house interaction kind
   (`HouseInteraction.cpp`). Better: move the house-type tables from code into data while doing it.
2. House rows (engine `house_data.txt`, one per guild) with guildmaster, picture, hours and the spellbook level row
   (proposal: New Sorpigal and Harmondale up to spell 7, Novice and Expert; Free Haven, Bracada and Ravenshore up to
   11). Guild interior pictures by Codex image generation in the style of each world's guild pictures.
3. Teacher topics (Expert, Master, Grandmaster Arcane Magic; MM6's combined teacher carries the Master and the
   Grandmaster topic), NPC rows in the teacher houses, teacher autonotes, `tools/trainer_places.py` rerun, the ledger.
4. MM9: the elemental magic teachers' rows gain the Arcane topics. Where MM9 sells Arcane books is open.
5. Arcane spellbook items, guild stock, scrolls, loot (section 7, step 3).
6. Items with +Arcane (done 2026-12-11): the ring and amulet special "of Arcane Magic", Standard's id 74 (half the
   trained skill), MAW's 81 (item power / 4 + 5, at most the trained skill), rolled as "of Fire Magic" is; with it "of
   Summoning" (75, MAW 82) for the Summoner ([ARCANE_IMPLEMENTATION.md](ARCANE_IMPLEMENTATION.md) step 8).

### Saves

Appending BModels changes each town map's layout identity ([Saved map states](../SAVED_MAP_STATE_IDENTITY.md)): a
save's state of Free Haven, New Sorpigal, Harmondale, the Bracada Desert or Ravenshore resets when the party next
enters (chests, actors and ground items back to the map's start; the party, quests and the other maps keep). Say so
in the release notes, or ship the five maps in one release with other map changes.

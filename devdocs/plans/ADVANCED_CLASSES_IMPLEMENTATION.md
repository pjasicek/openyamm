# The Barbarian, the Jarl and the Marksman: implementation plan and progress

The three classes of [CLASSES.md](../hotn/CLASSES.md) ("The Jarl", "The Barbarian", "The Marksman") built end to end
(user, 2026-12-11), alongside the Summoner ([SUMMONER_IMPLEMENTATION.md](SUMMONER_IMPLEMENTATION.md)), on the layer
foundation that work laid. This file is the hand-off: each phase lists what is done, where, and what is left. Update it
as work lands. The design lives in CLASSES.md; this file holds only build decisions and progress.

## Handoff to the next orchestrator (2026-12-11, 19:20)

The first orchestrator session stopped here at the user's request. Everything below is uncommitted in the working tree.
A second orchestrator ("Advanced classes implementation plan") took over at 19:20: phase 4's tests rerun, phases 5,
6a (page art, icons, class pictures, SP texts) and 6b (effects, sounds) started as background agents. The Summoner
session has also handed off (`summoner_implementation/HANDOFF.md`) and no longer runs: its files are shared now.

**State**

| Phase | State |
|---|---|
| 0 Toggle removal | built, tests green |
| 1 Foundation (registry, three lines) | built, tests green |
| 2 Class bars | built, tests green (save version 219) |
| 3 Ability pages, battle orders | built, tests green (save version 220; ability spell rows 155-160) |
| 4 Weapon rules, knockback, point-blank, Knight-only items | built, tests green (co-op rerun with phases 5-6) |
| 5 Marksman damage, MAW blasters | built, uncommitted (no save version; co-op wire of the party missile request changed, protocol 29 already raised); test results in its Progress entry |
| 6 Presentation | 6a (page art, ability icons, class pictures, bar texts, translations) and 6b (effects, glows, sounds) built, uncommitted; Progress entries "Phase 6a" and "Phase 6b" |
| Barbarian solo page (Terrify, Whirlwind) | built, uncommitted (save version 221); Progress entry "Barbarian solo page" |
| Jarl Thunder Bolt (Runes page: Thunder Rune, Thunder Bolt, Thunderclap; Frenzy and Whirlwind sounds) | built, uncommitted (save version 222); Progress entry "Jarl Thunder Bolt" |
| 7 Calibration and the release gate | calibration and the last calls built, uncommitted (no save version); all MAW gated cells in the band, Thunderclap 1.6 / 1.0 a minute; the Barbarian on two-handed swords since 2026-12-12 (the user; Sword M/M/G, Axe never Grandmaster, never a shield, a two-handed sword in the kit, leather with Armsmaster and Leather M/M/G, MAW's own Sword row, Whirlwind 8 spins, every hit taken filling the bar by its size): MAW party 1.53 / 1.29 / 1.38, solo 1.55 / 1.41 / 1.38 against the best of three Champions (L50 accepted over, three deciders), Standard 1.42 / 1.41 / 1.26 (paragraph "Barbarian on two-handed swords" in the Progress entry); since Enrage
replaced the held-Rage bonus and the L200 fix (2026-12-12, ruling block above) MAW party 1.37 / 1.17 / 1.39, solo
1.21 / 1.15 / 1.41, Standard 1.44 / 1.44 / 1.22; the rest of Standard in the band against the best Knight; clear time is a reported sanity check, not a gate (the Jarl at 10 above the best Knight, accepted); Progress entry "Phase 7", [RESULTS.md](../maw/solo_sim/advanced_classes/RESULTS.md) |
| 8 Release gate | resolved 2026-12-12: phase 7's numbers are in, so the creation offers stay on (they were never emptied in the tree, and no release carried the classes); MAW mercenaries read the same offers (Promotions and mastery entry); no release-checklist line is needed |
| Promotions and mastery, translations, open points | built, uncommitted; Progress entries "Promotions and mastery", "Translations", "Open points (co-op Whirlwind, turn-based arms, scenario seed)" |
| Playtests and the full pass | done 2026-12-12: party and solo playtests (Progress entries "Playtest (party)", "Playtest (solo)"), every finding fixed; full pass from a fresh build: unit 3649/3649; advanced_classes, summoner, rulesets, turn_based 171/173 and MM6-MM9 plus root worlds 132/133 in the batch, the three failures passing 3/3 alone except `rulesets/maw_solo_multishot_carnage_no_flinch`; co-op 117/117, and 117/117 over a 40/10/0 line. That scenario's second Tree had spawned 240 east of its asked spot since c5ecad9bde (2026-11-28: spawns step out of another body's room), so its position check failed; the scenario now spawns it there (318 from the first, still in the blast), 3/3 |

**Next steps, in order**

1. Phase 4's tests, from a private copy of the binary: the full unit suite; scenario suites `advanced_classes/`,
   `summoner/` (the Summoner session asked for this after the drop guard), `rulesets/`; the MM6-MM9 outdoor
   scenarios (the outdoor push guard touches Force Wave and MAW's Dragon push); `tests/scenarios/coop/run.sh` with and
   without `COOP_LINE`. Known failures not ours: `rulesets/maw_solo_multishot_carnage_no_flinch`; flaky
   `summoner/pets_standard_solo`, `rulesets/maw_endless_arena_level`. Send the Summoner session the phase 4 list of
   shared world changes (in its Progress entry) if a pet scenario fails.
2. Phase 5 as written in Phases and CLASSES.md "The Marksman". The brief used for the stopped agent covered: the two
   passives in both rulesets (before MAW's crit, outside the Barbarian/Jarl +60 % cap); MAW-only Marksman blaster on the
   Bow skill (bow ranged rows at the same item power, delay ÷ 1.7 from Master, lowest resistance from Grandmaster,
   the blaster's own enchantment); MAW base rows and the Blaster I-V / Blaster Rifle I-V ladders through MAW's patch
   files only; Hesper's Cannon and Shotgun on the same rules; Mana Shield to Master; tooltips. Item enchant tables are
   the Summoner session's (it added "of Arcane Magic" and "of Summoning"): ask before touching them.
3. Phase 6: replace the placeholder page art and icons (the Runes page shows Summoning's wolves under an "ARCANE"
   banner; 18 placeholder PNGs `sbfu*`, `sbru*`, `stfu*`, `stru*` in `engine/icons_x2`), the "no SP" text in the
   battle orders header and the Quick Reference "SP" label for bar classes, effects, sounds (ElevenLabs cap 10,000
   credits for this work).
4. Phase 7 and phase 8 (release gate): the classes stay off character creation and mercenaries until the numbers
   are in.

**Settled by a decider (second orchestrator, 2026-12-11)**

- The Marksman's Body Building: Expert, Master, Master **under MAW only** (`layers/advanced_classes/rulesets/maw/
  class_skills.txt`), as MAW's Archer line (`rulesets/maw/patches/class_skills.txt` 279-281); Standard stays Expert,
  Expert, Expert, as Standard's Archer line. Why: at his party cap (Expert) he places 19-20 of 23 late on Doom, Road
  to Insanity and Beyond Madness (MARKSMAN_BLASTER_RESULTS, top section), the bottom third phase 7 names; solo it
  changes nothing (Lone Discipline). Confidence medium-high (party fights are not simulated): phase 7 may reverse it.

**User requests, 2026-12-11 evening (second orchestrator)**

- **Blaster shots are always energy** (user): the Marksman's MAW blaster keeps energy at every Bow mastery (unresisted,
  as MAW's blasters); the Grandmaster lowest-resistance rule is dropped. Phase 5 follow-up.
- **Two cast sounds replaced** (user): Cleave plays the game's existing Cleave sound (the solo talent's
  `talent_cleave`), Thunderclap the supplied Warcraft III `ThunderclapCaster.wav`, one sound a cast however many
  monsters it strikes. Both through `level_generation/sounds/advanced_classes_20261211/install.py` (`REUSED`,
  `SUPPLIED`); `presentation_sounds_looks.yml` claps three monsters and still expects sound 47205 once.
- **Class traits** in Choose Class, and the same class view in game by right-clicking the character screen's
  name/class header (user). Agent "class info", Progress entry "Class info".
- **Fourth abilities: parked, not built** (user, later the same evening: "lets not overcomplicate, lets keep the ideas
  but continue with the 3 talents maybe community will have some ideas"). The classes keep three abilities each and
  the Grandmaster strengthening as built; the ideas and the deciders' ruling below stay as a proposal for when the
  community weighs in. Original request: the Jarl's **Avatar** (Warcraft III's Avatar as the
  model: % more HP, armour, resistances and damage, 20 s real time (turn-based: world seconds), a cooldown, costs
  100 % Runic Power, a "filter" over his portrait while in Avatar form); the Barbarian's fourth by deciders.
  **Avatar's sound: ElevenLabs** (user: not the Warcraft III file, whose "For Khaz Modan!" does not belong in this
  world; no voice line naming another setting). Placement and numbers: three deciders, then a build agent.

**The Barbarian's solo page: Terrify and Whirlwind** (user, 2026-12-11: "2 talents for the barbarian for solo play
... can be fear (with cooldown), can be whirlwind (ultimate) - activate and it will basically spin around, dealing aoe
damage"; ruling by one decider; numbers are first values for phase 7). In a MAW solo run (talents active) the Fury
page is Terrify (Novice, in Cleave's place), Second Wind (Expert), Whirlwind (Master, in Frenzy's place); party play
and Standard solo keep Cleave, Second Wind, Frenzy. New `talent_run: only` (shown only in a MAW solo run). Rows 161
Terrify, 162 Whirlwind. "Fear" (spell 122) and "Mass Fear" (63) are taken names, hence Terrify.

| Item | Terrify (161, Novice) | Whirlwind (162, Master) |
|---|---|---|
| Cost, cooldown | 20 rage; 30 s - 0.1 s a Fury point, at least 20 s | the full bar; 60 s from the cast |
| Effect | a roar: every hostile monster within 1024 around him (user, at every rank) flees (the engine's monster fear, `fearRemainingSeconds`) for 4 s + 0.05 s a point, at most 8 s; damage from the party frees that monster (`breakFearAndControlOnPartyDamage`); no resistance roll, undead too (a war cry, not Mind magic) | 6 spins, one each 0.5 s (3 s; attack speed does not change it); each spin strikes every monster within melee reach (407.2) all around for (40 + 0.25 s) % of a whole blow (both weapons at their pair share), at most 60 %, one damage and crit roll per monster per spin |
| MAW crowd control, bosses | the fear-and-control diminishing-returns group (`classAbilityHoldSeconds`); bosses and Unstoppable half | - |
| Rage | - | bonus held at the full bar's value for the spins (Frenzy's rule), inside the +60 % class cap; spin hits give no rage (hits taken still do) |
| While active | - | he can walk (normal speed, the camera does not turn; first-person weapons sweep the view each spin); no attacks, abilities or talents meanwhile |
| Arms talents | - | Battle Frenzy and Onslaught apply, Bloodthirst leeches from spin hits; Sweeping Blows does not trigger; no per-attack/hit/crit cooldown refunds, kills count (`cooldown_per_kill`) |
| Grandmaster | none (user: 1024 at every rank) | 8 spins (4 s) |
| Turn-based | duration in world seconds | one action: every spin lands at once (one roll each), no movement, then his melee recovery |
| Look, sound | dark red ground shockwave ring to the radius, short camera shake; a new ElevenLabs guttural roar (not the Demoralizing Shout's) | red-grey swirl trails at waist height; first person: a spinning clip for the hands, both weapons sweeping a full circle each spin (user); an ElevenLabs whoosh each spin, the ordinary hit sounds per monster |

Default orders, one list for the class kind (filtered to known spells, so it serves party and solo): Second Wind (own
HP below 40 %), Whirlwind (bar 100, target in melee reach), Frenzy (bar 100), Terrify (own HP below 60 %, target in
melee reach), Cleave, Melee. Why it is not a repeat: Terrify is cheap, short and broken by damage (an escape that makes
room for Second Wind), the Shout a full-bar 30 % damage cut that holds; Whirlwind is a 360° moving burst on a long
cooldown beside the Arms Cleave's 120° arc. Confidence: Terrify medium-high, Whirlwind medium.

Amended 2026-12-12 (the user: "whirlwind - make it last 1 second more (so more attacks overall as well)"): 8 spins
(4 s), Grandmaster 10 (5 s), one each 0.5 s as before. The loop, the swirls, the first-person spins (turn-based 2x)
and the co-op guest's path follow the count. Measured: Whirlwind 2.9-4.6 a minute at L200 and late, the solo page
1.32 / 1.55 / 1.41 / 1.38 of the best of three Champions (L10 / L50 / L200 / late).

**The Jarl's Runes page: Thunder Bolt replaces Fire Rune** (user, 2026-12-11: "move the shock weapon ... to first
slot and on 2nd slot we would have thunder bolt ... throw a hammer ... heavy damage (based on weapon damage) and
stunning it ... very low recovery rate, like one would mash mash then thunderbolt then mash mash"; impact sound the
supplied Warcraft III `ThunderBoltMissileDeath.wav`; ruling by one decider, numbers first values for phase 7).

| Row | Mastery | Ability |
|---|---|---|
| 158 | Novice | Thunder Rune (from Master; numbers unchanged: cost 35, 10 s, cooldown 15 s; GM cost 28, cooldown 12 s) |
| 159 | Expert | **Thunder Bolt** (new) |
| 160 | Master | Thunderclap (from Expert; `blow_percent` 100 -> 150 as the capstone; push, 1.5 s stun, cooldown unchanged; GM cone 120°) |

Fire Rune is removed completely (row, effect, `fireRuneSeconds`, its hit sound, weapon glow, console option, co-op
merge line, vignette, cast and hit sounds, aura); its sources stay in `level_generation/` as the record. Rows are
renumbered in place (mastery comes from the row's position on the page) so 161-164 stay as they are.

| Thunder Bolt | Ruling |
|---|---|
| Cost, cooldown | 15 Runic Power; 6 s (GM 5 s), no skill scaling |
| Target, range | one hostile monster in sight within 1536 (party: the chosen target; solo: along the aim); none in range: refused (its order skipped) |
| Projectile | a spinning hammer (new `projectile_hammer.glb` from `assets_source/.../item_hammer3.glb` via `tools/install_model.py`; side-axis spin ~720°/s), speed 3072, straight, walls stop it; storm-blue trail (`runes_thunder_bolt`), blue-white impact flash |
| Damage | (100 + 1 x skill) % of a blow, at most 150 %: Thunderclap's `blowDamage` (whole attack profile, one roll, the ruleset's crit and built-in bonuses); physical (it is the hammer) |
| Not a melee blow | no Thunder Rune leap, no knockback, no mace stun roll, no critical interrupt, no Runic Power gain (a kill still gives 15) |
| Stun | 1 s; Standard whole; MAW group-3 diminishing returns (`classAbilityHoldSeconds`, shared with Thunderclap and the interrupt); bosses and `ignoresCrowdControl` half |
| Recovery | a third of his current melee recovery, as his next recovery (real time and turn-based alike): attack, attack, bolt, attack, attack |
| Cap, solo | a hit of its own, outside the +60 % cap; kept in a MAW solo run (`talent_run: true`); MAW counts its hits as class-ability spells (Thunderclap's open point fixed for both) |
| Sounds | launch `StormBoltLaunch.wav` (same supplied folder; check it has no voice line, trim to ~1 s with a fade), impact `ThunderBoltMissileDeath.wav`, both `SUPPLIED` in the sounds installer; the freed ids 47204 (launch) and 47207 (impact) |
| Orders | Thunderclap (bar 100), Thunder Rune, Thunder Bolt, Melee |
| Saves | next free save version: 220/221 saves drop `fireRuneSeconds`, drop order and cooldown entries for 158, remap 160 -> 158 and 159 -> 160, then `addUnlockedOrder` for members who know Thunder Bolt (test saves only: no release has a Jarl) |
| Page | Thunder Rune's picture to slot 1, Thunderclap's to slot 3, a new painted Thunder Bolt picture for slot 2 (6a pipeline); `spellbook.yml` rects, `spell_auras.yml` (158 is Thunder Rune's) |

Estimated single target: +16 % mid game, +10 % late against Fire Rune's +7-11 % and ~+17 %. CLASSES.md's "fire and
lightning" identity becomes "lightning and the hammer". Confidence medium (numbers), high (rows, orders).

**Frenzy and Whirlwind sounds (user, 2026-12-11).** Frenzy's cast becomes a supplied Warcraft III orc spell sound
(`wc3sfx-spells-orc`; picked `BerzerkerCaster.wav`, `BloodlustTarget.wav` if it has a voice line); Whirlwind plays
the supplied `HeroBlademasterWhirlwind.wav` as one loop for the whole spin instead of a whoosh per spin (47211 keeps its
id). Both `SUPPLIED` in the sounds installer; the ElevenLabs takes stay in `out/`.

**Finishing calls (user, 2026-12-11: "do all, where you are not sure, spawn 3-5 subagents and agree on a decision
to go ahead. it is VERY likely that barbarian/jarl will come out a bit strong, e.g. compared to troll or knight, thats
OKAY for me"; three deciders, unanimous on 1-3, call 4 the median of their numbers).**

1. The Emerald keeps Blaster V -> Blaster Rifle V (MAW's end-of-family rule, `MawCraftingRules::upgradeBaseType`;
   both are one-hand `Weapon`); Blaster Rifle V ends the line.
2. Ordinary damage knockback (`actorKnockbackVelocity`, live hit and death) skips immobile monsters in every world,
   by the same check as `pushActor` (placed `immobile`, MM8's Immobile kind, Stationary); the hit reaction plays.
   OpenEnroth never moves a speed-0 actor; ours cannot walk home, so each nudge was permanent drift.
3. Arc (an Arcana talent a Jarl cannot take) does not chain from Thunder Bolt; the `!thunderBolt` special case becomes
   a general rule that class-ability rows take no spell talents.
4. Phase 7's band (ratio of damage per second to the Champion, Knight line; Marksman to the Archer line's bow):
   inside it nothing changes, outside it the number moves to the nearest edge.

| Class | L50 floor / ceiling | L200 | L500 |
|---|---|---|---|
| Barbarian | 1.10 / 1.45 | 1.15 / 1.60 | 1.25 / 1.75 |
| Jarl (single target) | 1.05 / 1.50 | 1.10 / 1.60 | 1.10 / 1.60 |
| Marksman (bow) | 1.05 / 1.50, not in the bottom third on survival from Hell up | same | same |
| Marksman blaster / his bow | 0.90 / 1.10 | 0.90 / 1.10 | 0.90 / 1.10 (÷ 1.8 on Doom and RtI if above) |

No hard limits on strength (user, 2026-12-12: "I said they may be stronger and that it would be FINE if it wasnt
completely out of bounds"): the ceilings are the only out-of-bounds line. The Seraph, Dragon, War Troll and Minotaur
Lord are reported as context, not tuned to; this overrides CLASSES.md's "never above the Dragon and Seraph". Kept as
floors and weapon parity, not caps: the Marksman not in the bottom third on survival, his blaster within ±10 % of his
bow. Party runs: replacing the Knight may cut clear time up to 25 % (flagged only if far beyond).
Standard: the same band against Standard's Knight/Archer at levels 10/30/60, no new class above Standard's best on
scenario clear time, the Jarl's stun counted. Tune per-point numbers first, the CLASSES.md guards last.

**Bar gain follows WoW's rage (user, 2026-12-12: "look up e.g. WoW's formula how he gains rage ... we would apply
the same probably for the runic power ... dont invent stuff which may be completely unbalanced").** Source
warcraft.wiki.gg/wiki/Rage: current retail normalises auto-attack rage to a fixed amount per second of swing (~6.1/s
for a plain warrior), Cataclysm's off hand gives 50 %, 8.0.1's damage taken gives 3 a hit at most once a second, no
kill rage, out-of-combat decay 1.25/s, cap 100. Both bars: 6 per second of recovery for the main hand, 3 for the off
hand, per hand that lands (the Jarl's maces only); 3 a hit taken, once a second; nothing on kills; drain 1.25/s after
4 s. Kept: 100 maximum, the 20/s guard, the Barbarian's x1.5 below half health (the HotN pack's design), the damage
rules. The MAW solo Arms path keeps its own rage rules. Calibration measures with these.

Amended 2026-12-12 (the user: "the rage is ramping up too slowly; every attack received should ramp up the rage:
some minimal value + more if the blow is big, based on % health, similar to him hitting"; three deciders, unanimous,
from five measured variants): every hit taken that takes HP gives 3 + 1 for each per cent of the full HP it took, at
most 25 a hit, on both bars; the once-a-second gate is gone (WoW's older rage from damage taken grew with the blow).
The 20/s guard, the 100 maximum, the x1.5 below half health and the 6/3 a second of swinging stay (8/4 was not
needed). From an empty bar against one monster a full bar came 10.3 -> 8.5 s at MAW L50 and 8.8 -> 5.4 s at Standard
level 30 (RESULTS.md, "The user's second round").

**The Jarl out of band (phase 7 measurement, 2026-12-12; three deciders, majority, numbers by median).** With
WoW's rage rules the Jarl measured MAW 0.91-1.26 / 0.69-0.91 / 0.59-0.77 of the Champion (L50/200/500; the gap is
speed from skill points: Mace has none in MAW, the Axe +37 % at GM; there is no MAW delay floor), Standard 1.79 /
1.62-1.68 / 1.18-1.24 (two maces at full dice), Thunderclap 0.4 a minute (Rune and Bolt spend the bar first), page /
plain blow 0.87-1.03. Ruling: (1) MAW, the Jarl only: `maw_skill_speed` on his class_weapons entry, the Axe's row
0/0/1/1/1 % a Mace point, paid once (the Sword's 0/0/1/1/2 if L500 stays under 1.10); MAW's Mace row unchanged.
(2) Standard only: a pair share on both maces' damage (the two_hander_pair path) 0.7, 0.65 if L10 stays above 1.50;
the Standard table's gear matched by tier first. (3) All three Runes abilities recover in a third of his melee
recovery; Thunder Bolt costs 10; Thunder Rune and Thunderclap unchanged (Thunderclap from 80 with the whole bar if
under 1.5 a minute). (4) Thunder Rune with no other monster within 512 strikes the struck monster for (15 + 0.15 x
skill) %, at most 30 %, Air. Re-measured together; inside the band nothing more changes. Built (Progress, "Phase 7"):
the Sword's row was needed (the Axe's left late at 0.97), 0.65 (0.7 left level 10 at 1.61) and Thunderclap from 80
(0.1-0.9 a minute from a full bar); the Jarl then measured 1.23 / 1.13 / 1.16.

**Phase 7's last calls (2026-12-12; three deciders, majority).** (1) Thunderclap (still 0.1-0.9 a minute from 80:
late MAW fights last 2-5 s and Rune and Bolt come back ready each group) costs a fixed 40, cooldown unchanged, order
at 40 and in reach (measured 1.72 / 1.18 a minute at L200 / late; rare on Hard and Hell accepted). (2) The Jarl is
gated on real groups like every class; single target is context; the lone rune strike takes the jump's share
(25 + 0.25 s) %, at most 40 %. (3) Standard's over-ceiling cells came from the reference: the table lacked the Knight's
best Standard builds (spear or mace and shield, two swords from Sword Master, the two-handed axe at matched tiers);
rerun against the best of them with tier-matched gear and a continuous clock before any cut; the Jarl's pair share
moves only if a cell is out; a Barbarian cell still out is reported (its levers need code). Settled by the
orchestrator: the Jarl's party view 7 % slower late (the party model counts none of his splash) and the Marksman's
survival rank (ties at 100 % at L200; he outlasts the Archer line) are accepted. Built (Progress, "Phase 7"):
Thunderclap 1.6 / 1.0 a minute, the Jarl 1.25 / 1.16 / 1.19; Standard against the best Knight: the Jarl 1.41 / 1.33 /
1.20 (share stays 0.65), the Barbarian 1.17 / 1.83 / 1.21 (level 30 out, reported); clear time puts the Jarl at level
10 and the Barbarian at 30 above Standard's best existing class (reported).

**Phase 7's Standard rulings (2026-12-12).** (1) The Jarl's level-10 clear time (1.36 of the best Knight) is
accepted: the band (1.41, in) governs, and the clear-time check is a sanity check that is reported, not a gate (at
level 10 the best existing class is the best Knight, so it conflicts with the band's floor; the user allows "a bit
strong"). (2) The Barbarian's Standard level 30 (1.83): under Standard only, the Barbarian's and the Warmonger's Axe
cap Master to Expert (the Knight line's E/E/M), the Chieftain keeps Grandmaster; MAW keeps M/M/G. Built (Progress,
"Phase 7"): the layer's `rulesets/mmerge/class_skills.txt` (read only under Standard's id "mmerge"); level 30 is now
1.50, level 10 stays 1.17 (over the 1.10 floor, so the first step keeps Expert).

**Enrage replaces the held-Rage bonus (user, 2026-12-12; deciders (3)).** The user: "do 2) if it is easy. up to 20%
more damage maximum. some calculation/curve or something." The held bonus (+0.4 % blow damage a point held, +40 % at a
full bar, 10 % faster recovery from 50 held) paid the Barbarian for not using Second Wind, Frenzy and Whirlwind, which
spend the whole bar: in MAW the plain swing read 1.48 / 1.53 at L200 / late against the party page's 1.29 / 1.38.
Option 2 is World of Warcraft Fury's Enrage: the bonus comes from spending.
- **The rule (data, `class_resources.yml` `enrage:`)**: every spend of the bar (a Fury ability through
  `ClassAbilities::spend`, the solo page's Terrify and Whirlwind, a MAW Arms talent's rage cost) enrages him for 10 s:
  the melee blow's roll +20 % × spent ÷ (spent + 15), so Cleave's 15 give +10 %, Terrify's 20 +11 %, Second Wind's 30
  +13 %, a full bar +17 %; never more than the user's 20 %. A spend while enraged renews the 10 s at the larger of the
  two per cents. Enrage and Frenzy's +20 % count inside the class cap (+60 %, which no longer binds; its trait line
  went). Holding rage gives nothing; the faster recovery went too.
- **First ruling** (three deciders): half at 15 (unanimous; 30 gave a full bar only 15 %); 10 s (the median of 8,
  10 and 12); the larger of two spends (two of three: adding up let two Cleaves reach the cap and stay there, the
  "spam Cleave" mirror of hoarding); drop the faster recovery and the cap trait line (unanimous). Measured, the curve
  variants (half at 15 or 30; 6, 8 or 12 s; larger or added) moved the gated cells by at most 0.03. Without the held
  bonus the Barbarian fell under the floors (MAW party 1.03 / 1.22 / 1.05 / 1.22, solo 0.97 / 1.09 / 0.96 / 1.10;
  Standard 1.11 / 1.12 / 0.97), so the lever (median 0.74 of 0.74, 0.74, 0.75) is the two-hander pair share: 0.74 of
  each weapon, 0.6 before; it moves every page and the plain swing alike, so casting stays ahead of hoarding.
- **The Jarl**: Runic Power never had a held bonus (no `damage_percent_per_point`, no faster recovery), so he has no
  Enrage and nothing changed for him (one rule for both bars: Enrage where the bar declares it).
- **The MAW solo Arms path** keeps its own rage rules (fill, drain, the talents' costs); a talent's spend now enrages
  the Barbarian as an ability's does (`GameplayInteractionController`'s talent start), and his blows lost the held
  bonus as everywhere else. Other classes on the Arms path keep the talents' own rage and get no Enrage.
- **Result (2026-12-12)**: MAW (gated medians L10 / L50 / L200 / late, best of three Champions, harness at pair 0.74): party page 1.16 / 1.30 / 1.07 / 1.35, solo page 1.18 / 1.21 / 1.06 / 1.32, plain swing (hoarding) 1.19 / 1.20 / 0.98 / 1.27, so casting is ahead in every gated cell (party +0.10 / +0.09 / +0.08, solo +0.01 / +0.08 / +0.05); Standard page 1.37 / 1.37 / 1.15 (plain 1.20 / 1.06 / 0.90), in the band. **Open: MAW L200 is under the 1.15 floor (party 1.07, solo 1.06)**; the pair share hardly moves it (0.6 -> 0.74: +0.02). A second deciders' round ruled the fix (applied, next bullet): Cleave 32 + 0.25 s %, at most 55; Frenzy +30 % damage and speed, cooldown 25 s (GM 20); Whirlwind 55 + 0.25 s %, at most 75, cooldown 35 s; measured MAW party 1.26 / 1.37 / 1.17 / 1.39, solo 1.18 / 1.21 / 1.15 / 1.41 (class_abilities.yml variant in the session scratchpad, mk_abil3.py 'R2').
- **L200 fix applied (2026-12-12, coordinator)**: the second round's ruling, Enrage's L200 ruling (three deciders, 2026-12-12): Cleave (32 + 0.25s) %, at most 55 %; Frenzy +30 %, cooldown 25 s (GM 20); Whirlwind (55 + 0.25s) %, at most 75 %, cooldown 35 s (26 / 50 %, +20 % 40 s / 32 s and 40 / 60 % 60 s before). Standard measured with it: page 1.44 / 1.44 / 1.22 (plain 1.20 / 1.06 / 0.90), in the band; MAW with it (sim, harness pools at 0.74): party 1.26 / 1.37 / 1.17 / 1.39, solo 1.18 / 1.21 / 1.15 / 1.41.
- **No default battle orders (user, 2026-12-12)**: the Barbarian and the Jarl start with an empty list like every class
  (creation, `player add`, hires, MAW mercenaries), and a mastery adds no order: layer.yml's `orders:`, the loader's
  default orders, `ClassAbilities::applyDefaultBattleOrders` / `addUnlockedOrder`, `Party::applyDefaultBattleOrders`
  and the 220/221 save migration's call are gone; saves keep the orders they have. Phase 3's default-orders text
  below is history.
- **The Barbarian takes 15 % more damage (user, 2026-12-12)**: from every source, kind 22's line, data
  `damage_taken_percent: 15` in class_weapons.yml (`ClassWeapons::damageTakenScale`), applied in
  `Party::applyDamageToMember` (after resistances and armour, before shields; the hit-taken rage reads the result) and
  MAW's leech aura; a malus trait `{damage_taken_percent}`. No simulation rerun (the user).
- **The Jarl's Runic Power (user, 2026-12-12)**: fills only from blows that took the monster's HP (a miss or a hit
  an energy shield took whole gives nothing), a killing blow twice its gain, nothing from hits taken (the Barbarian
  keeps his): `gain: blow_needs_damage: true, kill_multiplier: 2` (`ClassResourceDefinition::blowNeedsDamage`,
  `killMultiplier`; `ClassResources::blowLanded`'s `dealtDamage` from the monster's HP before and after the blow),
  trait `{bar_kill_multiplier}`. Measured: MAW party 1.18 / 1.25 / 1.25 / 1.22 (1.18 / 1.25 / 1.29 / 1.39 before; late
  0.03 under the 1.25 floor, reported, not tuned), Standard 1.38 / 1.35 / 1.16 (1.41 / 1.43 / 1.25 before), in band.
- **Built**: `ClassResourceDefinition` `enrageMaxPercent`, `enrageHalfAt`, `enrageSeconds`, `enrageStacks` (yml
  `enrage:`; `damage_percent_per_point` and `faster_recovery` gone); `ClassResources::enrage` from
  `ClassAbilities::spend` and the Arms talents' rage cost; `ClassAbilityState::enrageSeconds` / `enragePercent` (run
  by `ClassAbilities::advance` on the cooldown clock, turn-based by each turn's time; `whirlwindBar` and
  `ClassAbilities::bonusBar` gone); save version 223 (`SaveVersionEnrage`: Enrage saved, Whirlwind's bar read and
  dropped); co-op: the host's Enrage, or the guest's when its own spend renewed it, and its mark in
  `withoutCharacterVitals`; the character sheet's running effects show "Enraged: +N% damage" with its seconds; traits
  `{bar_enrage_seconds}`, `{bar_enrage_max}`, `{bar_enrage_full}`; the console `classbar ability <n> enrage|enrage_percent`.

**Before it is ready (user, 2026-12-12): "playtest this, playtest it in party play, solo play, standard, maw, in
different conditions (can use immortal to not get killed etc) and verify basically all OK. I want this prepared. +
translations for the new stuff (including summoner) for all languages there. + the promotions, make sure they are
handled as well and tested they work. and auto-mastery leveling (gated by promo(s)) etc."** Order: calibration and
the open points; promotions and promotion-gated mastery (started 2026-12-12); then translations of every new text,
the Summoner's included, in every language; then playtests (party, MAW solo, Standard, MAW, real time and
turn-based, co-op) with a checklist of what was looked at; then the full test pass.

**Fourth abilities: proposal, parked (deciders (3), converged; the last three points by two of three, 2026-12-11; not
built: the user kept three abilities, so "Grandmaster strengthening: removed" below does not apply)**

| Item | Ruling |
|---|---|
| Placement | Grandmaster Fury / Runes (final step only, no teacher) unlocks the fourth ability; spell rows 163 Avatar, 164 Bloodrage if ever built (161 and 162 went to the solo Terrify and Whirlwind) |
| Grandmaster strengthening | removed: the other three keep their Master numbers (the `grandmaster:` blocks in `class_abilities.yml` go); the fourth ability is the whole Grandmaster step |
| MAW solo pages | Jarl: whole page with Avatar. Barbarian: Second Wind and Bloodrage (`talent_run: true` on both new rows) |
| Avatar cost, duration, cooldown | the full bar (as Thunderclap; the orders decide between them) / 20 s real time, turn-based: world seconds / 90 s - 0.25 s a Runes point, at least 60 s, from the cast |
| Avatar HP | max HP +25 %; current HP keeps its share of the maximum at the start and at the end (800/1000 -> 1000/1250 -> 800/1000); never kills (at least 1), never heals; ends early if he falls unconscious |
| Avatar AC, resistances | +25 % of his own armour class and of each own resistance (base, items, permanent bonuses), before party buffs, added (not a share of Stone Skin and the like); MAW: not the separate enchant resistance |
| Avatar damage | +20 % to the blow's roll before MAW's crit, inside the +60 % class cap (`runic_power` gets `damage_cap_percent: 60`); the rune shares grow with the blow |
| Avatar skill scaling | the cooldown only; the shares are calibration numbers (phase 7) |
| Bloodrage (Barbarian) | the full bar; 90 s - 0.25 s a Fury point, at least 60 s. For 20 s (turn-based: world seconds): immune to Afraid, Asleep, Paralyzed, Insane, stun and slow, and casting it removes Afraid and Insane; no hit reactions and no knockback; 20 % less damage taken as the last cut (after armour, resistances and their cap); the rage damage bonus held at its value when cast (Frenzy's rule), inside the +60 % cap; the bar keeps filling and does not drain. ("Berserk" is taken by a Mind spell) |
| Default orders | Jarl: Avatar (bar full), Thunderclap (bar full), Fire Rune, Thunder Rune, Melee. Barbarian: Second Wind (own HP below 40 %), Bloodrage (bar full), Frenzy (bar full), Cleave, Melee. Added when the mastery unlocks it (`addUnlockedOrder`) |
| Looks | Avatar: teal-grey stone tint over the Jarl's portrait, pulsing rune lines at its edges, teal rim glow, the bar glows; solo: a faint teal edge vignette. Bloodrage: red wash over the Barbarian's portrait, heartbeat pulse at its edges, glowing eyes; solo: a red edge vignette. Sounds by ElevenLabs |
| Runner-ups not taken | Whirlwind (a second area attack beside Cleave; repeats the Arms Cleave and Sweeping Blows, so not offered solo), Skullsplitter (Heroic Strike's job, under a full cap) |

**How the first session worked** (keep doing this)

- One background agent per phase with a full brief (read AGENTS.md, this plan, CLASSES.md; scope; tests; build
  rules; coordination); review its report and look at its screenshots before telling the user.
- Builds only under `flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock tools/heavy.sh 24 ...`,
  never while an MM9 `convert.py` runs; scenario suites from a private binary copy. Other sessions' builds leave stale
  objects after header edits: touch the headers and rebuild under the lock.
- The Summoner session is reached by SendMessage to "Doomfall advanced class pack devdocs" (ListAgents). Tell it the
  shared files after each phase; it owns the files under Coordination below and `devdocs/maw/solo_sim/`.
- Screenshots of phases 2-4 were in the old session's scratchpad (not durable); take new ones.

## Decisions (user, 2026-12-11)

| Topic | Decision |
|---|---|
| Toggle | None. The layers are always active; the Summoner's "Summoner class" switch is removed too (agreed with the Summoner session, which handed the removal to this work) |
| Steps | Barbarian → Warmonger → Chieftain; Jarl → Thane → Warlord; Marksman → Sharpshooter → Deadeye |
| Promotion lines | Barbarian and Jarl follow the Knight line (kind 6); the Marksman the Archer line (kind 1). Promotions only raise caps |
| Class bars | Rage (red) and Runic Power (teal) are drawn in the SP bar's place and shape, a soft glow when full. No mockups |
| Ability pages | Fury (Barbarian) and Runes (Jarl): three abilities each, one per step (Novice, Expert, Master); Grandmaster at the final step strengthens them (no fourth ability); masteries at the ruleset's skill levels (MAW by mode); costs from the bar, internal cooldowns, usable from battle orders |
| Jarl | No Fire Magic |
| Marksman | Bow or blaster only, no shield, no magic (scrolls yes, wands no); MAW: Mana Shield to Master, blasters on the Bow skill (÷ 1.7 from Master, lowest resistance from Grandmaster); passives in both rulesets |
| Portraits | Not in this work: existing faces; Maestro's set later (CLASSES.md C12) |
| Coordination | Built alongside the Summoner on shared files: ask that session before touching its files (below) |

## Ids

| What | Ids |
|---|---|
| Class kinds | Barbarian 22, Jarl 23, Marksman 24 (Summoner 21) |
| Class ids | Barbarian 68-70, Jarl 71-73, Marksman 74-76 (Summoner 65-67; saves store these, keep them stable) |
| Skills | Fury 51, Runes 52 (Summoning 50, Arcane 49; Kreegan's planned 49-51 must move after these) |
| Abilities | spell rows 155-160 (phase 3); 161 Terrify, 162 Whirlwind (the Barbarian's solo page) |
| Save versions | 219 class bars, 220 ability state, 221 Whirlwind, 222 Thunder Bolt (all this work); the Summoner session holds none and asks before taking one; re-read `SaveGame.cpp` first |

## Phases

0. **Toggle removal.** Layers always on: `RulesetOptions::layers`, Rules panel, save (read and ignore `layers` in
   215+ saves, no data dropped), co-op rules string (drop the layers or always match; no `ProtocolVersion` bump unless
   needed), scenario setup key `layers:` still accepted (ignored). Summoner tests: `tests/SummonerLayerTests.cpp`,
   `tests/scenarios/summoner/without_layer.yml` reworked to "the rows exist and nothing changes for other classes".
   Docs: `devdocs/GAME_MODES.md` layers section, SUMMONER_IMPLEMENTATION.md decisions row, CLASSES.md. Tell the
   Summoner session the files changed so it reruns its suites.
1. **Foundation.** A data-driven class registry (CLASSES.md C1: names, display names, promotion steps, kinds from the
   tables, no more fixed-array entries; the existing ids unchanged). Layer `advanced_classes`: the three lines in
   `class_extra`, `class_multipliers`, `class_skills` (Fury, Runes rows), starting skills, texts, both rulesets;
   creation offers (`races_like` Knight and Archer); `promotion_lines` 22 → 6, 23 → 6, 24 → 1. Per-world promotion
   checks as the Summoner's (MM6, MM7, MM9, Xeen; MM8 promotes the Knight line but has no Archer line). Skill caps
   drafted here and shown to the user. Tests: unit (ids, tables, promotion targets) and scenarios (create, level,
   promote, save and load, Standard and MAW, party and solo).
2. **Class bars.** One class-resource system: per-class colour, gain (blows landed, kills, hits taken, low HP), drain
   out of combat, cap 100; saved; co-op replicated; drawn in the SP bar's place with the full glow (party, solo,
   Android). MAW's mana rules skip these classes (no SP pool; the Marksman keeps one for Mana Shield).
3. **Ability pages and battle orders** (CLASSES.md, reviewed 2026-12-11). Fury and Runes pages (left tab column, as
   Arcane and Summoning); the abilities are spell rows after 154 (spell cooldowns, quick keys, orders, upkeep,
   turn-based and co-op come with them); costs from the bar checked in the shared cast path; capped per-point scaling;
   masteries granted within the step's cap, no teacher, at Standard's 4/7/10 and under MAW at `mawMasteryRequiredLevel` for the run's mode (4/7/10, 6/12/20, 8/16/25, 10/24/40); Grandmaster (final step only) strengthens the three abilities (CLASSES.md table), no fourth ability. Fix spell orders and the
   upkeep list to skip a spell on cooldown (today the cast fails and the orders below never run; the Summoner's spells
   too). No default orders (the user, 2026-12-12; there were default orders per class and an order per unlocked
   ability until then). Turn-based: no drain; durations and cooldowns in seconds advanced by each turn's world time. Solo under
   MAW: the Barbarian's page has Second Wind only; the Jarl keeps his page; both bars are the Arms rage (`arms_rage`)
   and fill by the Arms rules on that path. Frenzy drains the bar as its timer and freezes the rage bonus.
4. **Weapon rules.** Knight-only items accept the Barbarian and Jarl lines (user, 2026-12-11). Per-class wield rules as data: two two-handers (Barbarian), a mace in the off hand (Jarl), a bow
   or blaster only and no shield (Marksman; a blaster and a bow exclude each other). The mace's stun or paralysis rolls
   once per swing. Knockback on every Jarl blow through `pushActor` with a stagger mode (Force / Normal / None, its
   co-op replica call too): a blow pushes `min(push, keep - distance)` and ends inside the monster's own reach, with
   Normal stagger; a critical blow's interrupt through MAW's group-3 diminishing returns (Standard: once per monster per
   6 s); bosses (`ignoresCrowdControl`) half push, no interrupt; Thunderclap Force. The outdoor inertia step gets the
   indoor ledge guard (no push over a drop, into water, lava or the void, living walkers), rerun MM6-MM9 outdoor
   scenarios. `preferBow` by class (point-blank shots in party and turn-based play). The solo view
   model with two maces or two two-handers.
5. **Marksman damage.** The passives (+15 %, 25 % random element; arrows and blaster shots, both rulesets). MAW: the
   blaster on the Bow skill (bow rows, delay ÷ 1.7 from Master, lowest resistance from Grandmaster, the blaster's own
   enchantment), blasters as MAW base items with the Blaster I-V and Blaster Rifle I-V ladders, Mana Shield to Master.
6. **Presentation.** Class pictures, ability icons, rune glow on the maces, Thunderclap and knockback effects, Second
   Wind and Frenzy looks, sounds (ElevenLabs, user cap 10,000 credits for this work, 2026-12-11), localization of the layer's texts.
7. **Calibration** (review 2026-12-11). Fix the simulation first, through the Summoner session (it owns
   `devdocs/maw/solo_sim/`): since the MAW sync of 2026-12-06 `mawPowerReport` reports per 100 ticks and `realfight.py`
   still scales by ticks ÷ 60, so bows and spells read 1.67× too strong in December runs (the November RESULTS and
   CURVE_RESULTS stand; SUMMONER_RESULTS and the Marksman comparison do not); derive the scale through the resolver.
   Then: Barbarian and Jarl builds against the review's targets (Barbarian 1.2×, 1.3×, 1.4-1.5× the Knight at levels
   50, 200, 500; Jarl 1.2-1.35×), with the guards in CLASSES.md (0.6 a hand, rage 0.4 %, +60 % cap on class bonuses,
   recovery-scaled gain capped at 20 a second); the Marksman rerun with no Blaster skill and Mana Shield at Master,
   and Body Building raised to Master only if he is still in the bottom third; Standard tables against Standard's
   classes; numbers in the layer's data.
8. **Release gate.** The classes are not offered before phase 7's numbers: the layer's creation offers stay empty
   until then (the rows stay, so `player add` and the tests work), and MAW mercenaries read the same offers. A line in
   the release checklist.

Also from the review (2026-12-11):

- **MAW mercenaries:** `MawClassRules.cpp`'s fixed list of kinds gets the layer kinds the continent offers (keys of
  `promotionLines()`), not hard-coded 21-24; the Summoner too. Hired members get their class's default orders.
- **MM8 promotion:** no change. MAW already counts MM8's Archer quest (1537) for kind 1, and so for the Marksman;
  under Standard no MM6/MM7 line promotes in Jadame, the Marksman as the Archer. A per-world line would not help the
  Summoner (MM8's Necromancer step is the Lich change, which refuses layer classes).
- **Kreegan ids:** its design takes skill ids from 53 (49-52 are Arcane, Summoning, Fury, Runes). One skill list in
  `SkillData` (now repeated in `SkillData.cpp`, `PartyCreationSheet.cpp`, `NewGameScreen.cpp` and both game views)
  before the Witch or Kreegan add skills.
- **Save versions:** this work claims 218 (toggle removal) and 219 (class bars). The Summoner session claims nothing
  past 217 and will ask before taking a number after 219 (its answer, 2026-12-11).
- **Agreed with the Summoner session (2026-12-11):** it fixes `realfight.py`'s tick scale through the resolver and
  reruns the class spread and SUMMONER_RESULTS, then tells this work (phase 7 waits for it). This work fixes the spell
  orders' cooldown skip (order and upkeep paths) in phase 3, with a scenario: a Summoner order list with Conjure Swarm
  above a damage spell. MAW mercenaries: append the offered layer kinds, the Summoner's 21 included. Special item
  enchants: the Summoner session adds "of Arcane Magic" and "of Summoning"; this work claims no rows (none planned for
  Fury or Runes; ask that session first if one is ever wanted).

## Coordination with the Summoner session (2026-12-11)

Files the Summoner session is editing: stay out until it says they landed.

- Flying pets: `game/gameplay/SummonerPetRules.*`, `SummonerPetRuntime.*`, `SummoningSpellCasts.*`, the pet parts of
  both world runtimes, `tests/SummonerPetTests.cpp`, `SummonerSpellTests.cpp`, `tests/scenarios/summoner/{pets_*,
  flying_*,spells_*}.yml`, CLASSES.md "How the pet behaves", SUMMONER_IMPLEMENTATION.md Progress; possibly a
  `SaveGame.cpp` version bump.
- Calibration: `assets_dev/engine/layers/summoner/pets.yml`, its `spells.append.txt` and `rulesets/` patches,
  `game/rules/SummoningSpellRules.*`, the command rows of `talents.yml`, `devdocs/maw/solo_sim/` (Summoner model).

Handed to this work: the layer foundation (`RulesetOptions.*`, `RulesetDefinition.*`, `NewGameScreen.*`, the layers in
`SaveGame.cpp`, `CoopCharacter.cpp` and the co-op rules string, layer loading in `GameDataLoader`, `MergedBaseTables`,
`ClassSkillTable`, `CanonicalClassNames`, the promotion hooks in `EventRuntime.cpp`, `EventDialogContent.cpp`,
`MawClassRules.cpp`, `MasteryTeacherDialog`, `GameApplication`).

Special item enchant ids (landed 2026-12-11, `summoner_implementation/FOLLOWUP_SCHOOL_ENCHANTS.md`): "of Arcane Magic"
and "of Summoning" are Standard's 74 and 75 (after "of Sparking" in `special_item_enchants.txt`) and MAW's 81 and 82
(MAW's class specials keep 74-80; `rulesets/maw/content/special_item_enchants_schools_patch.txt`). Next free: 76 in
Standard, 83 in MAW. A new special appends at the table's end (saves store the ids: never insert or renumber); under
MAW the generated patch overwrites the engine rows from 77 (ids 74 on) with MAW's own, so a new special also needs its
MAW row past 85 (row = id + 3) in a content patch.

Notes from that session: new schools go in the left tab column; solo talents append at the end of `talents.yml`
(the action bar stores them by position); run scenario suites from a private copy of the binary; known flaky
`summoner/pets_standard_party`, `rulesets/maw_endless_arena_level`; known failing
`rulesets/maw_solo_multishot_carnage_no_flinch`.

## Progress

**Final pass after phases 0-6 and the class info view (2026-12-11, ~21:00 binary, second orchestrator).** Unit
3630/3630. `advanced_classes/`, `summoner/`, `rulesets/`, `turn_based/`: 156/161 four at a time; alone three times
each: `rulesets/maw_spotted_ground_items` and `summoner/flying_attack` 3/3 (load), `advanced_classes/default_orders`
2/3 (step 23, no damage dealt), `advanced_classes/turn_based_bars` 2/3 (a bar not filled),
`rulesets/maw_solo_multishot_carnage_no_flinch` 0/3 (known). MM6-MM9 world scenarios 125/126:
`mm6/goblins_mixed_close_in` 1/3 alone (passed 3/3 on the 20:00 build). Co-op 116/116, and 116/116 over
`COOP_LINE="40 10 0"`. The three intermittent ones are being diagnosed (goblins first: does the uncommitted actor
work change MM6 AI?).

**Diagnosis of the three (2026-12-11).** `mm6/goblins_mixed_close_in` is not ours: a private build of HEAD passed
25/42, the tree 27/40, with identical AI traces for equal actor ids. The outdoor session seed (`m_sessionChestSeed`)
comes from the hardware RNG and clock, not the scenario runner's fixed root seed, so encounter sizes and the arena
goblins' actor ids vary, and the melee-or-bow roll is seeded from the id. Proposed, not applied: derive that seed from
the session's random root seed (`ScenarioRandomRootSeed`) and move the melee asserts to `before: 12`.
`default_orders` (4/10 -> 40/40) and `turn_based_bars` (9/10 -> 40/40) are fixed in the scenarios: a single blow
missed against AC 20, the Captain's own hits filled the bar; it now spawns at 400, attacks are held, a fresh Captain
for Cleave, melee-only orders in turn-based. `standard_party_bars` (34/40 -> 40/40) the same way (two Captains at
400, bars zeroed after `clear_hostiles`, held attack, melee-only orders). Found on the way: `pushActor` (the Jarl's
knockback, Thunderclap, MAW pushes) moved an `immobile` monster (placed, MM8's Immobile kind, Stationary); in both
world runtimes it now staggers such a monster but sets no velocity (indoors also the bolster's kind immobility);
`mm8_immobile_monsters`, both `jarl_knockback_*`, `mm9/traininghall_pushers_push`, the bar scenarios and push unit
tests pass. Open, pre-existing in HEAD, not changed: every landed party blow's ordinary damage knockback
(`applyPartyAttackToMapActor` -> `actorKnockbackVelocity`, which exempts only `anchored`) still nudges an immobile
monster 3-5 units, integrated because the Stunned hit reaction skips the velocity clear.

0. **Toggle removal.** Status: built 2026-12-11 (uncommitted). Every game plays with every layer, under every
   ruleset; a new game offers the Summoner with no choice.
   - **Registry and loading**: `rulesetLayers()` (`game/content/RulesetOptions.*`) is the list of layer ids
     (`isRulesetLayer`); `RulesetOptions::layers`, `RulesetLayerInfo`, `hasRulesetLayer`/`setRulesetLayer` are gone.
     `GameDataLoader::loadLayers` loads every layer's package at the start of each load (a missing or broken package
     fails the load); `setActiveLayers`/`activeLayers`/`activeLayerIds` are gone, so the game, the scenario runner and
     every unit test loader read the same tables. `GameApplication::activateRuleset(id, error)` and the New Game
     screen's `ActivateRulesetAction` lost their layer list; loading a save and `applyRulesetOptions` compare only the
     ruleset again.
   - **Rules panel**: the "Layers" section, the footer's layer summary and Standard's Rules button are removed
     (`NewGameScreen`), back to the panel before the layers. The Load screen badge (`describeRulesetSelection`) names
     no layer.
   - **Saves**: `SaveVersionLayersRetired = 218` (`SaveGame.cpp`): the ruleset selection no longer writes the list;
     saves 215 to 217 have it read and dropped (`skipRetiredLayers`, as the retired loot choice); older saves never
     had it. No other data changes. Test helpers: `SaveIndoorResetCarryCuts::eraseLayers`/`layersOffset` and their
     calls are gone (no test save carries the list now).
   - **Co-op**: `coopRulesText` and `coopRulesRefusal` are back to their text before the layers (no layer words, no
     "same layers" refusal). No `ProtocolVersion` bump: both games load the same layers, the admission already
     compares the build's save version (218 now), and no released build ever sent a layer word.
   - **Scenarios**: `layers:` and the option id `summoner` are removed from every scenario in `tests/scenarios/`
     (`summoner/`, `coop/net_summoner_*`). The reader still accepts both, as no-ops checked against
     `rulesetLayers()`, because `devdocs/maw/solo_sim/validation/` (the Summoner session's) still writes them;
     `assert: {ruleset: {layers}}` no longer compares anything. Drop the acceptance once those files are cleaned.
     `summoner/without_layer.yml` is replaced by `summoner/every_game.yml` (Standard and MAW offer the Summoner, a
     Sorcerer still has no Summoning spells and is promoted to Wizard).
   - **Unit tests** (`tests/SummonerLayerTests.cpp`): the toggle cases became "every game has every layer" (registry,
     option ids, badge, co-op text), "a save of versions 215 to 217 drops its layer list" (a 217 save with a list
     built by hand, and a 214 save), the layer under Standard (with every other class's ids, kinds, steps, caps and
     starting skills compared to the base tables of `RegressionGameData`) and under MAW.
   - **Texts**: `tools/l10n.py extract` and `update` made "Summoner class", its description, "Layers", "Standard
     rules" and "only games with the same layers play together" obsolete in every language.
   - **Docs**: GAME_MODES.md (layers always on), SUMMONER_IMPLEMENTATION.md decisions table, CLASSES.md tests,
     hotn/README.md content layers, `tests/scenarios/README.md`, the layer.yml header.
   - **Tests 2026-12-11**: unit 3574/3574; summoner 27/30 (`pets_standard_party` the known flaky one, passed on
     rerun; `pets_wall` step 18 "a body fights" and `spells_maw_party` step 22 "hp_full differs" fail every run, also
     with a ruleset reload forced before them: pet behaviour in the pet runtime being edited at the time, not the
     tables); rulesets 82/83 (`maw_solo_multishot_carnage_no_flinch`, known failing); co-op 107/107 (no `COOP_LINE`).
   - **Open**: `devdocs/maw/solo_sim/harness/SoloHarness.cpp` calls the removed `GameDataLoader::setActiveLayers`
     (`activateLayers`, `SOLO_LAYERS`): delete it, the loader has every layer now.

1. **Foundation.** Status: built 2026-12-11 (uncommitted). Every game has the Barbarian, the Jarl and the Marksman
   at character creation, under Standard and MAW, with their caps, HP and texts; Fury and Runes exist with caps only
   (no pages, bars or weapon rules yet: a Barbarian simply has no SP).
   - **Class registry** (CLASSES.md C1, the class half): `game/party/SkillData.*` has no fixed class list any more.
     `registerClasses` takes a `ClassRecord` (id, kind, step, canonical name, English name) per `class_extra.txt` row
     (`MergedClassExtraTable::classRecords`, `game/tables/MergedBaseTables.*`); `GameDataLoader::loadClassRegistry`
     calls it first of every load, after the layers (class_extra with the ruleset's and the layers' rows), and
     `RegressionGameData` does the same for the tests. The registry keeps every class it has seen by id, so a class
     id never changes name within a run. The canonical name comes from the English note by rule (each word
     capitalised and joined: "Master of Elements" → `MasterOfElements`, "Dark ArchMage" → `DarkArchMage`), with the
     two exceptions in `ClassAliases` (`PriestLight`, `PriestDark`) and MMerge's script names. Removed:
     `CanonicalClassNames` (68 names), `DisplayClassNames` and its `trNoop` names (the English names are now
     extracted from `class_extra.txt`, `tools/l10n.py` `TABLE_TEXT_COLUMNS`), `nextPromotionClassName` and the
     `promotionClassNames` if-chain (now: the same kind one step up, in id order), `PriceCalculator`'s
     `classTierForClassName` (now `classTrainingTier`: the step within the kind, counted from the kind's lowest step)
     and the Summoner literals in `Party.cpp`'s monster preferences (a layer class now counts as the class it follows,
     `promotionLineClassName`). Behaviour: identical for every base class and the Summoner (unit-tested against the
     old list); one deliberate change: MAW's promoted classes (Angel, Archangel, Death Lord, Lich King, Sekhem,
     Marabou, Elemental Adept, Master of Elements) train at tier 2 and 3 instead of 1, as their base lines do. Kept (2026-12-11, the user left it to us): the price follows the class's promotion step for every class, and the old list had simply never listed MAW's lines.
   - **Skills**: Fury 51 and Runes 52 (`FurySkillId`, `RunesSkillId`) after Summoning, on the magic sheet (the
     ability pages of phase 3 sit in the left tab column there): `CanonicalSkillNames`, `MagicSheetSkillNames`,
     `DisplaySkillNames`, and the skill lists of `NewGameScreen.cpp`, `PartyCreationSheet.cpp` and both game views.
     Saves and co-op keep skills by name: no save version.
   - **Layer** `assets_dev/engine/layers/advanced_classes/` (`AdvancedClassesLayerId`, first in `rulesetLayers()`,
     before `summoner`): class_extra 68-76 (kinds 22-24), class_multipliers, class_skills (Fury and Runes rows; the
     nine classes' columns), class_starting_skills, `english/class.txt` and `skill_des.txt` rows; MAW patches under
     `rulesets/maw/` (multipliers, caps, starting skills, the Marksman's descriptions). `promotion_lines` 22 → 6,
     23 → 6, 24 → 1; `classes` with `races_like` Knight (Barbarian, Jarl) and Archer (Marksman). Placeholder icons
     `hud_x2/menus/classes/barbarian.png`, `jarl.png` (Knight's picture) and `marksman.png` (Archer's).
   - **Promotions**, checked world by world (all go through `scriptClassName`/`scriptClassChange` or MAW's
     `updatePromotions`, no world script changed):
     - MM6 (`Global_mm6_mmmerge.lua`): Osric Temper's Cavaliers (16 → 17) and Champions (17 → 19) promote the
       Barbarian and Jarl lines; Erik Von Stromgard's Warrior Mages (0 → 1) and Master Archers (1 → 2) the Marksman's.
       Played through in `advanced_classes/standard_party.yml`.
     - MM7 (`Global_mm7_mmmerge.lua`): Cavalier (16 → 17), Champion (17 → 19) and Black Knight (17 → 18) give
       Warmonger/Thane and then Chieftain/Warlord (each line has one step-2 class); Warrior Mage, Master Archer and
       Sniper give Sharpshooter and Deadeye.
     - MM8 (`Global_mm8_promotions.lua`): the Knight promotion (16 or 17 → 19) makes a Barbarian or Warmonger a
       Chieftain and a Jarl or Thane a Warlord, straight to the last step as MM8 does for Knights. MM8 has no Archer
       promotion: a Marksman gets only the honorary experience and award of the quests it shares, as an Archer does.
     - MM9 (`mm9_common.lua`) and Xeen (`xeen_common.lua`): promotions by class name read `GetPlayerClassName`, so
       a Barbarian or Jarl takes the Knight entries (mercenary/crusade Knight → Cavalier, gladiator/dimitri Cavalier →
       Champion, knights Cavalier → Black Knight) and a Marksman the Archer ones (pendant/mercenary Archer → Warrior
       Mage, ranger/statuettes Warrior Mage → Master Archer).
     - MAW: `updatePromotions` copies the Knight's (6) and Archer's (1) worlds to kinds 22-24 (to the last step at
       once, as MAW does); `promotions.yml` needs no rows.
     - Lich: `Party::applyLichTransformation` refuses any class whose kind has a promotion line, so all nine refuse.
   - **Tests**: `tests/AdvancedClassesLayerTests.cpp` (skills 51 and 52; every class id 0-67 with its name and
     English name and the training tiers against the removed list; the layer package; Standard and MAW: the nine
     classes' ids, kinds, steps, promotion line and targets, Fury/Runes caps, Meditation caps, no magic schools or shields, the
     design's weapons and armour, HP and SP, starting skills, creation on every continent, the Lich refusal; MAW's
     Marksman Mana Shield and spell points, no Blaster). `TechnologySkillTests.cpp` counts the two new skills;
     `SummonerLayerTests.cpp` expects two layers and uses `promotionClassNames`. Scenarios
     `tests/scenarios/advanced_classes/`: `standard_party` (creation, no SP, a level trained at New Sorpigal, the MM6
     lords' promotion topics, no Lich, `player add Barbarian`, save and load), `standard_solo` (each class alone:
     training, promotions by script, save and load), `maw_party` and `maw_solo` (MAW's promotions by finished
     quests, the Marksman's 8 SP for Mana Shield, training, save and load).
   - **Texts**: `tools/l10n.py extract` and `update`: the nine class names and descriptions, Fury and Runes and their
     descriptions are new in every language; nothing became obsolete ("Dark ArchMage" and the other display names
     now come from `class_extra.txt`).
   - **Tests 2026-12-11**: unit 3580/3580; advanced_classes 4/4; summoner 30/30; rulesets 81/83
     (`maw_solo_multishot_carnage_no_flinch` known failing; `maw_solo_talent_targets` step 23, Cleave strikes 4 of 5,
     fails on every run: not isolated, the uncommitted actor hostility and targeting work in `OutdoorWorldRuntime.cpp`
     is the likely cause, nothing of this phase touches talents or hostility); co-op 107/107 (no `COOP_LINE`).

   **Skill caps (draft, phase 1): awaiting the user's review.** N Novice, E Expert, M Master, G Grandmaster, by step
   (step 0, 1, 2). The Knight and Archer lines' Standard caps are shown for comparison; skills no one of these lines
   has are left out (Spirit, Mind, Body, Light, the racial abilities, Identify Item, Stealing).

   | Skill | Barbarian line | Jarl line | Marksman line | Knight line (Knight, Cavalier, Champion) | Archer line (Archer, Warrior Mage, Sniper) |
   |---|---|---|---|---|---|
   | Staff | - - - | - - - | - - - | E E E | N N N |
   | Sword | M M G | E E E | - - - | M M G | E E E |
   | Dagger | E E E | E E E | - - - | E E E | E E E |
   | Axe | M M G | E E E | - - - | E E M | E E E |
   | Spear | E E E | E E E | - - - | M M G | M M M |
   | Bow | E E E | E E E | M G G | E E E | M M G |
   | Throwing | N E M | N E M | - - - | N E M | N E M |
   | Mace | M M G | M M G | - - - | M M M | - - - |
   | Blaster | G G G | G G G | G G G | G G G | G G G |
   | Shield | - - - | - - - | - - - | M M G | - - - |
   | Leather | M M G | E E E | M M M | M M M | M M M |
   | Chain | M M M | M M M | M M G | M M M | M M G |
   | Plate | - - - | M M G | - - - | M M G | - - - |
   | Fire, Air, Water, Earth | - - - | - - - | - - - | - - - | N E M |
   | Dark | - - - | - - - | - - - | - - - | - - N |
   | Arcane | - - - | - - - | - - - | - - - | N E E |
   | Merchant | E E E | E E E | E E E | E E E | E E E |
   | Repair | E E E | M M G | E E E | M M G | E E E |
   | Bodybuilding | M M G | M M M | E E E | M M M | E E E |
   | Meditation | - - - | - - - | - - - | - - - | E E E |
   | Perception | E E E | E E E | M M G | E E E | M M G |
   | Regeneration | E M M | E E M (user, 2026-12-11) | - - - | - - - | - - - |
   | Disarm Traps | N N N | N N N | N E M | N N N | N E M |
   | Dodging | E E M | E E E | E E E | E E E | E E E |
   | Unarmed | E E E | E E E | - - - | E E E | N N N |
   | Identify Monster | N N N | N N N | E M G | N N N | - - - |
   | Armsmaster | M M G | M M G | - - - | M M G | E E E |
   | Alchemy | E E E | E E E | E E E | - - - | E E E |
   | Learning | N N N | N N N | M M M | N N N | M M M |
   | Fury | N E G (user, 2026-12-11: GM strengthens, no 4th ability) | - - - | - - - | - | - |
   | Runes | - - - | N E G | - - - | - | - |

   Under MAW (`rulesets/maw/class_skills.txt`) all three lines lack Ascension (Learning). The Barbarian and Jarl
   lines get Cover and Retaliation M M G. The Marksman line uses Bow for blasters and gets Mana Shield E M M,
   Meditation N E M, Identify Item M M G and Body Building E M M. It has no Enlightenment.

   | Class | Standard HP (base, per level) | Standard SP | MAW |
   |---|---|---|---|
   | Barbarian, Warmonger, Chieftain | 40/6, 40/8, 40/9 (Knight line 35/5, 35/7, 35/8) | none | HP per level 5, 7, 9 |
   | Jarl, Thane, Warlord | 35/5, 35/7, 35/8 (the Knight line's) | none | HP per level 4, 6, 8 (MAW's Knight line) |
   | Marksman, Sharpshooter, Deadeye | 30/3, 30/4, 30/6 (the Archer line's) | none | the Archer line's SP: 5 + 1, 2, 3 per level, Intellect |

   Starting skills (F given, C a choice at creation): Barbarian Fury F, Axe F, Leather F; C Sword, Mace, Spear,
   Chain, Body Building, Regeneration, Perception, Armsmaster. Jarl Runes F, Mace F, Chain F; C Sword, Axe, Spear,
   Bow, Plate, Repair, Body Building, Perception, Armsmaster. Marksman Bow F, Leather F; C Chain, Perception, Disarm
   Traps, Dodging, Body Building, Alchemy, Learning (MAW replaces Learning with Meditation). Choices for the user: the
   Barbarian's HP above the Knight's, the Barbarian's Regeneration and Dodging, the Jarl's Leather only to Expert,
   the Marksman without Armsmaster.

   - **Kept in code, keyed by name** (rules no table holds): `ClassAliases` (MMerge script names); MM8's own class
     ids (`mm8ClassIdForClassName`, `classNameForMm8ClassId`, the ids MM8 scripts use where no table row exists);
     MAW's per-class rules (`mawClassLine` and `mawIsHybridClass` for MAW's own classes, the Knight/Troll no-mana
     rule and the Knight's Charge in `MawClassRules.cpp`, Shaman and reservation rules in `MawSpellRules`,
     Spellstrike kinds); the racial checks for Vampire, Dragon and Lich (`ClassRules`); the class-restricted
     artifacts in `ItemRuntime::classRestriction` (515 Knight, 516 Cleric, 521 Lich, 529 Necromancer, when the item
     table names none); the monster preferences (MM data names base classes); the default creation class "Knight";
     the mercenaries' classes. The skill lists (CLASSES.md C1's other half, "one skill list") are still repeated in
     `SkillData.cpp`, `NewGameScreen.cpp`, `PartyCreationSheet.cpp` and both game views.
   - **Open**: no Fury or Runes teacher yet (phase 3 decides where the masteries are taught); MAW's Knight/Troll
     no-mana rule does not apply to the Barbarian and Jarl (phase 2: their bar replaces SP anyway); MAW's Knight
     Charge stays the Knight line's only (user, 2026-12-11: it works only for a lone character, and a solo run has the
     Arms path's Charge talent); Knight-only items (decided, user 2026-12-11: they accept the Barbarian and Jarl
     lines too; built in phase 4 with the class wield rules, e.g. a class line that follows a line's promotion quests
     also passes that line's item class restriction, `ItemRuntime::matchesClassOrPromotion`, the "Knights only" text
     updated); until then Knight-only items
     (515) refuse the Barbarian and Jarl (`matchesClassOrPromotion` follows promotions, not lines); under Standard,
     MAW's class names (53-64) are unknown to the registry until a MAW load (they have no rows there either);
     class_extra 52 now reads "n/u" (it was "None" in the removed list; no class uses it).

2. **Class bars.** Status: built 2026-12-11 (uncommitted). The Barbarian's rage and the Jarl's Runic Power take the
   place of spell points, under Standard and MAW, party and solo, real time and turn-based.
   - **Data**: `assets_dev/engine/layers/advanced_classes/class_resources.yml`, one entry per bar: name and
     description (shown through `Engine::localize`, extracted by `tools/l10n.py`), class kinds (22 rage, 23 Runic
     Power), colours (light, middle, dark: rage `#f07a66 #c23a2e #6a1a16` as the Arms arc, Runic Power teal
     `#9ef2e4 #2fb3a4 #0f5852`), maximum 100, gains as the balance review of 2026-12-11 set them (rage: 6 a second of
     the swing's recovery, hit taken 6, kill 20, ×1.5 below half HP; Runic Power: 10 a second of recovery for each
     hand holding a mace, kill 15, hit taken 4; both at most 20 a second, `limit_per_second`), drain 5/s after 4 s,
     rage's built-in +0.4 % to the blow's roll a point (`damage_cap_percent: 60` for the class's own bonuses together;
     Frenzy and the two-hander rules join that cap in phases 3 and 4) and 10 % quicker recovery from 50, and
     `arms_rage: true` on both bars. Any layer may ship such a file; a later layer's bar takes a class kind over.
   - **One system** (`game/rules/ClassResources.*`): `ClassResourceTable` (parse, append, by kind), bound by
     `GameDataLoader::loadClassResourceTable` after the layers' classes; `classResourceOf(character)` by the class's
     kind in the registry; `ClassResources::blowLanded` (melee hit, `GameplayActionController` after the hit effects;
     a talent's extra blow gives no blow gain but its kill counts; any landed blow, one that fills nothing too, holds
     the drain off), `killed` (missiles and spells, `GameplayCombatController`), `hitTaken` (a monster's hit that
     reaches `Party::applyDamageToMember`, also with the immortal cheat), `advanceGainLimit` (the per-second limit's
     window) and `update` (the hold and drain), both through `Party::updateClassResources(seconds, drain)`:
     `GameSession` each frame (the limit's window always, the drain only while turn-based combat is off, the host's
     guest parties the same; user, 2026-12-11: the bars do not drain in turn-based combat; gains are the same). `applyBuiltInBonuses` runs after the ruleset's
     `resolveCharacterAttack`, so both rulesets: it scales `attack.damage`, which is the blow's roll (Standard's dice
     and Might; MAW's roll times its speed, crit and Weak factors, all multipliers, so the same as scaling the roll
     before the crit), and the range; the enchantments, auras, artifact and legendary damage sit apart
     (`rulesElementalDamage`, `rulesLateDamage`, the weapon's elements) and are never scaled; and any weapon attack's
     recovery. `Character::classResource` holds the bar (saved); `classResourceIdleSeconds` the hold and
     `classResourceSecondGained`/`SecondLeft` the limit (not saved). A rest (`Party::restAndHealAll`) empties the bars
     (user, 2026-12-11).
   - **No spell points**: `GameMechanics::calculateBaseCharacterMaxSpellPoints` and
     `calculateEffectiveCharacterMaxSpellPoints` are 0 for a class with a bar, so no item, stat, potion, regeneration
     or Meditation gives any. MAW: the Knight/Troll no-mana rule in `MawClassRules::applyClassBonuses` covers the class
     bars too, `MawSkillRules::updateRegeneration` and Meditation (`Party.cpp`) skip them. The Marksman has no bar and
     keeps MAW's spell points for Mana Shield.
   - **MAW solo Arms**: one value. `armsRage(character)` (`SoloTalents.*`) is the class bar when the class's bar has
     `arms_rage` (the Barbarian's rage, the Jarl's Runic Power), else `talentState.rage`; the talents' readiness and
     costs, the `talent rage` and `talent list` console commands and the solo bar's "no rage" veil read it. On the Arms
     path the bar fills and drains by the Arms rules (CLASSES.md: `MawSoloTalents::gainRage` and its calm drain write
     `armsRage`, capped at the bar's maximum), and the class's own gains and drain leave it alone
     (`ClassResources::filledByArmsPath`); its damage and recovery bonuses still apply. The solo HUD draws no Arms arc
     for it (the bar is in the SP meter's place).
   - **HUD** (no mockups, user decision): the bar is drawn where SP is, same shape, in its colours, with a breathing
     soft glow while full (`GameplayUiSkin::renderColoredArc`, `renderArcGlow`, `coloredMeterTexture`,
     `renderMeterGlow`): the party portraits' SP arc (and the straight meter fallback; the touch layout uses the same
     portraits), the co-op players panel, the solo unit frame's SP meter (`amount / 100`). Texts: the character
     sheet's SP line is named "Rage"/"Runic Power" in the bar's light colour (MAW's coloured stat labels win under
     MAW) with `amount / 100`, its hover explains the bar (`ClassResources::tooltip`: description, points, current
     damage bonus, the recovery threshold); the portrait popup ("Rage : 40 / 100"), the quick stats line, the Quick
     Reference SP row (value in the bar's colour) and the Adventurers' Inn line.
   - **Saves**: `SaveVersionClassResources = 219` (`SaveGame.cpp`): the character writes `classResource` after
     `greaterSummoningSpent`; older saves read an empty bar.
   - **Co-op**: the bar is the guest's put plus the host's change (`mergeGuestCharacter`, as HP and SP; the guest's
     blows and the host's hits and drain both count; the hold runs on the host's clock unless the guest's game filled
     the bar); `CharacterVitals` carries it (`writeVitals`/`readVitals`); the players panel gets it in the spell
     points' place (`fillOtherPlayerFromParty`) and draws it in the class's colours (`CoopHudPlayer::classBarColors`,
     looked up from the class name). No `ProtocolVersion` bump: the vitals message and the character bytes change,
     and the admission already refuses a game whose save version differs (219 now), so two builds that disagree never
     play together.
   - **Console** (for scenarios and reviews): `classbar show | set <member> <value> | atleast|atmost <member> <value>`
     (`set` holds the bar as after a fight).
   - **SP-writing paths checked** (user, 2026-12-11: nothing that restores or drains SP touches a bar): every one
     writes `spellPoints` only, never `classResource`, and the bar classes' SP maximum is 0, so an SP gain clamps to
     0 for them: rest (`restAndHealAll`, which then empties the bar), Magic potions and SP fountains/shrines (through
     `Party` SP restores), event scripts setting SP (`evt` SetValue/Add on spell points), SP-drain effects, implants,
     `restoreAll`, Standard and MAW regeneration (`MawSkillRules::updateRegeneration` skips the bars), Meditation
     (`Party.cpp`, skips them), MAW's mana rules (`MawClassRules::applyClassBonuses`), and co-op (the merge and vitals
     carry the bar as its own field; the players panel's SP fields show it for display only).
   - **Tests**: `tests/ClassResourcesTests.cpp`; scenarios `tests/scenarios/advanced_classes/standard_party_bars.yml`,
     `maw_party_bars.yml`, `standard_solo_bars.yml`, `maw_solo_arms_rage.yml`, `turn_based_bars.yml`.
     The old-save tests cut version 219's bytes too (`tests/SaveIndoorResetCarryCuts.h`,
     `classResourceOffsets`). Results 2026-12-11: the new unit cases and every advanced_classes scenario pass;
     summoner/ 38 of 39 (`aggro_friendly_fire`, pets), rulesets/ 82 of 83 (`maw_solo_multishot_carnage_no_flinch`,
     known), co-op 115 of 115, and 114 of 115 over a 40/10 ms line (`net_summoner_hud_live`).
   - **Left for later**: Frenzy and the two-hander rules join `damage_cap_percent` in phases 3 and 4; the
     Android/touch layout was not captured (it draws the same portraits); on the Arms path the meter drains by the
     Arms rules at once when calm, without the class's 4 s hold.
   - **Ruleset option ids**: with `devdocs/maw/solo_sim` clean, the layer ids are no longer accepted as option ids
     (`applyRulesetOptionIds`) nor `layers:` in a scenario's ruleset (`readScenarioRuleset`); both are refused as
     unknown.
- **Phase 3 (2026-12-11): the Fury and Runes pages, their six abilities, and battle-order changes.** Built, uncommitted.
  - **Rows and pages**: spell rows 155-160 (`SpellIds.h`: `FuryCleave`, `FurySecondWind`, `FuryFrenzy`,
    `RunesFireRune`, `RunesThunderclap`, `RunesThunderRune`), appended by the layer to `spells.txt` and
    `english/spells.txt` (`layers/advanced_classes/spells.append.txt`, both). Fury (skill 51) and Runes (skill 52) are
    spellbook schools 15 and 16 in the left tab column (`SpellbookSchool::Fury`/`Runes`, `SpellbookSchoolCount = 16`,
    `spellbook.yml`). Known by mastery (`SpellSchool::classAbilitySpellMastery`, `Party::knowsSpell`): Novice Cleave /
    Fire Rune, Expert Second Wind / Thunderclap, Master Frenzy / Thunder Rune; Grandmaster strengthens them. The art
    is placeholders copied from the Summoning and Arcane pages (the page banners still read "SUMMONING" and "ARCANE";
    phase 6).
  - **Numbers** in `layers/advanced_classes/class_abilities.yml`, read by `ClassAbilities` (`game/rules/`), as
    CLASSES.md: Cleave 15 rage, 10 s, next 3 blows hit up to 2 more within 384 for (30 + 0.25 s) %, at most 50 %
    (GM 3 more). Second Wind the whole bar (at least 30), 0.3 % max HP a point, cooldown 30 s - 0.1 s a point, at
    least 20 (GM: cost 20, at least 15). Frenzy the whole bar (at least 20), (bar / 10) x (1 + 0.01 s) s, the factor at
    most 1.5, +20 % damage and speed, kills +1 s up to +5 s, cooldown 40 s (GM 32). Fire Rune 35 (GM 28), 15 s (GM 12),
    10 s, mace blows add (10 + 0.2 s) % fire, at most 25 %. Thunderclap the full bar, cooldown 15 s - 0.1 s a point, at
    least 10, cone 90 degrees (GM 120) of 400, 100 % of a blow as Air, push 300, stun 1.5 s. Thunder Rune 35 (GM 28),
    15 s (GM 12), 10 s, each blow jumps to one more monster within 512 for (25 + 0.25 s) %, at most 40 %.
  - **Paying**: `PartySpellSystem::castSpell` takes the class ability branch (`ClassAbilityCasts.*`, `game/gameplay/`):
    the cost comes off the bar, never SP (mana cost 0); `readinessRefusal` checks cooldown, then
    `ClassAbilities::castRefusal` (bar, buff already up, Frenzy running), then the ruleset's `castRefusal`. The cooldown
    starts at the cast (`SpellCooldowns`, `ClassAbilities::cooldownSeconds`).
  - **Frenzy**: the bar is its timer and drains over the duration; the rage damage bonus is frozen at its start
    (`ClassResources` reads `ClassAbilityState::frenzyBonusBar`); kills extend it (at most +5 s); the +60 % class cap
    holds Frenzy's +20 % too. While Frenzy runs the other Fury abilities are refused (its bar is the timer).
  - **Thunderclap**: `GameplayActorService::resolveDirectSpellImpact` lets its cone damage through (with Arcane's
    cones). Stun through `SpellRules::classAbilityHoldSeconds`: Standard whole; MAW group 3 (paralysis) diminishing
    returns, a boss or Unstoppable monster half. Push through today's `pushActor`; the stagger mode and per-blow
    knockback are phase 4 (note in `ClassAbilityCasts.cpp`).
  - **Masteries**: `ClassAbilities::grantMasteries`, called when a skill is raised, the class changes
    (promotion, `setMemberClassName`), and a character is recruited. The levels are the ruleset's
    `SkillRules::masteryRequiredLevel` (Standard 4/7/10; MAW `mawMasteryRequiredLevel(skillMode(), ...)`: free 4/7/10,
    horizontal and Doom 6/12/20, Road to Insanity 8/16/25, Beyond Madness 10/24/40), never above the class step's
    cap (`class_skills.columns.txt`: B E G) nor the ruleset's cap. Fury and Runes are in `teacherlessMasteryLadders`
    for both rulesets. Status line: "Expert Fury learned; Bjorn's battle orders: Second Wind added".
  - **MAW solo**: `ClassRules::talentsActive` (MAW solo) drops abilities with `talent_run: false`: the Barbarian's
    page offers Second Wind only; the Jarl keeps his whole page. Standard solo and party: whole pages.
  - **Battle orders**: `castableOrderSpell` and the upkeep walk (`GameplayActionController.cpp`) ask
    `PartySpellSystem::readinessRefusal`, so a spell on cooldown, a class buff already up, or a bar that cannot pay
    is skipped (shared: it serves the Summoner's cooldown spells too; scenario `summoner/orders_swarm_cooldown.yml`).
    New condition `BattleOrder::classBarAtLeastPercent` (`bar_at_least` in scenarios and layer data; the editor's
    "Only when Rage is at least" row replaces Keep SP for bar classes; summary "Rage full"). The orders list shows a
    class ability's bar cost ("28 Runic Power") instead of SP. Default orders (removed 2026-12-12, the user): `orders:` on the layer's class entries
    (`OfferedClass::orders`), stored per class kind (every promotion step shares them), applied when the list is
    empty at a new game (`GameApplication`, scenario `startNewGame`), `player add` and hire (`recruitCharacter`),
    filtered to known spells; a mastery that unlocks an ability adds its order before the next default the member
    has (`addUnlockedOrder`), unless the member has it or the list is full.
  - **Turn-based**: cooldowns and rune/Frenzy timers run in seconds by each turn's world time
    (`Party::advanceTimedStates`), as `SpellCooldowns`.
  - **Co-op**: the abilities cast through the spell path. `mergeMember` keeps the host's ability state; a guest's Frenzy
    kill seconds join the host's running Frenzy and Cleave's blows take the host's change first;
    `withoutCharacterVitals` marks the timers.
  - **Saves**: `SaveVersionClassAbilities = 220`: the character's seven ability fields after `classResource`, each
    order's `classBarAtLeastPercent`. No `ProtocolVersion` bump (the admission compares save versions).
  - **Console**: `classbar show` lists the ability state; `classbar ability <member> <cleave|fire_rune|thunder_rune|
    frenzy|cooldown:<id>> atleast|atmost <v>`; `classbar orders <member>`; `skill raise <skill>`.
  - **Tests**: `tests/ClassAbilitiesTests.cpp` (8 cases: rows and schools, costs/cooldowns/shares with caps and
    Grandmaster, Frenzy timer, masteries for Standard and every MAW mode, default orders, order skipping on
    cooldown/buff/bar with Conjure Swarm, MAW solo pages, Thunderclap's stun under diminishing returns). Scenarios
    `advanced_classes/standard_party_abilities.yml`, `maw_party_abilities.yml`, `maw_solo_abilities.yml`,
    `default_orders.yml`, `frenzy_timer.yml`, `turn_based_abilities.yml`, and `summoner/orders_swarm_cooldown.yml`;
    phase 2's `turn_based_bars.yml` moved to flat ground with a third press. Results 2026-12-11: unit suite 3606 of
    3606; advanced_classes 15 of 15, summoner 40 of 41 (`pets_standard_solo` once, then 6 of 6), rulesets 82 of 83
    (`maw_solo_multishot_carnage_no_flinch`, known); co-op 115 of 115, and 115 of 115 over a 40/10 ms line.
  - **Open points**: under MAW, Thunderclap's hits are not counted as spells in `MawCombatRules` (they take the ranged
    leech and the attacker's name in hit text); the stagger and per-blow knockback (phase 4); the page art and icons
    (phase 6); the scenario `cast_spell` step clears a member's cooldowns unless `keep_cooldown: true`.
- **Phase 4 (2026-12-11): weapon rules, the Jarl's knockback, point-blank shots, Knight-only items.** Built,
  uncommitted. No save version (221 left free).
  - **Wield rules as data**: `layers/advanced_classes/class_weapons.yml`, read by `ClassWeaponTable` and the
    `ClassWeapons` helpers (`game/rules/ClassWeapons.*`), looked up by class kind (every promotion step shares its
    line's rule). `ItemRules::wield` and MAW's apply `ClassWeapons::applyWield`; `GameMechanics::canCharacterEquipItem`,
    `equipRefusalReason` and `Party::tryEquipItemOnMember` ask `ClassWeapons::equipRefusal` first ("The {class} cannot
    use a shield", "The {class} fights with a bow or a blaster only", `Engine::tr`, in the templates and .po files).
    - Barbarian line (kind 22): a two-handed sword, axe or mace is held one-handed (the MAW Minotaur precedent), so one
      goes in each hand. Each hand deals 0.6 of its weapon's damage rows (`ClassWeapons::handShare`, Standard
      `sharedHandDamage` in `GameMechanics.cpp`, MAW `MawCharacterSheet.cpp` in place of the two-axe cut); the share is a
      penalty and stays outside the +60 % class cap. Recovery is the slower weapon's + 5 % (Standard
      `weaponRecoveryTicks` in melee, MAW `mawCharacterAttackDelay`). Armsmaster: Standard counts it once already; MAW
      already halves it per hand. No two-handed maces exist in the tables yet.
    - Jarl line (23): a mace in the off hand, no shield. Stun (Standard) and paralysis (MAW) already roll from the main
      hand only, once a swing (tested).
    - Marksman line (24): no melee weapon, no shield; a bow or a blaster, and equipping one moves the other to the
      packs (`ClassWeapons::excludedSlot`, inventory full refuses).
  - **Point-blank**: `prefer_bow` in the layer (`ClassWeapons::prefersBow`): the Marksman's attack shoots at any range in
    party and turn-based play when the ordered mode is none or melee (`GameplayActionController.cpp`), as solo's drawn
    bow; with no shot it falls back.
  - **Knight-only items**: `ClassSkillTable` keeps the layer's `promotion_lines` (`registerClassPromotionLines`); a
    restriction to a line's first class admits the classes whose line follows it (`classFollowsLineOf`) at any step:
    the Barbarian and Jarl lines pass "Knights only", the Marksman does not (its line follows the Archer's). The
    same rule would let the Summoner (its line follows the Sorcerer's, kind 14) wear a Sorcerer-only item (none
    exist), never the Necromancer's or the Lich's (kind 15). The wear text lists the lines:
    "Knight, Barbarian, Jarl only" (`tr("{classes} only")` with localized class names).
  - **Knockback** (`knockback:` on the Jarl's rule: push 96, keep margin 24, boss share 0.5, critical interrupt
    6 s Standard cooldown / 1 s MAW): after `ClassResources::blowLanded`, each mace blow that does not kill pushes the
    monster `ClassWeapons::pushDistance = clamp(keep - margin - distance, 0, push x boss share)`, keep = the monster's
    own melee reach of the party (`actorPartyMeleeReach`: radius + the AI's melee range, MM9 its `attackReach`),
    stagger Normal. A critical blow into a wind-up (attack animation) first interrupts it
    (`interruptActorWindUp`, a forced hit reaction): Standard at most once per monster per 6 s, MAW through
    `SpellRules::classAbilityInterruptCooldown` (diminishing returns group 3, 1 s recorded whole, refused below a full
    share: `CrowdControlDiminishing::applyWhole`). The cooldown is stored on the monster
    (`windUpInterruptReadySeconds`). Bosses (boss modifier, boss affix or `ignoresCrowdControl`) are never interrupted
    and pushed half.
  - **Shared world changes** (listed for the Summoner session): `ActorPushStagger {Force, Normal, None}` and a stagger
    argument on `IGameplayWorldRuntime::pushActor`; every existing caller passes Force (Force Wave, MAW's Dragon and
    Thor pushes, actor behaviours, Thunderclap). New `actorPartyMeleeReach` and `interruptActorWindUp`. A `pushed`
    flag on both worlds' actor state (not saved): a pushed monster that stands (movement action None or Stand, e.g. in
    its wind-up, where Normal starts no hit reaction) is carried by the push's inertia through the physics step
    instead of being held by its stance; its own walk clears the flag and takes over. Outdoors the physics step
    refuses a push's step for a living non-flying walker over a drop of more than 100, onto water (a swimmer, or one
    already over water, aside), the void or no floor (`outdoorPushStepRefused`), as indoors; an actor's own walk is
    never guarded. Co-op: `pushActor` carries the stagger byte, new replica call 22 `InterruptActorWindUp` (protocol
    29, already raised this cycle).
  - **MAW**: Thunderclap and Thunder Rune hits count as class-ability spells in `MawCombatRules` (no ranged leech, no
    attacker name in the hit text); Thunder Rune's jumps strike through `applyPartySpellToActor`.
  - **Scenarios**: `equip_item` takes `paperdoll: true` (the paperdoll's plan and hand convention), `expect: refused`
    and `status:` (`ScenarioRuntimeDriver::equipCarriedItemByPaperdoll`).
  - **Solo view model**: two maces or two two-handers show in both hands (the view model's dual kit follows
    `wield`); screenshots looked at.
  - **Tests**: `tests/ClassWeaponsTests.cpp` (layer rules, wield and refusals per class, Standard and MAW pair share and
    recovery, one stun roll a swing, Knight-only items, push clamp, interrupt limits); two world cases in
    `MonsterModifierWorldTests.cpp` (stagger modes, reach, interrupt cooldown; outdoor push stops at the shore and a
    ledge); `InventoryEquipRegressionTests` reads the wear text. Scenarios `advanced_classes/class_weapons_equip.yml`,
    `jarl_knockback_outdoor.yml` (MAW boss half push), `jarl_knockback_indoor.yml` (6t3), `barbarian_two_handers.yml`,
    `marksman_point_blank.yml` (party and turn-based).
  - **Tests 2026-12-11 (second orchestrator, private binary of 19:03)**: unit 3614/3614; advanced_classes, summoner
    and rulesets 142/144 (`rulesets/maw_solo_multishot_carnage_no_flinch` known; `advanced_classes/
    standard_party_bars` step 23, the Barbarian's rage 0 after his swings, passed 3 of 3 on a rebuild of the tree at
    20:00, run 4 at a time); MM6-MM9 world scenarios (`mm6/`, `mm7/`, `mm8/`, `mm9/`, the root `mm6_`/`mm7_`/`mm8_`
    files, without probes and playthroughs) 125/126 (`mm6/goblins_mixed_close_in`: the Goblin Lord's 25 % bow not
    drawn in 20 s, passed 3 of 3 on the rebuild). Co-op: 29 passed before phase 6b's new `runes_thunderclap` recipe
    landed in `projectiles.yml` mid-run and the old binary refused every map after it; co-op is run with phases 5 and
    6 at the end.
  - **Open points**: a wall stopping the push is the movement's ordinary collision (not scenario-tested); the water and
    ledge guard is tested in the world unit case, not a scenario; a two-handed mace does not exist in the tables; the
    view model draws the flail with the mace's model.

- **Phase 6a (2026-12-11): presentation, art and texts.** Built, uncommitted. Effects, glows and sounds are phase 6b
  (separate agent and entry). No save version.
  - **Fury and Runes pages**: painted pages and pictures in the spellbook style (Codex image generation from the
    original vignettes, medallions and the Summoning page; masters, records and scripts in
    `level_generation/ui/fury_runes_pages_20261211/`). Fury: a raging northern barbarian with two great weapons in the
    medallion under a "FURY" banner; Cleave (Novice, left page), Second Wind and Frenzy (Expert, Master, right page).
    Runes: a Jarl with a glowing rune-carved mace under "RUNES"; Fire Rune, Thunderclap, Thunder Rune. The normal
    pictures are toned on the original pages' sepia ramp, keeping only the green caption marks; the lit ones are the
    paintings. No real letters or runes anywhere (six vignettes and the Runes tab were redone for letter-like marks).
    Layout by simulated annealing (`scripts/layout_page.py`, Summoning's method). `scripts/install_runtime.py` replaced
    the 18 placeholders (`sbfu000`, `sbfu01a/b`-`03a/b`, `sbru*` likewise, `stfud_l`, `stfuu_l`, `strud_l`,
    `struu_l`) in `engine/icons_x2` and set the six `SpellbookPageFurySpell*` / `SpellbookPageRunesSpell*` rects in
    `ui/gameplay/spellbook.yml`. The left tabs are the column style of Arcane and Summoning: crossed axes on red,
    a flanged mace with teal light on slate.
  - **Ability icons**: none of their own; every list (battle orders, solo bar and its selector, buff row, Quick
    Reference orders) draws the lit picture through `GameplayObsidianPainter::spellIcon`, as Summoning does.
  - **Class pictures**: `engine/hud_x2/menus/classes/barbarian.png` (crossed great axes), `jarl.png` (one mace with
    teal light) and `marksman.png` (an arrow split by a second in a target), replacing the Knight's and the Archer's
    copies; study `level_generation/ui/advanced_class_pictures_20261211/` (two variants each, sizes sheet).
  - **Texts for bar classes** (`Engine::tr`, named placeholders): Battle Orders member tab draws the bar in its colour
    instead of "no SP" (`GameplayBattleOrders.cpp`), and an order's cost reads "{points} {bar}" with
    `ClassAbilities::costText` ("15", "30-100" for a whole-bar ability whose least differs from the bar, "100" for a
    full bar; unit case in `ClassAbilitiesTests.cpp`). Quick Reference's SP row reads "{bar} {points}" in the bar's
    colour and shrinks like a long class name ("Runic Power 35" fits). Spell inspect (book right-click, solo slot)
    shows the bar's name and `costText` in place of "SP Cost 0" (`SpellInspectOverlayState::costLabel/costText`).
    Solo bar slot: the bar cost in the bar's colour, dimmed while the bar cannot pay; selector "{school} · {cost}
    {bar}". Potions popup: the second meter is the class bar. Left as they were: the aura journal's "no spell
    points" (true for a bar class), the upkeep message (abilities never reach it), `castRefusal` (names the bar).
  - **Languages**: `l10n.py extract` and `update`, then Claude drafts (`import machine --label Claude`) of every
    untranslated advanced-classes text (the layer's class, spell and skill texts, `ClassAbilities`, `ClassResources`,
    `ClassWeapons` and the interface lines above, plus "Fury", "Runes" and "(infusion: {element})") in cs, de, es,
    es-419, fr, pl, ru and zh-cn (80-87 each; no new zh-cn characters). Names chosen, for review: cs Barbar,
    Válečník, Náčelník, Jarl, Střelec, Ostrostřelec, Sokolí oko, Zuřivost, Runy, Vztek, Runová moc; de Barbar,
    Kriegstreiber, Häuptling, Kunstschütze, Präzisionsschütze, Adlerauge, Raserei, Runen, Wut, Runenkraft; ru Варвар,
    Воитель, Вождь, Ярл, Меткий стрелок, Зоркий стрелок, Соколиный глаз, Неистовство, Ярость, Сила рун; fr Barbare,
    Belliciste, Chef de clan, Tireur d'élite, Tireur émérite, Infaillible, Furie, Rage, Puissance runique; es/es-419
    Bárbaro, Belicista, Caudillo, Tirador Certero, Tirador de Élite, Infalible, Furia, Ira, Poder Rúnico (es-419
    Frenzy "Arrebato": "Frenesí" is its Berserk); zh-cn 野蛮人, 战狂, 酋长, 雅尔, 射手, 精准射手, 鹰眼射手, 狂怒, 怒气,
    符文能量. Thane, Warlord and Cleave keep their existing shared entries (an NPC name, an Arcomage card, a talent).
    zh-cn's plural "the next {count} blows cleave" has one form without the number; zh-cn's existing "air", "water",
    "earth" entries are still English (human entries the import keeps).
  - **Captures** (`level_generation/ui/advanced_classes_presentation_20261211/captures/`, 1920 x 1080 and
    1440 x 1080, private binary copy, menu input tours): both pages, a hover and an inspect on each, the Novice page,
    Battle Orders, Quick Reference, the potions popup, Choose Class with each new class and the Marksman in a slot.
    Review page: `viewer/`, published privately (https://claude.ai/artifact/VtwT4fmMycaqRQqfVUMKMC).
  - **Tests** (binary of 19:45 with phases 5 and 6b in flight): unit 3620/3625; the 5 failures are phase 5's and
    6b's work in progress (`EffectDefinitionLoaderTests` effect counts 313/304 and 57, 118; `MarksmanDamageTests`
    Mana Shield absorb; `MawGapTests` id ranges 5/4; `RulesetTests` MAW patches reading a directory); the class
    ability, resource and weapon cases pass. `tests/scenarios/advanced_classes/` 20/23: `marksman_passives_standard`
    and `maw_marksman_blaster` (no living monster 195 at their assert) and `presentation_sounds_looks` (sound 47201)
    belong to phases 5 and 6b.
- **Phase 6b (2026-12-11): effects and sounds of the Fury and Runes abilities.** Built, uncommitted. No save version, no
  co-op protocol change. Study and captures: `level_generation/ui/advanced_classes_effects_20261211/` (README);
  sounds: `level_generation/sounds/advanced_classes_20261211/` (README).
  - **Looks** (no new textures, no native sprites; `advanced_class_effects()` in `tools/fx/generate_projectile_effects.py`,
    installed by the study's `scripts/install_fx.py`, library 166 → 175 effects): the casts of Cleave, Frenzy, Fire Rune
    and Thunder Rune are `spell_auras.yml` party_buff bindings, Second Wind's is a heal, all in front of the party
    (`WorldFxSystem::triggerPartySpellFx` plays a class ability's own binding and never another kind's default).
    Thunderclap is an area look (`runes_thunderclap`, recipe `RunesThunderclap`) at the Jarl's feet, turned to the
    view: a storm-blue wall of force over 400, authored at 105 degrees (between 90 and the Grandmaster's 120: the area
    look is chosen by spell alone). Thunder Rune's leap is a short fast flight from the struck monster to the next
    (`runes_thunder_rune`, `GameplayFxService::queueSpellJump` → `WorldFxSystem::spawnSpellJumpFx`). A rune on a blow is
    the melee library's own fire and air accents (`ClassAbilityLooks::runeAccents` adds the runes' share to the blow's
    elements). Cleave's extra hits get the weapon's own blow and contact look on each monster. Knockback: a dust puff,
    scuff ring and pebbles along the push at the monster's feet, scaled to its height (`jarl_knockback`, with the
    hit-effects setting).
  - **Glows**: Frenzy turns both portrait gauges' glow blood red (arcs or straight meters); in solo the medallion glows
    it in place of the danger glow. While a rune or Frenzy runs, the first-person view model streams motes of its
    colour along the held weapons (fire orange, storm blue-white, blood red), and the swing trail takes that colour
    when the weapon has no element (`ClassAbilityLooks::weaponGlow`, `FirstPersonViewModel::Input::weaponGlowColors`).
    No screen tint (the motes and trail were enough). Cost without these classes: three timer reads where the HUD and
    the view model already draw.
  - **Sounds** (ElevenLabs through `tools/run_elevenlabs.sh`, ledger `ledger.json`: 27 requests, 354 credits charged,
    1,284 committed at the docs rate, of the 10,000 cap): ids 47201-47209 in `sounds.txt`; the six casts are spells
    155-160's sound (column 19 of `layers/advanced_classes/spells.append.txt`); `rune_fire_hit` 47207 and
    `rune_thunder_hit` 47208 on a landed blow while the rune runs, `jarl_knockback` 47209 on a shove (with the
    hit-feedback setting). No bars-full sound (CLASSES.md asks for none).
  - **Co-op**: the blow looks and sounds play in the attacker's game, as melee contact looks do; Thunderclap's cone is
    shared as the Summoners' area looks are (`shareReplicaWorldLook`), and a guest's dry run shows none, so each game
    shows it once. `assert pet_looks` gained `areas_max`.
  - **Captures**: `captures/` (native 1920 x 1080, 0.15x game speed, private binary copies, menu input tours from
    `scripts/capture/`): every cast, both blows with the runes (fire accents, the leap, the dust), Thunderclap from the
    caster and from behind, Cleave's blow on three soldiers, Second Wind, Frenzy's cast and HUD glow, and the solo view
    model with each glow. Review page: https://claude.ai/artifact/N7vVsorCjT9wmsjj746yL1 (private).
  - **Tests**: unit 3626/3626 (new case "the class abilities' looks..." in `ClassAbilitiesTests.cpp`; effect counts and
    bindings in `EffectDefinitionLoaderTests.cpp`). `tests/scenarios/advanced_classes/` 22/23, the
    23rd `presentation_sounds_looks.yml` (new: every cast's sound, the rune and knockback sounds on blows,
    Thunderclap's one cone; standard then MAW) failing on a missed blow; it now gives the Jarl three swings with the bars
    empty and passed 4 of 5 reruns (the fifth: "could not load headless gameplay data" while another session wrote
    the tables). Co-op suite 115/116 without and with `COOP_LINE="40 10 0"` (the binary of 19:53); the one failure,
    `net_class_ability_looks` (new), passed both ways on the final binary after the bar sync and loader fixes.
- **Phase 5 (2026-12-11): the Marksman's damage, MAW's blaster on the Bow skill, the blaster ladders.** Built,
  uncommitted. No save version; the co-op party missile request gains the infusion's two fields (protocol 29,
  already raised this cycle).
  - **Data** (`layers/advanced_classes/class_weapons.yml`, Marksman line, kind 24): `wands: false`;
    `shot_passives: {precision_percent: 15, infusion_percent: 25, infusion_elements: [Fire, Air, Water, Earth]}`;
    `maw_blaster: {skill: Bow, master_delay_divisor: 1.7}`. Read by `ClassWeaponTable` (`ClassWeapons::shotPassives`,
    `applyShotPassives`, `shotPassivesTooltip`, `mawBlaster`).
  - **Passives, both rulesets, arrows and blaster shots**: applied inside each ruleset's `resolveCharacterAttack`
    (Standard's base; MAW's after weakness, on the shot's own roll, before the bow's add-ons and before MAW's crit).
    Precision scales the damage and its min/max; the infusion is 25 % of the shot's damage after Precision, one random
    element of the four per shot (`CharacterAttackResult::infusionDamage`, `infusionType`), scaled by the talent share
    and Weak with the shot, shared in proportion over a fanned volley, copied to the Master bow's second arrow. It
    travels on the party missile (request, projectile state, co-op replica call; not saved) and joins the hit at a
    direct impact through `addPartyArrowElements` as a weapon element, resisted by its element (not on Carnage's
    splash). Never through `ClassResources`, so outside the Barbarian's and Jarl's +60 % cap. The hit line ends
    "(infusion: fire)" (`GameplayCombatController`); the Bow and Blaster skill popups add the passives' text.
  - **MAW, Marksman only: the blaster on the Bow skill.** `mawWeaponSkill` and `MawItemRules::weaponSkill` give a
    Blaster item the rule's skill (Bow); `MawCharacterSheet` gives the main-hand blaster the ranged rows of a bow at its
    item power (its own base or artifact row: dice, rung; 2 % a Bow point) and the ranged attack
    (`CharacterCombatRows::blasterAttack`, new); `mawCharacterAttackDelay` takes the bow's delay at the blaster's item
    level and skill, divided by 1.7 from Bow Master (damage multiplier kept); the shot carries the blaster's own
    enchantment and Fire Aura (the bow slot is empty). **The shot is energy at every mastery** (user, 2026-12-11:
    "blaster shots should always be energy"), unresisted as MAW resolves every blaster's, so MAW's energy rules
    (legendaries, leech, Spellstrike, hit text) treat it as a blaster's. An earlier build of this phase made it a
    physical shot with the monster's lowest resistance from Grandmaster; that is gone, with its `PartyMissileResistance`
    enum (the missile path keeps `weakerOfPhysicalAndFire` for fire arrows). The item comparison adds "Your shot:
    {minimum}-{maximum} damage, recovery {recovery}" (`mawClassBlasterShot`), and the attack speed line is divided at
    Master. Hesper's Blaster Cannon and Shotgun follow on their own bases (`rulesets/maw/worlds/hesper/item_bases.yml`).
    Other classes and Standard keep their blaster. Checked: every blaster shot is energy (`Irresistible`) for every
    class in both rulesets (`GameMechanics::resolveCharacterAttackAgainstArmorClass` and `GameplayActionController`
    set it for the Blaster mode); the Cannon's burst keeps the shot's type and the Shotgun's seven bolts are
    Blaster-mode missiles. Nothing was other than energy.
  - **MAW fix on the way**: with weapon elements on a party missile, MAW resisted the main part by its damage type
    instead of the resistance the shot chose (fire arrows' "lower of fire and physical"); it now uses `hit.resistance`.
  - **Standard fix (phase 3)**: Fire Rune's fire added nothing under Standard (`resolveMeleeAppliedDamage` dropped
    `rulesElementalDamage`); it now adds it when the rules add weapon elements.
  - **Ladders (orchestrator's rulings: found blasters reach the ladders, and keep their strength).** The found
    blasters, the MM7 and MM6 Blaster (866, 1666) and Blaster Rifle (867, 1667), the only MM6-MM8 blaster items
    (Archibald's script in out12, mdt15's monsters, MM6's Control Center), stay exactly the MAW artifacts they were:
    a top-rung weapon (rung 6) at the party's level, for every class; their `items.yml` lines are HEAD's. The ladders
    are MAW rows 13000-13004 (Blaster I-V) and 13005-13009 (Blaster Rifle I-V) in
    `rulesets/maw/content/items_blasters.append.txt` (hand-written contribution after the generated ones in
    `ruleset.yml`; MAW id range items 13000-13099), with `data/items.yml` bases at the bow ladder's rungs 1-6 and 3 or 5
    dice. The Emerald of Power turns a found blaster into the top of its ladder, Blaster V or Blaster Rifle V, at the
    item power and drop level of the party's level when it is used (`emerald_steps` in `items.yml`,
    `MawItemData::emeraldStep`, followed first by `MawCraftingRules::upgradeBaseType`, which lets that one artifact
    through). The artifact and the base row both deal `floor(level / 5)` item power at rung 6, so the step never loses
    damage; from then on it is a base item for the Crafting Cube, Pandora's Cube, the Eye and the Hourglass, and no
    longer follows the party's level by itself. Why the found blasters stay artifacts: a script, a map or a monster gives
    an item with no ruleset fields, and MAW keeps a placed item at power 0 (MM9_BALANCE_DESIGN "a placed item keeps
    power 0"), so as base rows they would deal next to nothing. **Rungs I-IV are not reachable in play yet**: no new
    random drop, and the Emerald takes a found blaster straight to V; they stay in the tables for phase 7 to place as
    loot (the Emerald climbs them one rung each). Past V, MAW's own rule goes on: an Emerald on Blaster V gives the
    stronger Blaster Rifle V (the weakest base of the skill above it), and Blaster Rifle V goes nowhere. Standard is
    unchanged; Hesper's guns stay on their own bases.
    A Knight's found blaster under MAW (Blaster Expert 10, Might 15; character sheet rows, the melee rows with the
    blaster in hand; Blaster 866 / Blaster Rifle 867):

    | Party level | Before (HEAD's artifact) | Now |
    |---|---|---|
    | 50 | 23-44 / 25-45 | 23-44 / 25-45 |
    | 100 | 29-65 / 31-66 | 29-65 / 31-66 |
    | 200 | 43-107 / 45-106 | 43-107 / 45-106 |

    "Before" ran the build from before the ladder changes (bin5: this phase's Marksman code, which a Knight does not
    reach, with HEAD's artifact lines); the build from before phase 5 no longer starts on today's tree (another
    session's `projectiles.yml`). The artifact damage code and the four artifact lines are HEAD's, and
    `MarksmanDamageTests` checks the artifact against the top-rung formula at 50, 100 and 200.
  - **Mana Shield to Master** (Sharpshooter, Deadeye) under MAW: already in the layer since phase 1; checked.
  - **Wands**: refused with "The {class} cannot use wands" (`ClassWeapons::equipRefusal`); scrolls are not weapons.
  - **Notes for phase 7**: the passives are now inside `resolveCharacterAttack`, which the solo_sim harness probes;
    `marksmanfight.py` must not multiply them again. MARKSMAN_BLASTER_RESULTS measured "never resisted" at up to
    +18 % late on Doom and Road to Insanity against the lowest-resistance rule, so with the energy ruling ÷ 1.7 may need
    ÷ 1.8 there.
  - **Tests**: `tests/MarksmanDamageTests.cpp` (11 cases: layer numbers; Standard passives on arrows and blaster shots,
    all four elements, Archer and melee unchanged; MAW passives against a table without them; infusion at the monster
    in both rulesets; MAW blaster rows = the Recurve Bow's for Blaster Rifle II and the top bow at the party's level
    for the found Blaster Rifle, delay equal at Expert and ÷ 1.7 at Master, energy at Master and Grandmaster, own
    enchantment, the Archer's blaster unchanged; Standard's Marksman blaster unchanged; ladders: I-V rows and rungs,
    the four found blasters are rung-6 artifacts and a Knight's found Blaster deals the top-rung formula at party levels
    50, 100 and 200, the Emerald makes each found blaster V at the party's level's power with equal damage (then
    Blaster V to Blaster Rifle V, Rifle V nowhere), I to II and on, bad steps refused; wand refusal; Mana Shield Master; the
    hit line). `MawCraftingTests` is HEAD's again (the found Blaster Rifle is the top-rung artifact it was).
    `RulesetTests` accepts an append-only contribution; `MawGapTests` counts five MAW id ranges. Scenarios
    `advanced_classes/marksman_passives_standard.yml` (wand refused; arrows and blaster shots fire, one of four at
    least lands: a Standard shot may miss) and
    `maw_marksman_blaster.yml` (Archibald's Blaster Rifle becomes Blaster Rifle V with the Emerald, worn on Bow,
    refused to an Archer without Blaster, a shot lands).
  - **Test results** (private binary copies, after the three follow-ups): unit suite 3630 cases, all passed. Scenarios
    `advanced_classes/` and `rulesets/`: 106 run four at a time, 4 failed; `advanced_classes/maw_party_bars` and
    `standard_party_bars` pass alone, `advanced_classes/default_orders` (phase 3's melee orders, no blaster) failed
    alone once at another step and then passed twice; `rulesets/maw_solo_multishot_carnage_no_flinch` fails alone too
    (known, not this phase's). This phase's `maw_marksman_blaster` and `marksman_passives_standard` passed in every
    run (3 of 3 each). An earlier run, before the follow-ups, also ran combat/, carnage_arrow_blast and the 21 co-op
    scenarios that attack or shoot (no COOP_LINE): all passed. `tests/scenarios/hesper/` is empty.
  - **Open point**: the Blaster and Rifle ladders deal the same at the same rung (they differ in dice only).
- **Class info (user request 2026-12-11): traits on Choose Class, the class view in game.** Built, uncommitted. No save
  version, no co-op change. Study, captures and review page: `level_generation/ui/class_info_20261211/` (README;
  https://claude.ai/artifact/5MG1WrUTBEq4kg9Rsx2xie, private).
  - **Traits as data**: a `traits:` list on a layer class (`LayerDefinition::OfferedClass::traits`, parsed in
    `RulesetDefinition.cpp`): a text, or `{text, ruleset: mmerge|maw}`. `game/rules/ClassTraits.*` fills
    `{placeholders}` from the bound class bar and weapon rules (`{bar}`, `{bar_damage_per_point}`, `{bar_damage_full}`,
    `{bar_faster_from}`, `{pair_share}`, `{knockback_boss_share}`, `{interrupt_seconds}`, `{precision}`, `{infusion}`,
    `{infusion_elements}`, `{blaster_skill}`, `{blaster_divisor}`...); `GameDataLoader::loadClassTraitTable` keeps the
    active ruleset's entries and fails the load on a placeholder the class does not fill. Written for the Barbarian,
    Jarl, Marksman and Summoner lines (every step shows its line's); Standard and MAW differ for the Jarl (interrupt
    and stun against paralysis), Marksman (Mana Shield, blasters on Bow), Summoner (spell points once against
    reserved) and MAW's solo run lines. Base and MAW classes have none yet: a few YAML lines each.
  - **One drawer** (`game/ui/ClassInfoPanel.*`, an abstract canvas): title, description paragraphs, the Traits block,
    and the line's skill table (moved from `NewGameScreen::drawClassLineTable`; the mastery letters and colours moved
    with it). Choose Class draws it in its column and scrolls description, traits and table as one under a fixed
    title row; the Mastery Table popup uses the same table.
  - **In game** (`game/ui/GameplayClassInfoView.*`, `GameplayClassInfoHeader.*`): held inspection, as the other right
    button popups: while the right button (a touch screen's long press, a pad's X) is held on the name and class of the
    Stats, Skills or Awards page, `CharacterInspectOverlayState::classInfo` draws the panel over the screen: the line's
    picture and description, a promotion's own paragraph, the traits, and the table for the character's race with
    their current step lit (no starting marks). Laid out wide (text left, table right) at Choose Class's size, smaller
    only when the window is too short; nothing is drawn or worked out while it is closed. The header is a pad D-pad
    target. The class box's right-button help on the party sheet stays as it was (description and MAW matrix): traits
    there overflowed the screen under MAW.
  - **Languages**: `l10n.py` extracts layer `traits`; `extract` and `update`, then Claude drafts (`import machine
    --label Claude`, marked for review) of the 30 new texts (27 traits, "Traits", "{list} or {last}",
    "{name} · level {level}") in cs, de, es, es-419, fr, pl, ru and zh-cn, with each language's established ability and
    skill names.
  - **Tests**: `tests/ClassInfoTests.cpp` (4 cases: Standard's lines with the tables' numbers and no braces left,
    MAW's own lines, numbers following a rebound bar table, unknown placeholders; the header's open/close hit logic on
    `character.yml`). Unit 3629/3630: the one failure is phase 5's `MarksmanDamageTests` "MAW's blaster ladders"
    (line 571), whose test and MAW blaster data were being edited by that session during this run; the same suite
    passed 3630/3630 on this work's first binary. `tests/scenarios/advanced_classes/` 22/23: `maw_marksman_blaster`
    ("found 0 living actors of monster 195", phase 5's, flaky before this work).
- **Barbarian solo page (2026-12-11): Terrify and Whirlwind in a MAW solo run.** Built, uncommitted. Save version
  221 (`SaveVersionWhirlwind`). Review page: `level_generation/ui/barbarian_solo_page_20261211/` (README;
  https://claude.ai/artifact/4ibsRPxh6uZnxTsXPs2Mj2, private).
  - **Rows and data**: spell rows 161 Terrify (Novice, slot of 155) and 162 Whirlwind (Master, slot of 157) in
    `layers/advanced_classes/spells.append.txt` and its `english/` copy; `class_abilities.yml` entries with
    `talent_run: only` (`ClassAbilityRun::OnlyWithTalents`; `talent_run` now reads `true|false|only`), `duration` as
    `{seconds, per_point, maximum}`, `spins`, `spin_interval`; Terrify has no `grandmaster:` (user), Whirlwind's
    GM is 8 spins. `ClassAbilities::pageSpell` puts them in Cleave's and Frenzy's places;
    `SpellSchool::classAbilityPageSlotSpell` / `classAbilitySpellIds()` give their page slot and mastery
    (`spellIdRangeForMagicSkill("Fury")` stays 155-157; callers that walk ability ids use `classAbilitySpellIds()`).
    Default orders (layer.yml): Second Wind (own HP < 40), Whirlwind (bar 100, `distance: [0, 407]`), Frenzy (bar
    100), Terrify (own HP < 60, `distance: [0, 407]`), Cleave, melee; `distance` is new in `parseClassOrders`. The
    MAW solo trait line names the new page.
  - **Terrify** (`ClassAbilityCasts.cpp terrify()`): every hostile living actor within 1024 (3D, edge distance) gets
    `GameplayActorHitDebuff::Fear` (new, both worlds' `debuffActor`; co-op `ReplicaWorldCalls` decodes it) for
    (4 + 0.05 × points) s, at most 8, through `classAbilityHoldSeconds` with `ControlGroup` (MAW diminishing
    returns, bosses/Unstoppable half); no resistance roll; the worlds' fear rules free it on party damage. Ring look
    `fury_terrify` scaled radius/512 (`spawnSpellAreaVisual` gained a scale, carried to guests in
    `ReplicaWorldLook.height`), camera shake 0.6 for 0.45 s, roar 47210. Status "{name} roars: {count} monster(s)
    flee(s)" or "... but no monster is near".
  - **Whirlwind**: `ClassAbilityState` gains `whirlwindSpinsLeft`, `whirlwindSeconds`, `whirlwindBar` (saved at 221,
    co-op: spins merged host-first, seconds a vital). Cast spends the full bar; the bar held for the rage bonus
    (`bonusBar`, inside the +60 % cap). `strikeWhirlwindSpins` (GameplayInteractionController) strikes each due spin
    as talent blows (`TalentBlow.spin` → `PartyAttackConfig.whirlwindSpin`): every monster within 407.2 all around,
    share (40 + 0.25 × points) %, at most 60 %, one roll each; no recovery, no follow-ups, `hit.noRage` (MAW's
    `gainRageFromBlow` skips it), class `blowLanded` as an extra blow (Battle Frenzy, Onslaught, Bloodthirst apply,
    Sweeping Blows and per-attack refunds do not, kills count). While spinning, attacks, spells, abilities and
    talents are refused ("{name} is spinning"); he can walk. Turn-based: every spin at once, then his melee recovery
    as the one action. Looks: `fury_whirlwind` swirl per spin, whoosh 47211 per spin after the first (the row's sound
    is the first), the ordinary hit sounds; first person: the view model's new per-kit whirlwind clips (below).
    Whirlwind skips the view model's cast gesture (`prepareViewModelCast`), so the first spin starts at the press.
  - **First-person spin** (view-model agent): five 0.5 s clips (`dualwhirlwind`, `onehandwhirlwind`,
    `handtohandwhirlwind`, `twohandwhirlwind`, `polewhirlwind`) baked into the human arms
    (`level_generation/props/items_claude/whirlwind_20261211/`, `install_human.sh` → `tools/install_model.py
    --view-model`), new `assets_dev/engine/view_model/arms.textkeys.json`; `FirstPersonViewModel::startTalent` queues
    one clip per spin (blend in from idle and out at the end; falls back to two power sweeps without the clips).
  - **Page, effects, sounds**: page pictures `sbfu04a/b` (Terrify) and `sbfu05a/b` (Whirlwind) in `icons_x2`, rects
    `SpellbookPageFurySpellTerrify`/`Whirlwind` in `spellbook.yml` (`fury_runes_pages_20261211/scripts/install_solo.py`,
    5 Codex runs); effects `openyamm:fx/impact/fury_terrify`, `fury_whirlwind_spin` (generator
    `tools/fx/generate_projectile_effects.py`, `advanced_classes_effects_20261211/scripts/install_fx.py`; recipes
    `FuryTerrify`, `FuryWhirlwind`); sounds 47210 roar, 47211 whoosh (ElevenLabs, 6 requests, 63 credits;
    `level_generation/sounds/advanced_classes_20261211/install.py`).
  - **Languages**: `extract`, `update`, Claude drafts (`import machine --label Claude`) of the 13 new engine texts in
    cs, de, es, es-419, fr, pl, ru and zh-cn (decimals with a point, as the rows' other texts); no new zh-cn, ru, cs
    or pl characters. "The talents take the place of {spell} in a solo run" (the refusal of 155/157 in a MAW solo
    run) was untranslated and got drafts too.
  - **Docs**: CLASSES.md "Where talents are active" (the solo page, Grandmaster, Arms interactions, turn-based, looks,
    orders); Ids and save versions above.
  - **Tests**: unit cases in `tests/ClassAbilitiesTests.cpp` (5: page visibility and places; Terrify's
    numbers and MAW diminishing returns; Whirlwind's spins, timing, refusals, held bonus, turn-based, GM; no rage from
    a spin hit under MAW; the default orders with `distance`), the world test `tests/BarbarianSoloPageWorldTests.cpp`
    (in `openyamm_runtime_tests`: on oute3 the monsters within 1024 flee for 5 s, the one beyond does not, a party hit
    frees one), `EffectDefinitionLoaderTests` counts 315/120; scenarios `advanced_classes/maw_solo_terrify.yml`,
    `maw_solo_whirlwind.yml`, `maw_solo_whirlwind_turn_based.yml` (new), `maw_solo_abilities.yml` (updated),
    `ClassInfoTests` (the MAW solo trait). Results on the final binary: unit 3635/3635 (the first pass's other nine
    failures were the Summoner session's `pets.yml` edit in flight, green on the rerun); runtime test 1/1;
    `advanced_classes/`, `summoner/`, `rulesets/`, `turn_based/` 162/164 four at a time, the new four and
    `default_orders`, `turn_based_bars` pass alone; `advanced_classes/standard_party_bars` 2/3 alone on both
    binaries (step 23/24: one member's bar 0, all her swings missed; Standard melee is not on this work's path) and
    `rulesets/maw_solo_multishot_carnage_no_flinch` 0/3 (known); MM6-MM9 worlds 126/126; co-op 116/116 and 116/116
    over `COOP_LINE="40 10 0"`.
  - **Choices the spec left open**: spin hits are whole blows for leech and on-hit effects (at their share), without
    a hit reaction (no stun-lock); a missed spin blow plays the ordinary miss swing; Terrify's text when nothing is
    near; spells, abilities, talents and attacks are all refused while spinning; dual weapons in the spin clip half
    a turn apart, the one-hander's empty fist circles too.
  - **Open points**: in co-op the host does not see a guest's spin swirl (the guest strikes its own spins; the
    host's swirl does reach guests); the arms' spin clock runs on real frame time and the strikes on game time, so
    at a very low frame rate they drift apart (exact at 60 fps); turn-based shows a single spin of the arms.
  - **Notes for the Jarl's Thunder Bolt** (shared files): `class_abilities.yml` now has `talent_run: true|false|only`
    and map-form `duration`; rows 161-162 sit after 160 in `spells.append.txt` (and `english/`), and the scratch
    writer that added them (`assets_data.py`) edits by row id, so renumbering 158-160 does not touch them; the page
    art installer `install_solo.py` writes `SpellbookPageFurySpell*` rects only (the Runes page rects are
    `install_runtime.py`'s); the sounds installer keys on the row's sound id and needs the row present first, and its
    `SUPPLIED` entries take files from `supplied/`.
- **Jarl Thunder Bolt (2026-12-11): Thunder Bolt replaces Fire Rune; Frenzy's and Whirlwind's supplied sounds.** Built,
  uncommitted. Save version 222 (`SaveVersionThunderBolt`). Review page:
  `level_generation/ui/jarl_thunder_bolt_20261211/` (README; https://claude.ai/artifact/F5u7Xp3ZbzTZqtcswVCRhH,
  private).
  - **Rows**: `SpellId::RunesThunderRune = 158` (Novice), `RunesThunderBolt = 159` (Expert), `RunesThunderclap = 160`
    (Master); `RunesFireRune` is gone. `SpellSchool` ranges and the page's first slot follow; `spells.append.txt` and
    its `english/` copy carry the new rows (159: Display Object 13010, Impact 13011, recovery 80, cooldown 6, no
    school), `skill_des.append.txt` the masteries' lines, `layer.yml` the Jarl's orders (Thunderclap bar 100, Thunder
    Rune, Thunder Bolt, melee) and trait line. `class_abilities.yml`: `thunder_bolt` (cost 15, cooldown 6, GM 5, range
    1536, share {100, 1, cap 150}, stun 1 s, `talent_run: true`), Thunderclap `blow_percent: 150`. Engine
    `object_list.txt` gains 13010 Thunder Bolt (speed 3072, lifetime 256, fallback sprite 3AXE) and 13011 its impact
    (sprite `spell57c` as Arcane's: a bound impact effect of a binding-only recipe needs an impact object with a sprite;
    the sprite itself is not drawn). Fire Rune is out of the code, data, effects, sounds, console and co-op merge
    (`fireRuneSeconds`, `applyFireRune`, `blowWeapons`, its glow and hit sound).
  - **Thunder Bolt** (`PartySpellSystem`, `ClassAbilityCasts`): (Actor, Projectile). A chosen monster must be living,
    hostile, visible and within 1536 (3D from the party's feet, less its radius), else "No monster within reach of
    {spell}" (refused before anything is paid); with no monster chosen it asks for one as any actor spell does, a quick
    cast with none refuses. Damage `thunderBoltThrow`: Thunderclap's whole blow (`blowAttack`, one roll, the ruleset's
    crit and built-in bonuses) x (100 + skill) %, at most 150 %, physical; recovery a third of that blow's; the Arc
    talent chain skipped; status "{name} hurls {spell}". The hammer model `projectile_hammer.glb` (object 13010, side
    spin 720°/s; the props agent) and the effect `runes_thunder_bolt` (flight: storm-blue trail with an electric arc;
    impact: blue-white flash, crack, ring, sparks). The stun lands in the shared combat-event consumption
    (`GameplayCombatController`, `thunderBoltStruck`: `classAbilityHoldSeconds` with `ParalyzeGroup`), so a kill still
    fills 15 and nothing else of a melee blow happens. Battle orders skip it while the attack's target is beyond its
    reach (`ClassAbilities::targetRange`, `castableOrderSpell`).
  - **Saves**: 222. `migrateThunderBoltRunesPage` (220-221): Fire Rune's battle and upkeep orders and cooldown go,
    cooldowns 160 -> 158 and 159 -> 160, `addUnlockedOrder(159)` for members who know it; `fireRuneSeconds` is read and
    dropped.
  - **Page art** (agent): `sbru01a/b` Thunder Rune, `sbru02a/b` Thunder Bolt (one Codex run, three takes), `sbru03a/b`
    Thunderclap; rects `SpellbookPageRunesSpellThunderrune/Thunderbolt/Thunderclap` (`fury_runes_pages_20261211/`,
    README section).
  - **Sounds** (`level_generation/sounds/advanced_classes_20261211/install.py`, README): 47204
    `runes_thunder_bolt_launch` (StormBoltLaunch, first second, 0.3 s fade, +7 dB), 47207 `runes_thunder_bolt_impact`
    (ThunderBoltMissileDeath), 47203 Frenzy (BerzerkerCaster: no voice line, 2.1 s; the fallback BloodlustTarget not
    needed), 47211 Whirlwind (HeroBlademasterWhirlwind, the last 60 ms crossfaded into the start for a click-free loop,
    0.79 s). Fire Rune's two files are removed; ElevenLabs takes stay in `out/`. No ElevenLabs requests.
  - **Whirlwind's loop**: one looping instance (`WorldFxSystem::noteWhirlwindSpin`) started by the first spin's swirl
    and kept one spin interval past each swirl, then faded over 80 ms and stopped; the time runs in both world runtimes'
    `updateWorld` (headless too). The per-spin whoosh and the row's cast sound (162's is now 0) are gone. A member who
    can no longer act stops spinning (`strikeWhirlwindSpins`). Co-op: a guest hears the host's loop through the shared
    swirl and it stops there too. Turn-based: the one swirl of the turn's action sounds one spin interval.
  - **Languages**: extract, update and Claude drafts (`import machine --label Claude`) of the 9 new engine texts in cs,
    de, es, es-419, fr, pl, ru and zh-cn (decimals with a point).
  - **Docs**: CLASSES.md (the page table, orders, per-point numbers, Grandmaster, "lightning and the hammer").
  - **Tests**: `ClassAbilitiesTests` (rows and masteries, Thunder Bolt's numbers and refusals, orders, readiness, looks
    without Fire Rune, the 220-221 save migration), `EffectDefinitionLoaderTests` (316 effects, 58 flights, 158's aura,
    159/160's recipes and the bolt's binding); scenarios `advanced_classes/thunder_bolt.yml`, `maw_thunder_bolt.yml`,
    `turn_based_thunder_bolt.yml`, `coop/net_whirlwind_loop.yml` (new); `default_orders`, `maw_solo_abilities`,
    `standard_party_abilities`, `turn_based_abilities`, `maw_party_abilities`, `presentation_sounds_looks`,
    `maw_solo_whirlwind(_turn_based)` (loop start, one start a whirlwind, a second start proves the stop),
    `coop/net_class_ability_looks` (160). Results on the final binary: unit 3636/3636; `advanced_classes/` (29) and
    `rulesets/` (83) 111/112, the one failure `rulesets/maw_solo_multishot_carnage_no_flinch` (known, as in the
    Barbarian entry); co-op 117/117 and 116/117 over `COOP_LINE="40 10 0"` (`net_aggro_two_attackers_indoor`, a timing
    check under load: 3/3 alone). After the impact row change (data only) `thunder_bolt` (with a new flight check:
    unhurt 0.1 s after the throw), `maw_thunder_bolt`, `turn_based_thunder_bolt`, `standard_party_abilities` and
    `presentation_sounds_looks` pass again.
  - **Choices the spec left open**: the reach is measured in 3D from the party's feet less the monster's radius; battle
    orders skip Thunder Bolt by the attack's target distance; with no monster chosen the cast asks for one, a quick cast
    at nothing is refused; the Arc talent does not chain from it; object lifetime 256, fallback sprite 3AXE; the
    statuses "{name} hurls {spell}" and "No monster within reach of {spell}"; engine `object_list.txt` rows, as layers
    cannot append objects; the launch raised 7 dB; Whirlwind's loop lasts one spin interval (0.5 s) past each swirl, so
    it stops within half a second of a death, stun or cut, and turn-based plays 0.5 s of it.
  - **Open points**: in co-op the host does not hear a guest's Whirlwind loop (as with the swirl); the loop's time is
    world time, so a pause holds it at most to the end of its interval. Captures, the review page and its audio:
    `jarl_thunder_bolt_20261211/` (Runes page, the bolt in first person and side on at both resolutions). Codex: one
    run, three takes (page art agent); ElevenLabs: none.
- **Promotions and mastery (2026-12-12): every promotion step of the new lines, world by world and ruleset by
  ruleset, and the masteries a promotion gates.** Checked and tested, two small fixes. No save version.
  - **What the game does.** A promotion only raises caps (`class_skills.columns.txt`, MAW's patch). Masteries come
    from teachers (`MasteryTeacherDialog`: the step's cap, else "You have to be promoted to {classes}", naming the
    line's own next class) except the skills that rise with level and no teacher (`teacherlessMasteryLadders`): Fury
    and Runes under every ruleset (`ClassAbilities::grantMasteries`: Standard 4/7/10, MAW by mode: free 4/7/10,
    horizontal and Doom 6/12/20, Road to Insanity 8/16/25, Beyond Madness 10/24/40), and under MAW also Cover, Mana
    Shield, Enlightenment and Retaliation (`MawSkillRules::grantLadderMastery`). Both run when a skill is raised and
    when the class changes (`Party::setMemberClassName`, which every promotion path calls: the scripts' class change,
    `SetPlayerClass`, MAW's `updatePromotions`), never past the new step's cap; a mastery that opens a page ability
    adds its battle order (`addUnlockedOrder`). MAW's Austerity grants one mastery per raise (3/6/9) for every class,
    the new ones included; Standard has no other automatic mastery.
  - **Per world, Standard** (all through the line's own promoters, no world script changed):
    MM6 Osric Temper (Cavaliers, Champions) and Erik Von Stromgard (Warrior Mages, Master Archers): `standard_party`.
    MM7 Light: Frederick Org's Cavaliers, Leda Rowan's Champions, Steagal Snick's Warrior Mages, Lawrence Mark's Master
    Archers, the Wizard and Archmage promotions for the Summoner (`promotions_mm7_light`). MM7 Dark: Black Knights and
    Snipers; the Lich promotion takes a Summoner's jar and leaves it a Conjurer (`promotions_mm7_dark`). MM8: Sir Charles
    Quixote's Champion makes a Barbarian a Chieftain and a Thane a Warlord at once (as a Knight a Champion), the
    Marksman and the Summoner keep their classes with the honorary reward, the repeat topic promotes nobody
    (`promotions_mm8`). MM9: the promoters' "Promote our eligible characters." (Thorfinn's Mercenary, Fridleif's
    Gladiator, Fenja's Ranger, Tymon's Scholar, Johannes's Mage) names each new class ("Bjorn is now a Warmonger.") and
    a second pick has nobody left (`promotions_mm9`). Xeen promotes by class name as MM9 (not replayed here).
  - **MAW**: the promoters still give the first step; a finished last-step quest of the line a new class follows
    makes it the last step at once (`updatePromotions`, the line's worlds copied to kinds 21-24, Elder/Ultimate/Supreme
    by them); party (`promotions_maw_party`, MM7, horizontal) and solo (`promotions_maw_solo`, MM6: the Barbarian's
    solo page opens Second Wind at Warmonger and Whirlwind at Chieftain, the Marksman's Mana Shield reaches Master with
    the Warrior Mage step).
  - **Mastery checks**: in each scenario a Fury or Runes level above the step's cap stays at the cap's mastery (the
    page's next abilities unknown), the promotion grants the reached mastery with its abilities and orders, and a raise
    after it grants the next (`skill raise`). Teachers per step for weapons, armour, Regeneration, Disarm Traps,
    Summoning and MAW's Body Building, and the MAW ladders on a class change: `tests/AdvancedClassesPromotionTests.cpp`.
  - **Fixes**: (1) the class texts: the Chieftain's and Warlord's said "Master in Fury/Runes", the table (and the
    user's decision) is Grandmaster; the Warmonger and Warlord now name Master Regeneration, and MAW's Sharpshooter and
    Deadeye texts describe the new Meditation and Body Building caps (`english/class.append.txt`,
    `rulesets/maw/class.txt`; the translations need the next `tools/l10n.py extract`/`update` pass). (2) MAW
    mercenaries: `MawClassRules::mercenaryClassKinds` now appends the layers' kinds the continent offers (the review's
    agreed item; `registeredClassPromotionLines()` in `SkillData`), so MAW hires Barbarians, Jarls, Marksmen and
    Summoners as Standard does; a hire's step follows the leader's as for every class. The release gate (phase 8)
    still has to empty the creation offers, which empties these too.
  - **Found, left as they are** (closest to the Knight/Archer behaviour): a step-2 class reads to the scripts as the
    first step-2 class of its line by id (a Chieftain or Warlord as Black Knight, a Deadeye as Master Archer, on either
    path); no script tells Champion from Black Knight for these lines, so nothing differs. MM6's path-change topics see
    a Deadeye or Archsummoner as a Master Archer or Arch Mage and "change" them to the same class (no effect, no cost).
    The MM9 promotion line "{name} is now a {class}." has no "an" form ("a Archsummoner", also "a Arch Mage" for
    vanilla classes): an engine text question for the translation pass. The promotion awards are the party's quest
    records ("Promoted to Cavalier", "Promoted to Champion."), the same for every class, as before.
  - **Tests (2026-12-12)**: unit `AdvancedClassesPromotionTests.cpp` (4 cases: Standard teachers per step and the
    steps' texts against the caps, MAW teachers, masteries granted by class changes under Standard and MAW horizontal,
    MAW mercenary kinds); full unit suite 3640/3642, the two failures the calibration agent's numbers changing under
    their tests (`ClassAbilitiesTests` Thunder Bolt's cost 15 -> 10, `ClassWeaponsTests` the Jarl's hand share
    0.7 -> 0.65). Scenarios (new) `advanced_classes/promotions_mm7_light`, `promotions_mm7_dark`,
    `promotions_mm8`, `promotions_mm9`, `promotions_maw_party`, `promotions_maw_solo`: 6/6. `advanced_classes/` and
    `summoner/` with `rulesets/quest_pouch_lich_promotion`: 73/77; the four failures (`maw_party_bars`,
    `standard_solo_bars`, `standard_party_abilities`, `maw_solo_terrify`) fail the same on a binary built before these
    changes (bar numbers being recalibrated in the tree), not promotion-related.
- **Open points (co-op Whirlwind, turn-based arms, scenario seed) (2026-12-12).** Built, uncommitted. No save version,
  no new texts. The co-op wire changes ride the uncommitted ProtocolVersion 29.
  - **Co-op: a guest's Whirlwind on the host** (CO-239 in `MULTIPLAYER_OPEN_ITEMS.md`, closed). A guest's game strikes
    its own spins and showed their swirls only there. `spawnSpellAreaVisual` now builds a `ReplicaWorldLook` (with the
    loop's `soundSeconds`) and, in a guest's game, also sends a class ability's look to the host
    (`ReplicaWorldCalls::areaLook`, call 23: spell, point, yaw, height at most 16, sound seconds at most 30, finite).
    The host's `playGuestWorldLook` queues it and shows it at its next world update (the guest's command it arrives
    in holds the host's sounds back, so shown at once its loop stayed silent), and the look goes on to the other guests
    only (`ReplicaWorldLook::shownBy`, `hostSendWorldLooks` builds one message per guest; `soundSeconds` is on the wire
    of `WorldLooks` too). The loop starts and stops with the guest's swirls, so a guest's death, stun or end stops it
    within one spin interval plus the line's delay. Two bugs the scenario found on the way: Whirlwind's time left
    (`whirlwindSeconds`) never reached a guest's game after the cast (a mirror's timers do not run, and it was no
    vital), so the guest's spins after the first never came due: it is now a vital
    (`CharacterVitals::Member::whirlwindSeconds`); and a class bar a guest's own game filled (`classbar set`, a kill)
    drained at once on the host, as `applyMirror` put back the host's old idle time over `mergeMember`'s hold: the
    guest-character handler in `CoopSession` now keeps the merged `classResourceIdleSeconds`.
  - **Turn-based Whirlwind arms**: a turn-based action strikes every spin at once (`strikeWhirlwindSpins` with
    `allNow`), so the arms now play the whole count: `noteViewModelTalent("whirlwind", spins, rate)` and
    `FirstPersonViewModel::startTalent(..., repeats, repeatRate)` queue the spins (1-16) at
    `ClassAbilityLooks::WhirlwindTurnBasedSpinRate` 2x (8 spins 2 s, 10 at Grandmaster 2.5 s), and the one swirl of
    the action holds the loop for spins x interval / rate (`noteWhirlwindSpin(..., holdSeconds)`,
    `ClassAbilities::whirlwindSpinInterval`). Real time keeps one spin per swirl as before.
  - **Scenario seed** (ROB-2-8): the per-visit seed (`m_sessionChestSeed`, chests, loot and the monsters' AI rolls) was
    random_device ^ clock even in scenarios. `GameSession::takeMapVisitSeed(map)` gives it from the root seed
    (`randomStreamKey(root, RandomDomain::MapVisit = 23, map name, visit count)`) when the scenario runner pins it
    (`setMapVisitSeedsFromRootSeed(true)` in `ScenarioRuntimeDriver::initialize`; the count restarts with each
    `setRandomRootSeed`); normal play draws as before. Both world runtimes take it (`setVisitSeed`, outdoor before
    `initialize`, indoor through `IndoorSceneRuntime`'s constructor). `mm6/goblins_mixed_close_in.yml` was retuned for
    the fixed seed: the Goblin and the Hobgoblin shoot once each, the Goblin Lord does not; every melee assert `before:
    12`.
  - **Immobile monsters keep their place under blows** (deciders' ruling A): one check per runtime,
    `actorKeepsItsPlace` (outdoors `MapActorState::immobile`, which folds in the bolster's; indoors the placed flag or
    `aiState.bolster->immobile`), used by `actorKnockbackVelocity` (live hit and death knockback) and `pushActor`
    (and the indoor Wing Buffet push). The hit reaction still plays. MM9's fleeing placed civilians are no longer
    nudged by hits (accepted). New scenario `mm8_immobile_monsters_blows.yml` (a Knight's 40 blows on an MM8 boulder,
    it stays within 0.5).
  - **Class abilities take no spell talents** (ruling B): `PartySpellSystem` skips the talents' chain (Arc) for every
    class-ability row (`isClassAbilitySpell`), in place of the Thunder Bolt special case; `MawCombatRules` gives a
    class ability's missile no spell-talent damage bonus (Spell Surge, Overload, Opening Volley).
  - **Choices**: the guest's swirl shows at once in its own game and goes to the host (not the host-only round trip of
    Thunderclap), and is not echoed back to it; no protocol bump (29 is still uncommitted); one loop per world, so two
    players spinning at once share it at the last swirl; turn-based spins at twice the speed, as the action does not
    wait for the arms; one swirl per turn-based action; visit seeds pinned only in scenarios.
  - **Tests** (one binary with all of it, 4 at a time): unit 3641/3642, the failure
    `ClassAbilitiesTests` Thunder Bolt's cost text 10 vs 15 (the calibration's data in the tree, not this work).
    `advanced_classes/`, `summoner/`, `rulesets/`, `turn_based/`: 169/173; `maw_party_bars`, `maw_solo_arms_rage`,
    `standard_solo_bars` failed on the calibration's new drain (1.25 a second) before their scenarios were updated
    in the tree and pass alone after it; `rulesets/maw_solo_multishot_carnage_no_flinch` is the known failure. mm6-mm9
    and the root files: 131/134; `implants_hidden_without_hesper` needs its own root without Hesper (by design),
    `mm7/celeste_fall_to_bracada` (1 in 4 alone too, under load: the party lands at z 2593) and
    `mm9/chasm_hidden_shooter_hits_party` (4/4 alone) are timing flakes, not the seed (the same fixed seed passes and
    fails). Co-op 117/117 and 117/117 over `COOP_LINE="40 10 0"`. `mm6/goblins_mixed_close_in` 10/10, all ten runs
    with the same AI decision trace. `mm8_immobile_monsters(_blows)`, `jarl_knockback_indoor/outdoor`,
    `mm9/traininghall_pushers_push`, `coop/net_mm9_traininghall_pushers`, `maw_solo_whirlwind(_turn_based)` pass.
    `coop/net_whirlwind_loop.yml` gained the guest's Whirlwind (18 swirls in each game, 3 loop starts in each, none
    echoed back) and a guest paralysed after two spins (20 swirls in each game, its spins gone, the host's loop
    stopped and started anew by the host's own spin).
  - **Captures looked at**: a turn-based Whirlwind of a MAW solo Chieftain at 1920x1080 (`viewmodel trace on`,
    frames each 0.1 s; private run, not kept): the trace shows the spin clip and 5 more queued at 2x, each started in
    turn (`next twohandwhirlwind at 2x`); the frames show the arms mid-spin and the six spins' damage numbers
    stacked on the monster at once. The view model's trace now prints the queued clips (trace only).
  - **Open points**: the immobile-blows scenario could not be run on a binary from before the change (old binaries
    no longer load the data), so it is not shown to fail without it; two players spinning at once share one loop per
    game; turn-based shows one swirl per action (the arms turn every spin); a guest's swirl reaches the host one line
    delay late, and its loop stops there within one spin interval plus that delay.
- **Phase 7 (2026-12-12): calibration.** Built, uncommitted. No save version: the hit-taken lockout
  (`classResourceHitTakenWait`) is not saved, like the gain limit. The results, method and tables are in
  [RESULTS.md](../maw/solo_sim/advanced_classes/RESULTS.md); its scripts are in `devdocs/maw/solo_sim/advanced_classes/`
  (copies; the shared solo_sim scripts are unchanged).
  - **WoW's rage rules (user)**: both bars gain 6 per second of recovery for the main hand and 3 for the off hand,
    per hand (`per_hand`, `off_hand_share: 0.5`), and 3 per hit taken at most once a second (`hit_taken_interval`,
    `Party::classResourceHitTakenWait`). Nothing comes from a kill. They drain 1.25 a second after 4 s. Kept: 100
    maximum, 20 a second, the Barbarian's ×1.5 below half health, the damage rules, the Arms path.
  - **Tuned into the band**:
    - Cleave (30 + 0.25 s) % → (26 + 0.25 s) %;
    - the Marksman's infusion 25 % → 20 %.
  - **Blasters I-IV are placed**: MAW random drops from treasure level 3 (`random_items_blasters.append.txt`, the
    ruleset's `random_items.txt` append), and every rung is `NoShop`.
  - **The Jarl ruling, all four items**:
    - `maw_skill_speed: {skill: Mace, per_point: [0, 0, 1, 1, 2]}`: the Sword's row, since the Axe's left him late at
      0.97 (MawCombatRules' delay takes the class row in place of MAW's for the skill, paid once);
    - `standard_pair: {weapons: [Mace], share: 0.65}` (0.7 left level 10 at 1.61): `GameMechanics::sharedHandDamage`
      through `ClassWeapons::standardHandShare`;
    - `melee_recovery_divisor: 3` on all three Runes abilities: `classAbilityRecoverySeconds` (ClassAbilityCasts),
      applied in PartySpellSystem's class-ability branch and in Thunder Bolt's throw, from the rules' melee recovery
      and the bar's faster recovery;
    - Thunder Bolt costs 10;
    - Thunderclap took the whole bar from 80 (0.1-0.9 a minute from a full bar), with its order at 80; the last
      calls made it a fixed 40 (below);
    - the lone Thunder Rune: `lone_share` on the struck monster when no other monster is within 512
      (`ClassAbilities::thunderRuneLoneShare`, `strikeClassAbilityFollowUps`), (15 + 0.15 s) %, at most 30 %, then the
      jump's share (below).
  - **The last calls** (the paragraph "Phase 7's last calls" above):
    - Thunderclap `spend: cost`, `cost: 40`, cooldown unchanged; the order `{spell: Thunderclap, bar_at_least: 40,
      distance: [0, 407]}`; spell row 160 "Costs 40 Runic Power";
    - `lone_share: {base: 25, per_point: 0.25, cap: 40}`, the jump's numbers; row 158 states one rule;
    - Standard: `std_table.py` takes the best of five Knight builds (sword, spear or mace with a shield, two swords
      from Sword Master, the two-handed axe at the Barbarian's tiers), the Barbarian's axes matched by tier and a
      continuous clock (the harness copy also prints the profile's melee recovery); the Jarl's share stays 0.65 (no
      cell out);
    - a play_lua `hostiles(radius[, height])` count (`ScenarioRuntimeDriver::countHostilesNear`, sharing
      `killHostilesNear`'s reach) and the HP in `party()`'s line, for the clear-time fights.
  - **Results (MAW, gated medians, after the last calls)**:

    | Build | L50 | L200 | late |
    |---|---|---|---|
    | Barbarian party page | 1.44 | 1.34 | 1.41 |
    | Barbarian solo page | 1.28 | 1.38 | 1.52 |
    | Jarl | 1.25 | 1.16 | 1.19 (before the first ruling 0.97 / 0.82 / 0.68) |
    | Marksman ÷ the Archer line | 1.49 | 1.39 | 1.26 |
    | Blaster ÷ bow | 1.07 | 0.99 | 1.07 |

    All are in the band. Thunderclap comes 1.6 a minute at L200 and 1.0 late (0.2-0.8 on Hard and Hell, accepted);
    the Jarl's single target is 1.21 / 1.01 / 0.94 / 1.03 (context); his party late 1.05, on the limit (was 1.07).
  - **Standard** (÷ the best of five Knight builds, continuous clock), page at levels 10 / 30 / 60: the Jarl 1.41 /
    1.33 / 1.20 (in; his pair share stays 0.65), the Barbarian 1.17 / **1.50** / 1.21 after the Standard Axe caps
    (level 30 was 1.83; still 0.05 over the 1.45 ceiling, the rest is Fury's page gain of 1.53), the Marksman ÷ the
    Archer 1.38 / 1.29 / 1.38.
  - **Standard Axe caps** (the paragraph "Phase 7's Standard rulings"): `rulesets/mmerge/class_skills.txt` in the layer,
    Axe Barbarian E and Warmonger E (Chieftain G from the columns), listed in layer.yml after the MAW patch;
    `LayerDefinition::findTables` reads a `rulesets/<id>/` patch only under that ruleset, and Standard's id is
    "mmerge". MAW's table is unchanged (M/M/G; the MAW promotion test checks it). No class text names these caps (the
    Chieftain's "Grandmaster in ... Axe" holds in both), so no text changed.
  - **Clear time** (headless fights, `clear_fights.py`; Immortal, three held monsters of the level, median of three):
    best existing class ÷ the new one, the Barbarian 0.66 / 1.32 / 0.85 with Axe Master and 1.01 at level 30 after
    the caps, the Jarl **1.36** / 0.90 / 0.91, the Marksman 0.32 / 0.57 / 0.52. A reported sanity check, not a gate
    (the ruling); the Jarl at 10 is accepted. The fights are noisy (the Barbarian's unchanged level 10 gave 31.2 s in
    one batch and 19.0 s in the next).
  - **Texts**:
    - the bar descriptions, the Barbarian's and the Jarl's bar traits;
    - two new Jarl traits: "Two maces deal {standard_pair_share}% of their damage each." (Standard) and "Maces swing
      faster with each point of Mace from Expert, as swords do." (MAW), with the new `{standard_pair_share}`
      placeholder in ClassTraits;
    - spell rows 155, 158, 159 and 160 (158 and 160 rewritten again for the last calls);
    - CLASSES.md: WoW's rules, the Jarl's maces (with the best-Knight numbers), the Runes casts, the lone rune at the
      jump's share, Thunderclap at 40, Cleave 26, infusion 20 and the blaster drops;
    - the languages: extract, update, and Claude drafts (`import machine --label Claude`) of the 11 changed texts in
      cs, de, es, es-419, fr, pl, ru and zh-cn, then of rows 158 and 160 again after the last calls.
  - **Tests**:
    - `ClassResourcesTests`: WoW's gains, the lockout, the drain;
    - `ClassAbilitiesTests`: Cleave 26, Thunder Bolt 10, Thunderclap at 40 spending 40 and leaving the rest, the lone
      share at the jump's numbers, the recovery divisors, cost texts;
    - `ClassWeaponsTests`: a new case for the Standard pair 0.65 and the MAW Sword row, paid once, never a Knight's;
    - `MarksmanDamageTests`: infusion 20, and the blaster drops and `NoShop`;
    - `ClassInfoTests`: the traits;
    - scenarios:
      - `thunder_bolt` (cost 10, and the lone rune: two dealt entries from one blow);
      - `maw_thunder_bolt`, `turn_based_thunder_bolt`;
      - `standard_party_abilities` (bar 5 under the Bolt's 10, "needs 40", 60 left after Thunderclap);
      - `turn_based_abilities` (38 passes Thunderclap over; a full bar keeps 72 after the clap and the rune);
      - `maw_solo_abilities` (60 left after Thunderclap);
      - `standard_party_bars`, `maw_party_bars`, `standard_solo_bars`, `turn_based_bars` (the 1.25 a second drain);
      - `default_orders`.
  - **Test results** (private binary copies, after the Standard Axe caps):
    - unit 3642/3642 (`AdvancedClassesPromotionTests`: Standard's Axe E/E/G and its teachers, MAW's M/M/G);
    - `advanced_classes/` (35) and `rulesets/` (83), four at a time: 117/118, the known
      `rulesets/maw_solo_multishot_carnage_no_flinch`. `standard_party_bars` and `turn_based_bars` give the Standard
      Barbarian Axe Expert (Master is now over his cap). In the run before, `advanced_classes/maw_solo_arms_rage`
      failed once at "classbar atmost 1 30" (Heroic Strike had not landed 0.2 s after `talent use`); it passes 4/4
      run one at a time and in this run; the Heroic Strike blow and the view model it waits for are not this work's.
    - `l10n.py extract` and `update`: no new or changed text from the caps.
  - **Choices**:
    - the gated median as the tuning cell;
    - `archer@resolver` as the Marksman's reference;
    - the bar and cooldowns carried between groups in the model;
    - the lone strike only when the blow leaves the monster alive;
    - Thunder Bolt's recovery also from the divisor;
    - the clear-time fights held and immortal (walking monsters fled or were knocked out of reach, and the Ogre
      Warleader breaks weapons, so the level-30 monster is the Elven Lancer); a Fire Sorcerer stands in for Standard's
      casters, the Cleric is left out (no damage build);
    - "mmerge" and "maw" trait rows for the two new Jarl traits.
  - **Barbarian on two-handed swords (2026-12-12).** The user: "barbarian should be using dual wield 2h swords"; then
    the line starts with a sword, reaches Grandmaster Sword with the Chieftain and never Grandmaster Axe. Uncommitted;
    no save version; any two-handed sword, axe or mace still goes in either hand. Numbers in
    [RESULTS.md](../maw/solo_sim/advanced_classes/RESULTS.md), whose paragraphs "The Barbarian on two-handed swords"
    and "The user's second round" have the rulings.
    - **Data**: `class_skills.columns.txt` Axe M / M / M (was M / M / G); `class_starting_skills.append.txt` Sword
      free and Axe choosable (was Axe free); the Barbarian and Chieftain class texts (two-handed swords, usually
      leather, never a shield; no Axe in the Chieftain's Grandmaster list); `rulesets/mmerge/class_skills.txt` keeps
      only Axe E / E for the Barbarian and the Warmonger.
    - **First rulings** (three deciders each): (1) the Barbarian's MAW reference adds the two-handed-sword Champion
      (`knight_2hs`; unanimous); (2) a MAW Sword row 0/0/1/0/2 (`maw_skill_speed`); (3) Standard's Armsmaster and
      Chain at Expert before the Chieftain; (4) the axes are a comparison, MAW Axe M / M / M and Standard E / E / M.
      (2) and (3) were undone by the user's second round below.
    - **Never a shield; a two-hander to start with (the user, 2026-12-12: "barbarian - cant wield shield, starts with
      a two handed weapon instead")**: `class_weapons.yml` `shield: false` and `starter_weapons: {Sword: 6, Axe: 36}`
      (Iron Two-Handed Sword, Two-Handed Axe), read by `ClassWeapons::starterWeapon`; the creation kit
      (`grantCreatedCharacterStarterItems`: party, MAW and solo creation, both rulesets) takes the line's weapon for the
      skill before `starterItemIdForSkill`, and a hired Barbarian's generated weapon of the skill takes the same hold
      (`MercenaryRecruitmentRuntime::generateAndEquipBySkill`); no Shield skill in the kit. The trait "Never a
      shield." (the Jarl's translations). No save migration: no release carried the class (the layer is uncommitted).
    - **Armsmaster and Leather (the user, 2026-12-12: "barbarian/warmonger should have armsmaster to master then last
      promo gm, same with leather armor. they use generally leather armor.")**: M / M / G in both rulesets (the
      columns); Standard's Armsmaster Expert rows removed; the sims wear leather (`adv_builds.py`, `std_table.py`
      Leather Jerkin, Caravaner's Leather, Alvarian Leather). Standard's Chain Expert rows went too (three deciders,
      unanimous: armour does not move the table, chain and leather read the same), Chain M / M / M.
    - **No MAW sword row (the user, 2026-12-12)**: the Barbarian's `maw_skill_speed` and its trait "Sword points speed
      swords at Expert and Grandmaster, not at Master." removed; his swords take MAW's Sword row 0/0/1/1/2. No gated
      cell is more than 0.15 over a ceiling, so no monotonic row was needed.
    - **Rage from hits taken and Whirlwind**: the amendments to "Bar gain follows WoW's rage" and to the Barbarian's
      solo page above. C++: `ClassResourceDefinition` `perHealthPercentTaken`, `hitTakenCap` (yml
      `per_health_percent_taken`, `hit_taken_cap`; `hit_taken_interval` and `Character::classResourceHitTakenWait`
      gone), `ClassResources::hitTaken(character, damage)` from `Party`'s damage path (real time, turn-based and the
      co-op host alike).
    - **Second rulings** (three deciders, unanimous): hits taken 3 + 1 a per cent, at most 25, both bars; the hitting
      gain stays 6 / 3; MAW L50 accepted over (party 1.53, solo 1.55; within the user's "about 0.1"); Standard level
      30: the table's Warmonger carries two Minotaur Battleswords (the Dragonning Blade, item level 13, outranked every
      level-30 Knight weapon; with it 1.76, 1.86 with the new hit-taken rule); the Chain rows dropped.
    - **MAW** (gated medians, L10 / L50 / L200 / late, best of three Champions): swords party 1.39 / 1.53 / 1.29 /
      1.38, solo 1.32 / 1.55 / 1.41 / 1.38, plain 1.37 / 1.55 / 1.48 / 1.53 (before the second round party 0.76 /
      1.38 / 1.18 / 1.31, solo 1.31 / 1.45 / 1.41 / 1.46); axes (comparison) party 1.10 / 1.41 / 0.96 / 1.21, solo
      1.27 / 1.25 / 1.06 / 1.25. Party of five 0.84 / 0.89 / 0.79 / 0.90 (medians); Cleave 14-24, Frenzy 1.3-3.7,
      Whirlwind 2.9-4.6 a minute at L200 and late. The Jarl 1.18 / 1.25 / 1.29 / 1.39 (his bar fills from hits
      too; Thunderclap 6.1 / 4.1 a minute at L200 / late).
    - **Standard** (÷ the best Knight, levels 10 / 30 / 60): swords 1.42 / 1.41 / 1.26 (before 1.23 / 1.37 / 1.20);
      axes 1.31 / 1.58 / 1.26 (comparison); the Jarl 1.41 / 1.49 / 1.46. Clear time 16.5 / 27.8 / 31.8 s, 1.26 / 0.86
      / 0.80 of the best existing class (level 10 over the best Knight, as the Jarl's 1.36; a sanity check, not a gate).
    - **Ramp** (seconds from an empty bar to the first Cleave / a full bar, one monster): MAW L10 2.8 / 9.5 -> 1.4 /
      7.1, L50 2.2 / 10.3 -> 2.2 / 8.5, L200 2.0 / 11.0 -> 1.8 / 9.9; Standard 10 / 30 / 60 full bar 9.5 / 8.8 / 9.6
      -> 5.5 / 5.4 / 5.8 (`scripts/ramp.py`).
    - **Scripts**: `adv_builds.py` (`barbarian` on swords in leather, `barbarian_axe`, `knight_2hs`), `advfight.py`
      (`BAR_BUILDS`, the hit-taken model, `first_cast`, `full_at`, `RAMP_STOP`, `CLASS_RESOURCES`), `cast_rates.py`,
      `adv_tables.py` (`knights_for`, the axe rows), `std_table.py`, `clear_fights.py`, `clear_summary.py`, new
      `ramp.py`.
    - **Tests**: `AdvancedClassesLayerTests` (starts with Sword, never Grandmaster Axe), `AdvancedClassesPromotionTests`
      (Standard Axe E/E/M, Chain M/M/M, Armsmaster and Leather M/M/G in both rulesets, Grandmaster Axe refused),
      `ClassWeaponsTests` (no shield and the TrollishShield refused for the Chieftain, `starter_weapons`, the kit has
      no Shield and has Sword and Leather, no MAW sword row), `ClassInfoTests` ("Never a shield.", no sword-points
      trait), `ClassResourcesTests` (every hit 3 + 1 a per cent, no gate, the guard, x1.5), `ClassAbilitiesTests`
      (8 spins, Grandmaster 10); scenarios: the Barbarian's starting skill Sword in ten `advanced_classes/` scenarios,
      `maw_solo_whirlwind.yml` (eight spins), `coop/net_whirlwind_loop.yml` (24 swirls, the host's advance 4 s).
    - **Texts**: the two class texts, the trait, Whirlwind's description and mastery rows (8 / 10 spins); Claude
      drafts in all eight languages (`import machine`); the drafts of texts removed again before any commit dropped.
- **Translations (2026-12-12): every new text of the three lines and the Summoner in all eight languages.** Only
  `.po` files and `devdocs/LOCALIZATION.md` changed (no code or data: every text was already extractable).
  - **Before**: after `extract` and `update`, each language lacked 76 engine texts (cs, de, fr, pl; es, es-419 75;
    ru 70; zh-cn 73): 37 advanced-classes and 6 Summoner layer texts (21 and 3 of them fuzzy from the calibration's
    changed numbers and the class texts' corrected caps), the 12 MAW blaster texts, "Your shot: ..." and "Your Beast
    cannot reach it", plus 18 other new engine texts (credits roles, the critical-hit sound setting, the load-failure
    messages, the journal map line, "Warrior Mages'"). Left alone: the 46-47 MM9 shop names of `vendors.txt` (another
    session's MM9 work) and the Xeen/Hesper files the Latin-script languages keep English on purpose.
  - **Work**: Claude drafts (`import machine --label Claude`, one agent per language, es and es-419 together) for all
    of them, and a review of the earlier drafts of this work (367 texts: the layers, the class, ability, bar, pet and
    weapon C++ texts, the Summoner's talents and settings, every engine text new since HEAD): rewritten cs 28, de 18,
    es 16, es-419 12, fr 13, pl 21, ru 33, zh-cn 9, plus older machine drafts that named the solo Arms rage bar with
    the Fury word (cs 3, pl 3) and ru's Onslaught talent (was Неистовство, Fury's word; now Напор). Main term changes
    from phase 6a: es Cleave Tajo and Frenzy Arrebato (as es-419), es/es-419 Precision Puntería; pl Frenzy Rzeź,
    Whirlwind Wir; fr Terrify Effroi; cs Conjurer Zaříkávač, pets "tvor"; de Fiend Höllenwesen; ru Conjurer Колдун,
    Fiend Исчадие, Ward Ally Оберег союзника; zh-cn pets 召唤物, talents 专长 (the translators' word).
  - **Glossary**: the chosen term per language (classes, Fury, Runes, Rage, Runic Power, the six abilities and the
    solo pair, the Marksman's passives, blasters, pets and the Summoner's spells) is in LOCALIZATION.md, section
    Glossary.
  - **Checks**: `l10n.py check` the same 12 pre-existing lines as before (font coverage of combat_numbers and
    menu_language_names, joined MM9/Xeen diagnostic Lua); no placeholder, code or decimal problems; no new zh-cn
    characters. Unit `*ocali*,*anguage*,*ranslat*` 22/22. Game runs in cs, ru and zh-cn (private binary copy,
    `gameplay.language`, a menu input tour, `OPENYAMM_UNTRANSLATED_TEXT_LOG`): the Fury page with Cleave's hover
    and Second Wind's inspect, the Runes page and Thunder Bolt's inspect, the class info view of a Chieftain and an
    Archsummoner, Battle Orders and Quick Reference all show the translations; the log lists no missing text (only
    placeholder-only layout labels).
  - **For review**: pl Frenzy "Rzeź" and Sharpshooter "Snajper" (Sniper is "Strzelec wyborowy"); de Conjurer
    "Herbeirufer" and the human "Blaster - Gewehr"; zh-cn's human "Blaster Rifle" equals "Blaster" (榴弹枪), so the MAW
    rifles use 榴弹步枪; ru and zh-cn "Precision" share a word with a human Accuracy or spell entry; the "Swap" spell
    shares a human verb entry with a settings button in pl and ru.
  - **Last pass** (01:52): `extract` and `update` again: no new or fuzzy text in any language's engine.po.
- **Playtest (solo) (2026-12-12): MAW solo and Standard solo for each line, turn-based in solo and in a party, co-op
  with two real games.** One code fix in the playtest, eight after it, uncommitted. No save version. Folder:
  `level_generation/playtests/advanced_classes_20261212/solo/` (README, CHECKLIST with evidence, half-size captures,
  the tours and party specs).
  - **Played**: MAW solo Chieftain (the Terrify / Second Wind / Whirlwind page, the spin and its loop in first person,
    the Arms talents), Warlord (the whole Runes page as Arms rage, Heroic Strike), and Deadeye (bow and blaster); the
    same three in Standard solo; turn-based in MAW solo and in a Barbarian + Jarl + Marksman party under Standard
    and MAW; co-op with two games on this PC (host Chieftain, guest Warlord, from a copy of `tools/coop_local/run.py`).
    One mortal fight per mode (both won; two lost fights showed death and revival), save and load in the middle of
    fights (including in the middle of a Whirlwind), the HUD at 1920x1080 and 1440x1080 in en, cs and de.
  - **Results**: 58 OK, 1 FIXED, 7 OPEN. All 35 `advanced_classes` scenarios pass; `thunder_bolt` and
    `maw_solo_arms_rage` are flaky (a crit kills the monster one assert expects alive; a monster's hit refills rage
    right after Heroic Strike). The co-op suite passes 117/117.
  - **Fixed**: in a desktop solo turn-based fight the turn plate and its Pass button covered slot 0 of the solo action
    bar. `GameplayScreenRuntime::resolveHudLayoutElement` now places `ObsidianTurnDock` and its children right of
    `SoloActionBar` when the two overlap. It applies to solo only; the touch layout already kept them apart.
  - **Fixed after the playtest** (the seven recommendations, accepted; uncommitted, no save version):
    - Second Wind at full health is refused ("{name} is not hurt"); the battle orders skip it.
    - Under Standard a class ability's missile hit reads "{spell} hits {target} for {damage} points".
    - A class ability its cast would refuse plays no cast gesture (`PartySpellSystem::classAbilityRefusedNow`).
    - A bow-only Marksman's solo bar has the bow's shot on slot 1 and no swap.
    - An Arms talent's refusal names the class's own bar ("needs a full Runic Power").
    - A death empties the class bar and the abilities' effects; the lost fight's wake starts the bars empty.
    - `thunder_bolt` and `maw_solo_arms_rage`: they failed on misses of the hit roll, a paralysing Cyclops and a
      critical kill, not on the cases they test. Sturdier monsters and five presses; each passes 10/10.
    - Thunderclap with no hostile monster in its cone is refused at no cost (no gesture, no cooldown; its order
      waits), as Thunder Bolt is.
    - New texts are drafted in all eight languages. Unit tests are in `ClassAbilitiesTests.cpp` and
      `SoloRunTests.cpp`.
    - Reruns: 117 of the 118 `advanced_classes` and `rulesets` scenarios pass. `maw_solo_abilities` passes 3/3 after
      it got a monster in Thunderclap's cone. `rulesets/maw_solo_multishot_carnage_no_flinch` failed twice in a row:
      a Tree was pushed 240 units, from a cause outside these fixes.
    - Co-op: 116 of 117 pass at once. `net_class_ability_looks` passes 4/4 alone and over a 40 ms line once its
      Thunderclaps have a monster in the cone.
- **Playtest (party) (2026-12-12): the Barbarian, Jarl and Marksman lines with a Knight in a party, real time, under
  Standard and MAW, on MM7 outdoor and a dungeon, MM8 and MM9.** One code fix and three scenario fixes, uncommitted. No
  save version. Folder: `level_generation/playtests/advanced_classes_20261212/party/` (README, CHECKLIST with
  evidence, half-size captures).
  - **Played**: creation through New Game and Choose Class in both rulesets (Elf and Vampire grids too); long immortal
    fights on Emerald Island with every ability from the spellbook page, quick casts, battle orders, refusals,
    portrait popups and quick save/load mid-fight; shorter fights on `7d28`, MM8 `out01` and MM9 `guberland`; one
    mortal fight per ruleset (a level-12 first-step party against Ogre Brawlers, then Troll Warriors); the four MM7
    Light promotions through Frederick Org, Steagal Snick, Leda Rowan and Lawrence Mark; de and cs at 1920x1080 and
    1440x1080.
  - **Results**: about 50 OK, 6 FIXED (three in the second pass below); the one OPEN item was fixed by the solo
    playtest agent. 24 party scenarios pass; unit tests for classes, bars, abilities and
    orders 154/154; no crash or log error in 25 game runs. MAW mercenaries are covered by the unit tests only.
  - **Fixed**: the Battle Orders screen overflowed in de and cs (subtitle under the member tabs, distance chips,
    QUICK KEYS, "4096" over "any", the fallback line under its buttons). `GameplayBattleOrders.cpp` now shrinks a
    label to 75 % before cutting it (`fittingHeight`, `fittedText`) and drops a tick number that would run into
    "any". Scenarios: `maw_marksman_blaster` (a critical shot killed its target; now a Troll Chieftain),
    `standard_party_abilities` and `maw_party_bars` (one round of blows could miss its roll; now three rounds).
  - **Open, with recommendations**: Thunderclap with no monster in reach spends 40 and reads "Cast Thunderclap";
    recommend refusing it as Thunder Bolt does. Fixed by the solo playtest agent: refused at no cost, no gesture,
    the order waits (`thunderclapFindsMonster` in `ClassAbilityCasts`).
  - **Second pass, the accepted recommendations**:
    - The portrait popup's "Active Spells" lists the class abilities running on the member after the spell buffs:
      Cleave's blows ("3 blows"), Whirlwind's spins, Thunder Rune's and Frenzy's seconds in the buffs' duration text
      (`ClassAbilities::runningAbilities`, `GameplayHudOverlaySupport::updateCharacterDetailOverlay`; Terrify runs on
      monsters and is not listed). New plural texts "{count} blow(s)" and "{count} spin(s)", machine drafts in all
      eight languages. Unit test "the portrait popup's running abilities"; captures in English and German.
    - The Fury and Runes medallions keep their painted "FURY" and "RUNES": every school's banner (the twelve
      originals, Arcane, Summoning) is painted English and no language pack replaces one, so these two follow the
      rule. A translated banner would be language-pack art for every school.
    - German skill names: "Wahrnehmung", "Waffenmeister", and three more with a stray space before the hyphen
      ("Dunkelelf-Fertigkeit", "Vampir-Fähigkeiten", "Drachen-Fähigkeiten") in `languages/de/text/engine.po`.

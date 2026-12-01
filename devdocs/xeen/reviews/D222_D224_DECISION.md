# D-222 to D-224: the party's own blasts under MAW, MAW's reset of story-empty dungeons, FD-04's lizard (decider, 2026-11-30)

Brief: [DECIDER_BRIEF_20261130c.md](DECIDER_BRIEF_20261130c.md) (rules and answer shape from
[DECIDER_BRIEF_20261130.md](DECIDER_BRIEF_20261130.md)). Facts: the engine agent's section (xeen-fb8-engine) under
"Results" in [PLAYER_FEEDBACK_20261130.md](PLAYER_FEEDBACK_20261130.md). This answer is read-only. I ran no game: the
code and the engine agent's traces were enough to check every fact the answers rest on (listed under each **Checked**).

---

## D-222: XD-23 p3, "the higher the dungen, the selfharm gets from eg Firball"

**Checked.**
- `IndoorWorldRuntime::castPartySpellProjectile` sets a party missile's `sourceId = casterMemberIndex + 1`
  (`IndoorWorldRuntime.cpp` ~17827; outdoors the same in `OutdoorWorldRuntime.cpp`). Every place that records a hit
  on a party (`recordPartyProjectileImpact`: 4 calls indoors, 4 outdoors) passes `projectile.sourceId`. It does not
  pass `projectile.sourceKind`, and the `CombatEvent` has no field for it.
- `GameplayCombatController.cpp` ~1944: `resolveActor(context, event.sourceId)` →
  `combatActorInfoById(actorId)` reads the id as a map actor index. A solo caster's id is 1, so the hit takes map actor
  1 as its source. The engine agent's trace shows it (`selfharm/logs/maw_xd23.trace.log`: `source_id=1 ... spell_id=6
  ... actor_name="Troll" actor_level=14`).
- Under MAW, `adjustedIncomingDamageForMember` sets `monsterAttack = true` and the actor's `attackerFacts`, so the
  "damage-recompute" stage (`MawCombatRules.cpp` 1231-1285) replaces the Fireball with a level-N monster's Fireball.
  That explains XD-01 4-6, XD-23 18-27 and FD-04 258-370 HP for the same cast.
- The fault is not MAW's alone. On every ruleset the same borrowed actor also gets: `applyMonsterSpecialAttack`
  (actor 1's poison, stoning and the rest, from the party's own Fireball), `applyMonsterHitEffects` (MAW boss
  affixes), `applyPainReflection` (a caster under Pain Reflection hurts actor 1, wherever it stands on the map), and
  the source name for the combat log and death messages. MM6-MM8 have this fault too.
- MAW's own rule (`Maw-Mod-MMMerge` 88a9d7b4, `Scripts/Modules/MawCore/Damage.lua` 1667-1680; our
  `COMBAT_SPEC.md` §7.4; DEVIATIONS 175): a party spell 1-132 that hits a party member deals
  `(add + Σ_{i=1..SpellSkill} R(diceMin, diceMax)) × max(1 − dist(party, missile) / 512, 0)`, using the caster's
  Ascension dice, with no crit and no Intellect. It is then mitigated by `calcMawDamage` at the caster's `LevelBase`,
  and the stage returns before dodge, disease and every monster stage. Party arrows (spell 133) keep the engine's
  value. Our port already computes the caster's dice: `mawCasterSpellDice(rules, caster, spell)` (Ascension, Empower
  Magic, Elementalist stacks).
- The originals (OpenEnroth `DamageCharacterFromMonster`, the "party hits self" branch): the spell's own damage
  (`CalcSpellDamage` at the missile's level and skill), the character's resistance, and the "damaged party" speech.
  No monster is involved and there is no falloff. Our Standard rules already deal that number (96-124 HP on all three
  maps).

**DECISION.** Take (a) and (b) together, in one change. A party's own area spell hurts the party in every world and
on every ruleset, as in MM6-MM8 and MAW. It never takes a monster as its source. Under MAW it follows MAW's own
friendly-fire rule, which has no map term.

1. **Shared, every world, every ruleset: a party's hit is nobody's monster.**
   - `recordPartyProjectileImpact` takes the missile's `sourceKind` (Actor, Event, Party), and `CombatEvent` stores
     it. All eight call sites (indoor `IndoorWorldRuntime.cpp` ~9285, ~9516, ~9550, ~9580; outdoor
     `OutdoorWorldRuntime.cpp` ~16777, ~16992, ~17017, ~17034) pass it, and so does any other site that records a
     party hit from a party-owned object. The engine agent lists them; `recordMonsterBlastImpact` stays Actor.
   - In the party-damage branch of `GameplayCombatController`, `resolveActor` runs only for `SourceKind::Actor`. A
     Party-sourced hit has no `sourceActor`. That means no attack preferences, no monster hit roll or evasion by a
     monster's rules, no cover, no `applyMonsterSpecialAttack`, no `applyMonsterHitEffects` or boss affixes, no Pain
     Reflection and no Mirror Carapace reflection. `CharacterDamageHit.monsterAttack` is false. The hit is still
     recorded for the party that took it (co-op guests too, as the user decided on 2026-11-21: a player's blast
     reaches every party it touches), and it keeps the "damaged party" face and speech.
   - The combat log's Taken line and the death message name the **spell** (for example "Fireball"), the way a trap
     names itself. They never name a monster.
2. **Standard (MMerge) and every non-MAW ruleset: numbers unchanged.** A party blast that reaches the party deals the
   missile's own rolled damage (`projectile.damage`), full inside the blast radius and with no falloff, as today and
   as in MM6-MM8. It goes through the same stages as any non-monster hit (Standard's "resistance-and-armor"). The two
   monster-only stages ("missile-shield", "physical-taken") do not apply, which is what the originals'
   `receiveDamage` does.
3. **MAW: MAW's own friendly-fire rule (this closes DEVIATIONS 175).**
   - At cast time, where the caster is known (the request that spawns the party missile, built on the caster's own
     game, so it crosses the co-op relay with the request), the ruleset fills a small record on the missile:
     `PartyBlastFacts {diceMin, diceMax, add, rolls, casterBaseLevel}`. MAW fills it from
     `mawCasterSpellDice(rules, caster, spell)`, with `rolls` = the spell's skill level at the cast. A damage spell
     that MAW's list does not cover uses the spell table's own dice with no Ascension. Standard fills nothing.
   - When the hit is recorded, the world runtime puts the 3D distance from the party's position (its feet, as MAW's
     `Party.X/Y/Z`) to the blast point on the event. The direct-hit path uses 0.
   - A new MAW stage "party-blast" runs first in `m_damageToCharacter` for a Party-sourced hit that carries the facts.
     It computes `damage = (add + Σ rolls × R(diceMin, diceMax)) × max(1 − distance / 512, 0)`, rolled on `hit.pRng`.
     It then mitigates that once, as the "mitigation" stage mitigates a monster hit (`characterMitigation` →
     `mawMitigatedDamage`, with the map affixes on armour and resistance) with `attackerLevel = casterBaseLevel`, and
     stops the pipeline (`hit.stop`). The trap path, "damage-recompute", "solo-early-cut", disease and boss affixes
     never see this hit. Mana shield and the death thresholds still apply where they already apply to every hit.
   - No map band, banked level, horizontal progression, reset (+20) or difficulty term enters this hit. The same
     Fireball at the same distance costs the same on XD-01, XD-23 and FD-04, and on MM6-MM9 maps too.
   - A party missile with no spell (an arrow's blast) keeps its own damage under Standard mitigation, as MAW keeps the
     engine's value for spell 133.
4. **Not changed:** spells with their own party-damage path (Armageddon), monsters' blasts on the party, and traps.
   The engine agent says which other party-self-damage paths it finds and leaves them as they are.
5. **Tests** (each fails on today's code first):
   - Doctest, shared: "a party's own blast takes no map actor as its source". Map actor 1 is a monster with a 100 %
     special attack, and the caster has Pain Reflection. A Party-sourced blast deals its rolled damage through
     Standard resistance, gives no condition, sends no damage to actor 1, and the log source is the spell's name.
   - Doctest, MAW: "a party's own blast under MAW is the caster's dice, falling off over 512, at the caster's level".
     With a fixed seed, the hit at distance 0, 256 and 600 deals full, half and 0. The result is identical with two
     different map bands, with +40 reset levels and with horizontal progression. A spell missing from MAW's list
     uses its table dice.
   - Scenario `tests/scenarios/xeen/own_blast_every_map_maw.yml`, made from the engine agent's probe (`selfharm/`):
     solo Sekhem level 154, MAW solo, Fireball skill 30 Grandmaster at a target 300 ahead, six casts each on XD-01,
     XD-23 and FD-04. Each cast's HP lost lies inside the formula's bounds for that caster at 300 (the same bounds on
     all three maps, derived in the scenario's comment from `mawCasterSpellDice`). Another six casts on XD-23 with the
     target 450 ahead lose at most 0.13 of the 300-distance maximum. Into `tools/xeen/regressions.sh`.
   - Scenario `tests/scenarios/rulesets/own_blast_standard.yml` on one MM7 map: the same cast under Standard loses
     what it loses today (the engine agent's 96-124 at skill 30, the bounds of the spell's roll after resistance),
     and the member gets no condition. Then run all of `tests/scenarios/rulesets/` and the co-op check
     (`tests/scenarios/coop/run.sh`, with and without `COOP_LINE`), because the spawn request changes.
6. **DEVIATIONS row 175, new text** (`devdocs/maw/DEVIATIONS.md`; the MAW column is unchanged):

   `| 175 | The party's own area spells on the party | A party Fireball or Meteor that catches the party deals the
   caster's ascended dice x max(1 - distance / 512, 0), mitigated at the caster's level (Damage.lua:1607-1621,
   COMBAT_SPEC); another player's blast in multiplayer is zeroed unless Damage.FRIENDLY_FIRE is on | The same since
   2026-11-30 (dice from mawCasterSpellDice, one roll per skill point, carried on the missile with the caster's base
   level). Before, the blast took the map actor whose index matched the caster's slot as its source, so MAW sized it
   by that monster's level (Xeen XD-23 p3: the same Fireball cost 5 HP on XD-01 and 317 on FD-04) and it carried
   that actor's special attack and Pain Reflection; with no actor at that index it was trap damage. In co-op another
   player's blast reaches a party under the same rule | No longer a deviation, except in co-op: the user's rule that a
   player's blast reaches the other players' parties (2026-11-21) | MawCombatRules stage "party-blast",
   PartyBlastFacts; tests/MawAuditCombatSpellTests.cpp, tests/scenarios/xeen/own_blast_every_map_maw.yml |`

   `COMBAT_SPEC.md` §7.4 needs no change. `XEEN_SUPPORT.md` gets one line under combat: the own-blast rule has no
   map term (D-222).

**WHY.**
- The player is right, and the cause is an id mix-up, not a rule anyone wrote. A party's member slot is read as a map
  actor index. Under MAW the hit is then sized by a random monster's level, so it grows with the map, the banked
  levels, the resets and horizontal progression. On every ruleset the party's own Fireball can poison or stone it
  with actor 1's special attack, and Pain Reflection hurts that actor anywhere on the map. Fixing the id is the shared
  fix that AGENTS.md "Architecture" asks for, and it improves MM6-MM8 as well. Their Standard damage numbers do not
  move; only the borrowed conditions, the reflection and the wrong log name go.
- (a) alone is not enough under MAW. With no actor the hit falls to MAW's trap damage at max(banked level, the map's
  mean level), which still grows with the map, and the pin would come back in another form. (b) is MAW's own written
  rule. Our audit already found it (FCOR-2-2), and DEVIATIONS 175 left it out only because the facts did not reach
  the pipeline. Carrying the facts on the missile is the cheapest way to get them there, and it works in co-op
  because the caster's own game fills them.
- (c), sparing the party, goes against MM6-MM8, MAW and the user's co-op ruling that blasts reach parties. (d),
  leaving it and documenting it, documents a fault: a level-154 character losing a third of its HP to its own
  Fireball in FD-04 and nothing in XD-01 follows no rule. MAW's falloff also makes casting at close range a real
  decision again: full damage point-blank, none beyond 512.
- Under MAW, `rolls` comes from the cast, not from the missile's final damage, so crit and Intellect never inflate the
  hit on oneself, as in MAW. Mitigation at the caster's level is MAW's, and for a solo caster it is mitigation at the
  character's own level.

**WHO ACTS.** A1 (the engine agent, the only C++ builder), with MX for the DEVIATIONS and XEEN_SUPPORT lines. Medium:
one new field on the missile, the spawn request and the event, the source-kind guard in the controller, one MAW
stage, two doctests, two scenarios, and a release through `regressions.sh`. About half a day. No map, table or Lua
change. The pin XD-23 p3 resolves with the after-measurements (the three maps' HP lost side by side).

**REVERSIBLE.** Yes: the MAW stage is one function, and the source-kind guard is a plain fault fix. Confidence 85 %.
The 15 % is how the co-op relay carries the new request field. If that turns out larger than expected, the MAW stage
may first ship for the local party and for guests on the host, with the remote caster's facts as an open item in
`MULTIPLAYER_OPEN_ITEMS.md`. The shared fix (1) must not wait for that.

**SUMMARY ROW:** `| D-222 | 2026-11-30 | XD-23 p3: the party's own area spells hurt it more on higher maps under MAW (decider) | A shared id fault: a party blast's source id (member + 1) was read as a map actor, so under MAW the hit took actor 1's level, and on every ruleset it carried that actor's special attack and Pain Reflection. Fix (a)+(b): the hit event carries the missile's source kind; a Party hit has no actor (no preferences, hit roll, cover, special attack, boss affixes, reflection; log names the spell). Standard unchanged (own roll, full in the radius, resistance). MAW: its own rule, caster's dice (mawCasterSpellDice, one roll per skill point) × max(1 − d/512, 0), mitigated at the caster's base level, no map term; facts carried on the missile (co-op too). Doctests (no actor; falloff 0/256/600, the same under any band/reset), scenarios own_blast_every_map_maw (XD-01/XD-23/FD-04 same bounds) and own_blast_standard (MM7) into regressions.sh; coop run.sh; DEVIATIONS 175 closed except co-op. 85 % | A1, MX |`

---

## D-223: XD-23 p2, MAW's reset of a dungeon its story holds empty

**Checked.**
- `MawMonsterRules::mapResetOffer` (`MawMonsterRules.cpp` ~1637) offers a reset only for a `.blv` cleared since its
  refill, outside Road to Insanity and Beyond Madness. It now also refuses it when
  `m_rules.mapLevels().storyEmptied(file)`. `balance.yml` (version 4) names XD-22 (`story_empty: [112082]`, q-c4.done)
  and XD-23 (`[112301]`, q-c15.lair_burnt), and `xeen_balance.py --check` derives the list from the installed maps.
- The offer's text promises "Resetting it brings every monster back {levels} levels stronger". When it is not
  offered, the player is told nothing. The entrance window just has no Reset popup, and the Progress tab
  (`GameplayJournalProgress.cpp` ~947) shows no reset note.
- The story's own words: the burn (`q-c15.yml` hook `lair`) reads "...the trolls that are left will not come back to
  it". Q-C4's peace leaves the clan's survivors standing as peaceful people (D-25). Hostile ninjas brought back by a
  reset would contradict Q-C4 in front of the player.

**DECISION.** Keep the engine agent's rule: MAW offers no reset of a dungeon whose story holds it empty. The player is
now told why, in the two places where a reset is offered or listed.

1. **Behaviour, kept as built.** `story_empty: [quest bits]` in a world's MAW balance file. Once the party has every
   listed bit, no reset is offered (entrance window and Progress tab). Xeen: XD-23 after `q-c15.lair_burnt`, XD-22
   after `q-c4.done`, checked by `xeen_balance.py --check` in `regressions.sh`. Standard: no change (it has no
   resets).
2. **What the player is told (new, MAW only, every world).**
   - New `MonsterRules::mapResetRefusal(mapFileName)` → `std::optional<std::string>`. Standard returns nothing. MAW
     returns the line exactly when every other condition for an offer holds (a `.blv` cleared since its refill, a mode
     with resets) but the map is story-empty. So `mapResetOffer` and `mapResetRefusal` never both return a value.
   - The line, through `Engine::tr`, one whole sentence pair:
     **"No foe will come back here after what happened. This dungeon cannot be reset."**
     It is world-neutral and true for both maps: in the burnt warren nothing comes back, and in the Pagoda no foe
     does, only the clan's people stand there.
   - The **entrance window** (`EventDialogContent.cpp`, the transition branch that asks for `mapResetOffer`): when the
     refusal has a value, it adds that line to `dialog.lines` under "Do you wish to enter ...?". There is no popup and
     no Reset action; OK and Close stay as they are.
   - The **Progress tab**: `RulesetProgressMap` gains `resetRefusal` (filled beside `resetOffer` in
     `MawProgress.cpp`), and the map's note shows it where the offer's note would stand.
3. **Not done:** no reset that brings the monsters back, no studio stage condition ("not after a MAW reset"), no MAW
   map overlay, no rebuilds. A save that already reset XD-23 keeps its banked +20 on that map. It is harmless, because
   nothing there can be fought, so there is no migration.
4. **Tests.**
   - Doctest: "MAW explains why a story-empty dungeon cannot be reset". The line appears for a cleared story-empty
     `.blv`; nothing appears when it is not cleared, when it is not story-empty, under Road to Insanity, or under
     Standard; offer and refusal are never both set.
   - The existing scenario `tests/scenarios/xeen/xd23_no_reset_when_burnt.yml` gains one assert: once the warren is
     burnt and cleared, X5's entrance window to XD-23 holds "This dungeon cannot be reset" and has no Reset action.
5. **DEVIATIONS row 209**: replace its last sentence ("Whether a reset should bring the monsters back there instead is
   an open design question") with: "Kept by Xeen D-223 (2026-11-30): the story's own text says nothing comes back.
   The entrance window and the Progress tab say 'No foe will come back here after what happened. This dungeon cannot
   be reset.'" Add `MonsterRules::mapResetRefusal` to its Spec column. In `XEEN_SUPPORT.md` "Resets", replace "is open
   (...)" with "was settled by D-223: no reset, and the player is told why".

**WHY.**
- Both stories say the place stays empty. The burn's own line says the trolls "will not come back", and Q-C4 ends in
  peace with the clan's people present. A reset that brings them back would read well only in the warren, and only if
  the player ignored the line they had just read. In the Pagoda it would put hostile ninjas among the peaceful
  survivors. Making it work needs a studio stage condition or a MAW overlay plus two rebuilds, which is a lot for two
  maps.
- The player loses nothing that matters: every other dungeon still offers resets. The pin's actual harm ("Cleared
  0 / 0", +20 levels banked for nothing, the offer coming back) is gone.
- The part the engine agent left open is the silence. A player who has used resets elsewhere will look for one here.
  One line where the offer would be, and in the Progress tab, answers that without a popup to dismiss on every
  visit. The line is shared MAW text, so any world whose balance file names `story_empty` maps gets it for nothing.
- The engine agent's data-driven list with a derived check beats a runtime guess (for example "last visit counted 0").
  The party can clear the map and burn it in the same visit, and a later reset would still find nothing; the
  declared bits are known before the refill.

**WHO ACTS.** A1 (one rules function, two UI call sites, a doctest, one scenario assert, through the next release),
MX (DEVIATIONS 209, XEEN_SUPPORT.md), the orchestrator (the new line to the next `tools/l10n.py` extract). Small: a
couple of hours. No map or data change.

**REVERSIBLE.** Yes. The choice is two lines of `balance.yml` plus one shared message; changing to "the reset brings
them back" later is possible (with the stage condition) and loses nothing. Confidence 85 %.

**SUMMARY ROW:** `| D-223 | 2026-11-30 | XD-23 p2: what MAW's dungeon reset does where the story holds the dungeon empty (decider) | Keep it: no reset of a story_empty dungeon (balance.yml: XD-23 after q-c15.lair_burnt, XD-22 after q-c4.done; xeen_balance --check), since the burn says the trolls "will not come back" and Q-C4's peaceful clan stands in the Pagoda. New MAW-only MonsterRules::mapResetRefusal: the entrance window (a line, no popup) and the Progress tab say "No foe will come back here after what happened. This dungeon cannot be reset." Doctest (refusal only where an offer would be, never with it, none under Standard/RTI), assert in xd23_no_reset_when_burnt.yml; DEVIATIONS 209's open sentence replaced; no rebuilds, no migration. 85 % | A1, MX, orchestrator (l10n) |`

---

## D-224: FD-04 p1, "he was exchanged with a lizard"

**Checked.**
- D-57 Q27 (`mockups/act6_a7_decisions.md`): Alister takes the egg, pays, says the source's "...Now I'll just drink
  this egg potion and..." (dark/aazex117), and when the talk closes he is hidden and the lizard is shown (118147, also
  on every load). Q-F1's own header says it: "He takes the egg, pays, drinks it, and is a lizard". The dead
  climbers' notes call him a fraud, which sets up the joke.
- The pin picture (`20261127-235504-xeen_fd04.png`) and the engine agent's capture (`02-lizard-hud.png`) show MM8's
  Thunder Lizard (lane S's `xeen_lizard`, about 50 tall, green with a red frill) hovering "lizard". The player saw
  the swap and took it for a fault.
- The dungeon agent has already built the engine agent's request into FD-04's second rebuild (installed 14:32, baked
  14:33): `evt:alister_gone` ends with `q-f1.alister_changed`, `evt:lizard` (title "Alister") runs `q-f1.lizard`, and
  `playtest_alister.yml` checks both. Text changes need no rebuild. A hover change or a new effect does.
- DD-21's release of Sandro is the precedent for a visible change: `evt.SpawnWorldEffect("mm9:smoke", x, y, z, 1.0)`
  as the figure is hidden (`dd21/dress.py`). `xeen_phase_shift` is Xeen's "swap" sound (`audio/sounds.txt` 189).

**DECISION.** The scene stays as D-57 Q27 has it. Three things tell the player what happened: a puff and a sound at
the moment of the change, a status line, and the lizard named "Alister" with a click line.

1. **Hover name:** **"Alister"**, as built (`evt:lizard` title). This needs no rebuild.
2. **Status line when he changes** (`q-f1.alister_changed`, as A3 wrote it, unchanged):
   **"Alister drinks, shrinks out of his robes, and is a small green lizard."**
3. **Click line on the lizard** (`q-f1.lizard`, as A3 wrote it, unchanged):
   **"It was Alister, until he drank the egg. The lizard flicks its tongue and keeps its opinion to itself."**
4. **New: the change is seen and heard.** In `level_generation/projects/xeen/fd04/gen.py`, `evt:alister_gone` (the
   same-visit timer event only, not `evt:alister_gone_load`) gets two effects before the hook, at the alcove spot
   where he stood (-1040, -768, floor 0):
   `{'lua': 'evt.SpawnWorldEffect("mm9:smoke", -1040, -768, 0, 0.8)'}` and
   `{'lua': 'evt.PlaySoundName("xeen_phase_shift", -1040, -768, 64)'}`.
   `playtest_alister.yml` keeps its two text checks. Rebuild FD-04, install, then run the bake straight after if the
   build asks for it (lighting does not change). Do this at FD-04's next rebuild for any other reason, or on its own
   in this round if the dungeon agent has the map lock free.
5. **Nothing else:** no autonote or journal line (a joke is no task, QUESTS_FORMAT §"A record of something done is no
   journal line"), no message window (D-90: an effect answers on the status line), and no animation or new model.
   Alister's talk keeps the source's unfinished line, because the joke works best when the line breaks off and the
   world finishes it.

**WHY.**
- The pin shows the player understood *that* Alister was replaced but not that it was meant. The old silence made the
  swap look like a missing model or a fallback. A puff at the spot reads as magic, which is the cue a broken asset
  never gives. The status line names the event, and the hover "Alister" keeps saying it on every later visit and
  after a reload, where the status line is long gone.
- A3's two lines are in Xeen's voice (STORY_AND_ATMOSPHERE: short, deadpan, the original's sense of humour), whole
  sentences, and English source text, and they need no rebuild. I found nothing to improve in them; rewording just to
  reword would only churn the translations.
- "Alister" is a better hover than "Alister the lizard" or "lizard". It is the joke in one word, and it is the same
  shape as every NPC's hover name.
- The puff and the sound reuse the DD-21 precedent and existing assets. They cost two lines in a generator that is
  already rebuilt, and no Meshy or ElevenLabs spending.

**WHO ACTS.** A7 (the dungeon agent: two effects in `fd04/gen.py`, rebuild, install, playtest; small). A3: nothing
new; the two lines stand. The orchestrator: q-f1's two lines go to the next `tools/l10n.py` extract (already listed in
the engine agent's REQUESTS). Pin FD-04 p1 resolves with a before/after capture of the change (the puff mid-air and
the status line) and the hover.

**REVERSIBLE.** Yes, all of it is text and two event lines. Confidence 85 %. The open question is whether the timer's
second after the talk closes is soon enough for the player to look at the spot. The puff and the sound are what cover
that.

**SUMMARY ROW:** `| D-224 | 2026-11-30 | FD-04 p1: "he was exchanged with a lizard" (decider) | By design (D-57 Q27), now made legible. Hover "Alister" (built); status line on the change "Alister drinks, shrinks out of his robes, and is a small green lizard."; click "It was Alister, until he drank the egg. The lizard flicks its tongue and keeps its opinion to itself." (A3's text, unchanged). New: evt:alister_gone (same visit only) adds evt.SpawnWorldEffect("mm9:smoke", -1040, -768, 0, 0.8) and evt.PlaySoundName("xeen_phase_shift", -1040, -768, 64) at his spot (DD-21's Sandro precedent); FD-04 rebuild + playtest_alister. No autonote, no window, no new art. 85 % | A7, orchestrator (l10n) |`

---

## Summary rows

| D-222 | 2026-11-30 | XD-23 p3: the party's own area spells hurt it more on higher maps under MAW (decider) | A shared id fault: a party blast's source id (member + 1) was read as a map actor, so under MAW the hit took actor 1's level, and on every ruleset it carried that actor's special attack and Pain Reflection. Fix (a)+(b): the hit event carries the missile's source kind; a Party hit has no actor (no preferences, hit roll, cover, special attack, boss affixes, reflection; log names the spell). Standard unchanged (own roll, full in the radius, resistance). MAW: its own rule, caster's dice (mawCasterSpellDice, one roll per skill point) × max(1 − d/512, 0), mitigated at the caster's base level, no map term; facts carried on the missile (co-op too). Doctests (no actor; falloff 0/256/600, the same under any band/reset), scenarios own_blast_every_map_maw (XD-01/XD-23/FD-04 same bounds) and own_blast_standard (MM7) into regressions.sh; coop run.sh; DEVIATIONS 175 closed except co-op. 85 % | A1, MX |
| D-223 | 2026-11-30 | XD-23 p2: what MAW's dungeon reset does where the story holds the dungeon empty (decider) | Keep it: no reset of a story_empty dungeon (balance.yml: XD-23 after q-c15.lair_burnt, XD-22 after q-c4.done; xeen_balance --check), since the burn says the trolls "will not come back" and Q-C4's peaceful clan stands in the Pagoda. New MAW-only MonsterRules::mapResetRefusal: the entrance window (a line, no popup) and the Progress tab say "No foe will come back here after what happened. This dungeon cannot be reset." Doctest (refusal only where an offer would be, never with it, none under Standard/RTI), assert in xd23_no_reset_when_burnt.yml; DEVIATIONS 209's open sentence replaced; no rebuilds, no migration. 85 % | A1, MX, orchestrator (l10n) |
| D-224 | 2026-11-30 | FD-04 p1: "he was exchanged with a lizard" (decider) | By design (D-57 Q27), now made legible. Hover "Alister" (built); status line on the change "Alister drinks, shrinks out of his robes, and is a small green lizard."; click "It was Alister, until he drank the egg. The lizard flicks its tongue and keeps its opinion to itself." (A3's text, unchanged). New: evt:alister_gone (same visit only) adds evt.SpawnWorldEffect("mm9:smoke", -1040, -768, 0, 0.8) and evt.PlaySoundName("xeen_phase_shift", -1040, -768, 64) at his spot (DD-21's Sandro precedent); FD-04 rebuild + playtest_alister. No autonote, no window, no new art. 85 % | A7, orchestrator (l10n) |

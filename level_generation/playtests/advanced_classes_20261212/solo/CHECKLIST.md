# Advanced classes playtest: solo, turn-based, co-op (2026-12-12)

What the solo playtest agent checked. Status: **OK** (works as the brief and the plan say), **FIXED** (wrong, fixed in
this pass or after it, on the coordinator's acceptance of the recommendations), **OPEN** (a finding left for a
decision). Evidence: `runs/<run>` (the tour and party spec in `runs/`), `shots/<capture>.jpg` (half-size captures),
or a scenario under `tests/scenarios/advanced_classes/` or `tests/scenarios/coop/`.

Classes: **Barb** = Barbarian line (Chieftain), **Jarl** = Jarl line (Warlord), **Mark** = Marksman line (Deadeye).
Modes: **MAW solo**, **Std solo** (Standard ruleset, one character), **TB** (turn-based), **co-op** (two real games).

## Scenarios with the playtest binary

| Item | Status | Evidence |
|---|---|---|
| All 35 `advanced_classes` scenarios | OK, 2 flaky, **FIXED** (7) | 33 passed on the first run; after the fixes 117 of the 118 advanced_classes and rulesets scenarios pass (maw_solo_abilities after it got a monster in Thunderclap's cone: 3/3), and rulesets/maw_solo_multishot_carnage_no_flinch fails twice in a row on a Tree pushed 240 units, a cause outside these fixes; `thunder_bolt` and `maw_solo_arms_rage` 10/10 each |
| Co-op suite (`tests/scenarios/coop/run.sh`), 117 scenarios | OK | 117 pass, 0 failed; after the fixes 116 of 117 pass at once, and net_class_ability_looks passes 4/4 alone and over a 40 ms line once its Thunderclaps have a monster in the cone, (incl. `net_class_ability_looks`, `net_whirlwind_loop`) |
| HUD and solo unit tests (`*solo*`, `*HUD*`, `*Obsidian*`) | OK | 105 cases pass after the fix below |

## MAW solo

| Item | Class | Status | Evidence |
|---|---|---|---|
| Bar in the SP place, its colour, class name on the unit frame | Barb (red rage), Jarl (teal Runic Power) | OK | r01, r04; `shots/maw_barb_hud_rage` |
| Mark: SP bar is the Mana Shield pool (blue, 131) | Mark | OK | r06_bow |
| Solo bar slots: weapon on 1, abilities with cost labels; talents auto-placed after them | Barb, Jarl | OK | r01 (2 Second Wind 30, 3 Terrify 20, 4 Whirlwind 100); r03 (Cleave talent on 5); r17 (Heroic Strike, Demoralizing Shout on 5, 6) |
| Bow-only Marksman: slot 1 empty, the bow on slot 2 | Mark | **FIXED** 4 | r06_bow, r15; `shots/std_marksman_bow` |
| Barbarian page is Terrify, Second Wind, Whirlwind with art | Barb | OK | r02; `shots/maw_barb_fury_page` |
| Jarl keeps its whole page (Thunder Rune, Thunder Bolt, Thunderclap) | Jarl | OK | r04; `shots/maw_jarl_runes_page` |
| Default orders | Barb "Second Wind; Whirlwind; Terrify; melee", Jarl "Thunderclap; Thunder Rune; Thunder Bolt; melee" | OK | r01, r04; `default_orders.yml` |
| Bar fills by the Arms path (melee blows that land; about 50 after three blows) | Barb, Jarl | OK | r01, r10, r17; `maw_solo_arms_rage.yml` |
| Bar drain after combat | Barb | OK | r02 (42 to 40.8 within a second after load, holds then drains) |
| Whirlwind: first-person spin clip and loop, swirl, spins counted, cooldown 60 overlay | Barb | OK | r02, r03; `shots/maw_barb_whirlwind_spin` |
| Another ability while spinning is refused: "Bjorn is spinning" plus the fail sound | Barb | OK | r02; `shots/maw_barb_terrify_refused_spinning` |
| Whirlwind on cooldown: "Whirlwind is ready again in N s" | Barb | OK | r02 |
| Terrify: ring, "Bjorn roars: 3 monsters flee", fear icons, monsters flee, cooldown 28 at Fury 20 | Barb | OK | r02, r12a; `shots/maw_barb_terrify` |
| Terrify with too little rage: no message, falls back to a blow (as SP quick casts do); slot shows the red veil and a red cost | Barb | OK | r01 |
| Second Wind: heals per formula (45 rage gives 86 HP at 638 max), status line, cooldown 24 | Barb | OK | r14b, r16 (MAW's own regeneration adds HP on top, so watch the status line, not the HP delta) |
| Second Wind at full HP spends the whole bar: "0 HP from 100 Rage" | Barb | **FIXED** 1 | r01 |
| Arms talents with Whirlwind: Bloodthirst heals per spin hit, Onslaught stacks, Battle Frenzy | Barb | OK | r03 (252 to 634 HP during spins, 5 Onslaught stacks) |
| Jarl as Arms rage: Heroic Strike on a full bar empties it and strikes; refused when not full | Jarl | OK | r17 |
| Heroic Strike refusal names "rage bar" on a Jarl whose bar reads Runic Power | Jarl | **FIXED** 5 | r17; `shots/maw_jarl_heroic_strike_refused` |
| Thunder Bolt: 10 from the bar, hammer flight, kill at 900 units; no monster in reach: "No monster within reach of Thunder Bolt", no cost | Jarl | OK | r04, r05; `shots/maw_jarl_thunder_bolt` |
| A refused Thunder Bolt still plays the first-person cast gesture | Jarl | **FIXED** 3 | r05 |
| Thunderclap: 40, cone, stun (heads back), "Thunderclap hits for a total of N points!" | Jarl | OK | r04; `shots/maw_jarl_thunderclap` |
| Thunder Rune: 28 at GM, "Thunder Rune burns for 10 s", the blow's lightning | Jarl | OK | r04, r17 |
| Attack key runs the orders (Thunderclap, Thunder Rune cast by orders) | Jarl | OK | r04, r11, r17 |
| Marksman bow and MAW blaster on the Bow skill, infusion text, point-blank shots | Mark | OK | r06_bow, r06_blaster; `shots/maw_marksman_bow`, `shots/maw_marksman_blaster`; `maw_marksman_blaster.yml`, `marksman_point_blank.yml` |
| Save and load mid-fight: bar, Whirlwind time and spins, cooldowns, buffs restored | Barb, Jarl | OK | r02 (quick save/load in combat), r03 (saved mid-spin: 1 spin left, cooldown 57.9 restored), r05 (cooldowns 158/160 restored); `shots/maw_barb_loaded_mid_spin_1440` |
| Honest mortal fight (no immortal, no unlimited mana) | Barb vs 3 Minotaur Warriors | OK | r10 mortal2: Terrify, Whirlwind, 2 of 3 killed, ended at 407/638 HP; `shots/mortal_maw_barb` |
| Death in a mortal fight: death video, revived in town at full HP, no stuck state | Barb vs 3 Devil Captains | OK | r10 mortal |
| The bar survives death and revival (30.5 before, 33.5 after) | Barb | **FIXED** 6 | r10 mortal |

## Standard solo

| Item | Class | Status | Evidence |
|---|---|---|---|
| Bars, slots, default orders: Barb "Second Wind; Frenzy; Cleave; melee", Jarl the whole page | Barb, Jarl | OK | r07_barb, r07_jarl; `standard_solo.yml`, `standard_solo_bars.yml` |
| WoW fill: first blow 18.45 rage (6/s main hand, 3 off hand) | Barb | OK | r07_barb |
| WoW fill for the Jarl: 16.5 on the first landed swing | Jarl | OK | r07_jarl |
| Drain: holds 4 s, then about 1.25/s | Barb | OK | r07_barb (50 to 47.25) |
| Cleave by the orders: "the next 3 blows cleave" | Barb | OK | r07_barb |
| Frenzy by the orders: "Bjorn rages for 11 s", bar as a draining timer, cooldown message correct | Barb | OK | r07_barb, r08; `shots/std_barb_frenzy`; `frenzy_timer.yml` |
| Second Wind: 45 rage heals 67 of 499; "Second Wind needs 30 Rage" when short; cooldown message | Barb | OK | r07_barb, r14a |
| Thunderclap 100 to 60, monsters pushed, cooldown 13-14; Thunder Bolt 10; Thunder Rune 28 | Jarl | OK | r07_jarl |
| Thunderclap and Thunder Bolt hit lines read "Sigrun shoots Mercenary Captain for 69 points" | Jarl | **FIXED** 2 | r07_jarl, r11, r13; `shots/std_jarl_thunderclap_shoots_text` |
| Marksman: no class bar, bow shots with infusion | Mark | OK | r15 |
| Honest mortal fight | Jarl vs 4 Mercenary Captains | OK | r11 mortal2: all 4 killed, ended at 98/443 HP |
| Mortal fight lost | Jarl vs 3 Ether Knights | OK | r11 mortal: died, death video, revived at 257/443, no stuck state |

## Turn-based

| Item | Mode | Status | Evidence |
|---|---|---|---|
| Whirlwind as one action: every spin at once, kills, cooldown counts after the turn | MAW solo | OK | r09; `maw_solo_whirlwind_turn_based.yml` |
| Bars do not drain in TB (60 held), cooldown overlays frozen | MAW solo | OK | r09, r12 |
| Terrify in the Attack phase: 60 to 40, cooldown 28 held, fear icons | MAW solo | OK | r12a; `shots/tb_solo_dock_fixed_terrify` |
| Thunder Bolt and Thunder Rune in TB, rune timer frozen | MAW solo | OK | r05; `turn_based_thunder_bolt.yml` |
| Turn plate and Pass button covered slot 0 of the solo action bar | MAW and Std solo, desktop | **FIXED** | before: `shots/tb_solo_dock_over_bar_before_fix`; after: r12a (1920x1080), r12b (1440x1080); `shots/tb_solo_dock_fixed_1440` |
| Party TB, Standard: Thunderclap, Frenzy and a bow shot as one action each; bars held at 100/60; Frenzy timer and cooldowns frozen | Std party | OK | r13_party_std; `shots/tb_party_std`; `turn_based_abilities.yml`, `turn_based_bars.yml` |
| Party TB, MAW party | MAW party | OK | r13_party_maw (same results, Frenzy 12 s) |
| Party turn plate keeps its place (fix is solo-only) | Std party | OK | r13_party_std |

## HUD and languages (solo)

| Item | Status | Evidence |
|---|---|---|
| Czech HUD at 1440x1080: "Náčelník", "Vztek" bar, Quick Reference orders row | OK | r03; `shots/maw_barb_cs_1440`, `shots/maw_barb_cs_quickref_1440` |
| German at 1920x1080: weapon slot tooltip, Thunderclap slot tooltip (cost, cooldown, mastery rows), Quick Reference ("Runenkraft 0"), Stats ("Runenkraft 0 / 100") | OK | r18; `shots/de_slot_tooltip` |
| Right-click the class in Stats opens the class info (Kriegsherr: traits, the solo-run line) | OK | r18; `shots/de_class_info` |
| No overlap at 1920x1080 and 1440x1080 (after the TB fix) | OK | r03, r12a, r12b |
| No placeholder art, no untranslated text seen in cs or de | OK | r03, r18 |

## Co-op (two real games on this PC, MAW solo: host Barbarian, guest Jarl)

| Item | Status | Evidence |
|---|---|---|
| Two games, one session, the guest joins and is brought to the host | OK | `runs/coop_local` (a copy of `tools/coop_local/run.py` with a private binary and scripted steps) |
| Host Whirlwind: spin, kills, "404" floater, bar 100 to 0 | OK | `shots/coop_host_whirlwind` |
| Host sees the guest's Thunderclap look (yellow glow on Sigrun) | OK | h03 |
| Guest Thunder Bolt: bar 100 to 90, "Sigrun hurls Thunder Bolt"; host sees the hit (206) and the sparks | OK | `shots/coop_guest_bolt`, `shots/coop_host_sees_guest_bolt` |
| Each side's ally portrait ring shows the other's bar (red rage, teal Runic Power) | OK | h03, g01 |
| Battle orders open on both sides with each class's defaults | OK | `shots/coop_guest_orders`, h05 |
| Guest view of the host's spin | OK (scenario) | not in view in the real run (the guest stood ahead of the host); `net_whirlwind_loop.yml` covers it |
| Guest's console cannot teleport ("Only the host's console does that") | OK | by design |

## Promotions in solo

| Item | Status | Evidence |
|---|---|---|
| MAW solo and Standard solo promotions (scenario) | OK | `promotions_maw_solo.yml`, `standard_solo.yml`; real-NPC promotions are the party agent's part |

## Fixed after the playtest (the seven OPEN items, recommendations accepted, and one from the party playtest)

Each fix has a unit test (`tests/ClassAbilitiesTests.cpp`, `tests/SoloRunTests.cpp`) or a scenario assertion. New
player texts go through `Engine::tr()` with named placeholders and have Claude machine drafts in all eight languages
(`machine translation (Claude), review`); `l10n.py check` finds no placeholder problems.

1. **Second Wind at full HP** is refused: "{name} is not hurt", nothing spent, no cooldown.
   `ClassAbilities::healthRefusal`, checked by `PartySpellSystem::castSpell` and by `readinessRefusal`, so the battle
   orders skip it. Tests: the Second Wind subcase and the readiness test case; `maw_solo_abilities.yml` casts it unhurt
   (`expect: refused`, "not hurt").
2. **Standard hit lines** for a class ability's missile read "{spell} hits {target} for {damage} points" (the kill
   line names the ability too): `GameplayCombatController::partyProjectileImpactText` takes the ability name.
   Test: "under Standard a Thunderclap or Thunder Bolt hit names the ability".
3. **No cast gesture for a refused class ability**: `PartySpellSystem::classAbilityRefusedNow` (the bar, the
   cooldown, an unhurt Second Wind, no hostile monster in a Thunder Bolt's reach) makes
   `GameplaySpellActionController::prepareViewModelCast` play nothing. Test: "no gesture for a class ability its cast
   would refuse".
4. **Bow-only Marksman**: `prefillSoloActionBar` puts the melee/bow swap on slot 2 only when a main-hand weapon is
   held as well; with a bow alone the attack on slot 1 is the bow's shot, and the solo bar's icon and tooltip show the
   bow. Melee-holding characters are unchanged. Test: "solo run: a bow with a melee weapon gets the swap on 2".
5. **Heroic Strike's refusal names the class's own bar**: `fullRageRefusal` (game/rules/SoloTalents) gives
   "Heroic Strike needs a full Runic Power" for a Jarl and "... full Rage" for a Barbarian, with the bar's name from
   `class_resources.yml`, and "... full rage bar" for other classes. Test: "an Arms talent's refusal on a short bar".
6. **Class bars empty on death**: a member who dies (health and endurance gone, or the Dead or Eradicated condition)
   loses the bar and the abilities' running effects, and `Party::reviveAndRestoreAll` (the lost fight's wake, also
   after an unconscious wipe) starts the bars empty. Test: "a death empties the class bar".
7. **The two flaky scenarios** failed on the monster or the hit roll, not on what they test:
   - `thunder_bolt.yml`: the blow missed (the hit roll: Standard raises monster armour with the party's level), or a
     Cyclops tried as a sturdier monster paralysed Sigrun. It now uses a Lesser Earth Elemental (400 HP, no special
     attack) and presses five times within the rune's time, and the rune's crack (47208) proves the lightning.
   - `maw_solo_arms_rage.yml`: a critical blow killed the 129 HP captain, so Heroic Strike found nothing in reach and
     the bar only drained. It now uses the same elemental. The bound after the strike is 40 (two seconds of the
     rage limit), still far below the 100 spent.
   - Each passed 10/10.
8. **Thunderclap with no hostile monster in its cone** (from the party playtest) spent its 40 Runic Power and said
   "Cast Thunderclap". It is now refused at no cost, with no cooldown, as Thunder Bolt is: "No monster within reach of
   Thunderclap". `thunderclapFindsMonster` (game/gameplay/ClassAbilityCasts) uses the strike's own cone test, and
   `castSpell`, `classAbilityRefusedNow` (no gesture) and the battle orders' `castableOrderSpell` (the order waits)
   check it. Test: "Thunderclap with no hostile monster in its cone is refused at no cost"; `maw_solo_abilities.yml`
   asserts the refusal, and it and `coop/net_class_ability_looks.yml` now cast Thunderclap with a monster in front.

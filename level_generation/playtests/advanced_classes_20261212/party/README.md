# Advanced classes playtest: party, real time (2026-12-12)

The party half of the advanced classes playtest (the solo, turn-based and co-op half is in `../solo/`). Results per
item are in [CHECKLIST.md](CHECKLIST.md); half-size evidence captures are in `captures/`.

## What was played

A party of Bjorn (Barbarian line), Sigrun (Jarl line), Aela (Marksman line) and Kate (Knight line, the reference),
under Standard (MMMerge) and under MAW:

- **Creation** through the real New Game screens in both rulesets (MM6 start, `--menu`): Choose Class for each of the
  three classes and the Knight, the sheets, Stats with the bar, the class info view for all four, the spellbook pages,
  battle orders and Quick Reference. Races: the class grid for an Elf (13 classes) and a Vampire (its racial class).
- **Long fights, immortal**, on MM7 Emerald Island (`7out01`): every ability from the spellbook page (double click),
  Frenzy and Thunder Bolt as quick casts, battle orders on the attack key, refusals on cooldown and on a short bar,
  portrait popups, quick save and load mid-fight, Quick Reference, the orders screen and rest.
- **Shorter fights** on the MM7 dungeon `7d28`, MM8 `out01` and MM9 `guberland.blv`, in both rulesets: Cleave from the
  book, a fight with orders, save/load mid-fight, Thunderclap from the book, Thunder Bolt as quick cast.
- **One honest mortal fight per ruleset**: a level-12 party at the first promotion step (Warmonger, Thane,
  Sharpshooter, Cavalier, Expert) against 6 Ogre Brawlers and then 4 Troll Warriors, attack key only.
- **Promotions through the real NPCs** in MM7 Harmondale (Standard): Frederick Org (Cavalier), Steagal Snick (Warrior
  Mage), Leda Rowan (Champion) and Lawrence Mark (Master Archer), each through its dialogue topic, checking classes,
  masteries, pages and orders after each step. The quest conditions were set by console (QBits, arena wins, the
  artifact) as in `promotions_mm7_light.yml`.
- **Languages**: German (creation, fights, inspect texts, orders screen, Quick Reference, at 1920x1080 and 1440x1080)
  and Czech (fight, orders screen, Quick Reference). The untranslated-text log of each run was read too.
- **MAW mercenaries**: covered by the unit tests in `tests/AdvancedClassesPromotionTests.cpp` (no tavern run).

## How

- Game runs: `tools/run_game.sh --isolated` through `tools/heavy.sh 6`, minimised, `SDL_AUDIODRIVER=dummy`, from
  private binary copies (`build/game/openyamm_pt_party`, then `openyamm_pt_party2` after the fix), at most two at once.
  Real input through `debug.menu_input_tour_path` tours (key presses, clicks, double clicks on the book, right-holds on
  portraits, `cursor_mode`), engine screenshots, and `debug.console` lines (`classbar show|set|orders`, `hp show`,
  `actor spawn|remaining`, `lua`) logged to `game.log`. Sounds were checked by their play lines in `game.log`.
- Fixtures: saves built by headless scenarios (party, levels, skills, promotions, default orders) for each map.
- Scenarios: 24 party-related scenarios, 23 from `tests/scenarios/advanced_classes/` plus
  `tests/scenarios/mm8_immobile_monsters_blows.yml`, run with the playtest binary: `standard_party`,
  `standard_party_bars`, `standard_party_abilities`, `default_orders`, `frenzy_timer`, `thunder_bolt`,
  `barbarian_two_handers`, `class_weapons_equip`, `jarl_knockback_indoor`, `jarl_knockback_outdoor`,
  `marksman_passives_standard`, `marksman_point_blank`, `maw_party`, `maw_party_bars`, `maw_party_abilities`,
  `maw_thunder_bolt`, `maw_marksman_blaster`, `presentation_sounds_looks`, `promotions_mm7_light`,
  `promotions_mm7_dark`, `promotions_mm8`, `promotions_mm9`, `promotions_maw_party`.
- Tours, fixture scripts and raw captures stayed in the session scratchpad; the captures worth keeping are in
  `captures/`.

## Results

- About 50 checklist items OK across both rulesets, four maps and two languages; no crash, log error or stuck state
  in 25 game runs.
- FIXED: the Battle Orders screen overflowed in German and Czech (`game/ui/GameplayBattleOrders.cpp`: labels now
  shrink, then cut, to their room); three flaky scenarios (`maw_marksman_blaster` killed its target,
  `standard_party_abilities` and `maw_party_bars` depended on one blow round that can miss).
- Second pass (the accepted recommendations): the portrait popup lists the running class abilities (Cleave's blows,
  Whirlwind's spins, Thunder Rune's and Frenzy's seconds); the medallions keep their painted English, as every
  school's banner does; five German skill names lost a stray space ("Wahrnehmung", "Waffenmeister", three racial
  abilities). CHECKLIST FIXED 4-6.
- Thunderclap with no monster in reach is now refused at no cost (fixed by the solo playtest agent). Nothing
  is left open.
- The mortal fights: the first-step party lost to 6 Ogre Brawlers under Standard (killed 4) and beat them under MAW,
  then lost to Troll Warriors. The new classes went down at about the Knight's rate.

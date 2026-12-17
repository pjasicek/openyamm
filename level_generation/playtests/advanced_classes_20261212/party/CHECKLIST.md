# Advanced classes playtest: party, real time (2026-12-12)

What the party playtest agent checked. Status: **OK** (works as the brief and the plan say), **FIXED** (wrong, fixed in
this pass), **OPEN** (a finding left for a decision; the recommendation is under "OPEN items"). Evidence:
`captures/<name>.jpg` (half-size captures in this folder) or a scenario under `tests/scenarios/advanced_classes/`.
Runs are named as in the README (`std_mm7out`, `maw_mm9`, `clap_std`, `promo2`, `mstd`, ...).

Party: Bjorn (Barbarian line), Sigrun (Jarl line), Aela (Marksman line) and Kate (Knight line) as the reference.
**Std** = Standard (MMMerge) ruleset, **MAW** = MAW ruleset. Maps: MM7 Emerald Island `7out01` (outdoor), MM7 dungeon
`7d28`, MM8 `out01` (Dagger Wound), MM9 `guberland.blv`, MM7 Harmondale `7out02` (promotions).

## Scenarios with the playtest binary

| Item | Status | Evidence |
|---|---|---|
| 24 party-related scenarios (list in README) | OK after FIXED 2, 3 | All pass. Before the fixes, `thunder_bolt` failed 1 run in 3, `maw_marksman_blaster` 2 in 6, and `standard_party_abilities` and `maw_party_bars` once each in a 24-scenario batch |
| `maw_marksman_blaster.yml`: a critical rifle shot killed the target, and a dead monster is not counted | FIXED | Target is now a Troll Chieftain (258 HP); passed 13 runs in a row (FIXED 2) |
| `standard_party_abilities.yml`, `maw_party_bars.yml`: one blow round, and a missed roll failed the check | FIXED | Three rounds of blows; 8 of 8 runs each (FIXED 3) |
| Unit tests `*class*,*Class*,*Barbarian*,*Jarl*,*Marksman*,*Fury*,*Rune*,*rage*,*Battle*` | OK | 154 cases, 20068 assertions pass (build 03:41) |

## Creation through the real New Game screens

| Item | Std | MAW | Evidence |
|---|---|---|---|
| The three classes in Choose Class, each with picture, description and traits | OK | OK | `create_std_choose_barbarian`, `_jarl`, `_marksman`; `create_maw_choose_barbarian`, `create_maw_choose_marksman` |
| Mastery table per class across the three steps (Barbarian / Warmonger / Chieftain etc.) | OK | OK | same captures, scrolled variants in the runs |
| Races: Elf offers all 13 classes including the three; a Vampire is its racial class only (as for a Knight) | OK | n/a | `create_std_elf_classes`, `create_std_vampire_classes` |
| Starting skills on the sheet (Barbarian: Sword, Axe, Leather, Fury; picks shown) | OK | OK | `create_std_sheet_barbarian` |
| Starting items: potion bottle, reagent, one item per weapon/armour skill, a ring for Fury/Runes as for any non-magic skill | OK (by code) | OK (by code) | `GameApplication.cpp` `grantCreatedCharacterStarterItems`; not captured in a run |
| The bar in the SP place with its colours (Rage red, Runic Power teal; Marksman SP, under MAW the Mana Shield) | OK | OK | `create_std_stats_rage`; `maw_mm7out_quick_ref` |
| Class info view from Stats (right-click on the class), all four members | OK | OK | `create_std_classinfo_jarl`, `create_maw_classinfo_marksman` |
| Default battle orders at creation (Barbarian "Cleave; melee", Jarl "Thunder Rune; melee", Marksman and Knight "Weapon") | OK | OK | `create_maw_default_orders`; `default_orders.yml` |

## The bar (real time, party)

| Item | Barb | Jarl | Evidence |
|---|---|---|---|
| Fills with blows landed (orders press the attack) and with hits taken | OK | OK | std/maw_mm7out, mm7dun, mm8out, mm9 runs (rage 24-85, Runic Power 10-30 per burst); `standard_party_bars.yml`, `maw_party_bars.yml` |
| WoW rules (6/s main hand, half off hand, 3 per hit taken at most once a second, nothing on kills, drain 1.25/s after 4 s, Barbarian x1.5 below half HP) | OK | OK | `standard_party_bars.yml`, `maw_party_bars.yml` (pass); drain seen in the mortal runs between waves (MAW 32 to 0 within 20 s) |
| Rest empties the bar | OK (MAW) | OK (MAW) | maw_mm7out run; under Std the rest was refused with "hostile enemies near", as it should be |
| Portrait popup shows "Rage 17 / 100", "Runic Power 9 / 100" and the class step ("Bjorn the Chieftain") | OK | OK | `std_mm7out_portrait_popup_barbarian` |
| Portrait popup "Active Spells" lists Cleave's blows, Thunder Rune's time or Frenzy | FIXED | FIXED 4 | before `std_popup_cleave_active_not_listed`, `std_popup_thunder_rune_active_not_listed`; after `fix_popup_en_cleave_blows`, `fix_popup_en_thunder_rune_seconds`, `fix_popup_de_cleave_blows`, `fix_popup_de_thunder_rune_seconds` |
| Frenzy uses the bar as its timer (bar set during Frenzy is overwritten; rage gained in Frenzy is not kept) | OK (by design) | n/a | std_mm7out run; `frenzy_timer.yml` |

## Abilities: Fury (Barbarian line)

| Item | Std | MAW | Evidence |
|---|---|---|---|
| Cleave from the book (double click): 15 Rage, "Bjorn: the next 3 blows cleave", 3 blows, its sound | OK | OK | `std_mm7out_cleave_book` (100 to 85, cleave 3); every short run |
| Second Wind from the book: whole bar, heal 0.3 % max HP per point, status line, its sound | OK | OK | `std_mm7out_second_wind` (207 to 389 HP); MAW 234 to 450 |
| Second Wind below 30 Rage refused: "Second Wind needs 30 Rage" | OK | OK | std/maw_mm7out runs |
| Frenzy from the book: "Bjorn rages for 11 s", glow, cooldown | OK | OK | `maw_frenzy_book`, `maw_mm7out_frenzy_running` |
| Frenzy as quick spell (set from the book), quick cast, refused while on cooldown: "Frenzy is ready again in 7 s" | OK | OK | `std_mm7out_frenzy_refused_cooldown` |
| Battle orders cast Second Wind, Frenzy and Cleave in fights (Second Wind fired in the Std mortal fight below 40 % HP) | OK | OK | mstd run (fury_second_wind_cast played); short runs |
| Promotion steps unlock one ability each (Barbarian: Cleave; Warmonger: + Second Wind; Chieftain: + Frenzy) and the orders follow | OK | OK (scenario) | `promo_mm7_first_step`, `promo_mm7_last_step`; `promotions_maw_party.yml` |

## Abilities: Runes (Jarl line)

| Item | Std | MAW | Evidence |
|---|---|---|---|
| Thunder Rune from the book: 35, "Thunder Rune burns for 10 s", lightning on blows, its sounds | OK | OK | std/maw_mm7out runs (RP -35, timer 8.9 s) |
| Thunder Bolt as quick cast: 10, hammer flight and impact, cooldown "ready again in 4 s", kill line | OK | OK | `std_mm7out_thunder_bolt_flight`, `maw_mm9_thunder_bolt_kill` |
| Thunderclap from the book: 40, cone, several monsters hit, stun icons, cooldown about 13 s | OK | OK | `std_thunderclap_book` (3 trolls hit 13/28/59), `std_mm7dun_thunderclap`, `std_mm9_thunderclap` |
| Thunderclap refused on cooldown: "Thunderclap is ready again in 11 s" | OK | OK | clap_std, clap_maw runs |
| Thunderclap with no monster in reach spends 40 and says "Cast Thunderclap" | FIXED (solo agent) | OPEN 1 | `std_mm8out_thunderclap_no_target` |
| Spellbook cooldown sweep and seconds on the page pictures | OK | OK | `std_book_cooldown_overlay`, `de_1440_runes_page_cooldowns` |
| Battle orders cast Thunderclap, Thunder Rune, Thunder Bolt in order of the list | OK | OK | short runs; `default_orders.yml` |

## Weapons and passives

| Item | Status | Evidence |
|---|---|---|
| Barbarian: two two-handers, 60 % each, slower recovery + 5 % | OK | `barbarian_two_handers.yml` |
| Jarl: a mace in each hand; knockback; never on immobile monsters | OK | `jarl_knockback_indoor.yml`, `jarl_knockback_outdoor.yml`, `mm8_immobile_monsters_blows.yml` |
| Knight-only items refused for the new classes | OK | `class_weapons_equip.yml` |
| Marksman bow passives (Std), point-blank shots | OK | `marksman_passives_standard.yml`, `marksman_point_blank.yml` |
| MAW: the Marksman shoots the Blaster Rifle on Bow; infusion text in fights | OK | `maw_marksman_blaster.yml` (after FIXED 2); "Aela inflicts 25 points killing Ogre Brawler! (infusion: air)" in `mortal_maw_ogres` |

## Maps and modes (party, real time)

| Item | Std | MAW | Evidence |
|---|---|---|---|
| MM7 outdoor (Emerald Island), long fight with every ability, immortal | OK | OK | std_mm7out, maw_mm7out |
| MM7 dungeon `7d28` (Cleave, fight, save/load, Thunderclap, Thunder Bolt) | OK | OK | `std_mm7dun_thunderclap`, `maw_mm7dun_fight` (11 slain under MAW) |
| MM8 outdoor `out01` | OK | OK | std/maw_mm8out runs |
| MM9 `guberland.blv` | OK | OK | `std_mm9_thunderclap` (62/57/53), `maw_mm9_thunder_bolt_kill` |
| Honest mortal fight: L12 first-step party (Warmonger, Thane, Sharpshooter, Cavalier), 6 Ogre Brawlers (L15), then 4 Troll Warriors (L28) | OK | OK | `mortal_std_ogres`: the party fell to the ogres after killing 4 (Aela first, Bjorn last, Second Wind fired once), was revived in town; `mortal_maw_ogres`: all 6 ogres killed at a cost of 15-40 % HP, then the trolls won. The new classes held up like the Knight: no class died markedly sooner, and none was stuck after death |
| Save and load mid-fight: bars, Frenzy time, cooldowns restored | OK | OK | `maw_mm7out_after_quick_load` (Runic Power 77 saved, 74.1 after load and drain); Frenzy timer restored in the mm7dun and mm9 runs; `standard_party_abilities.yml` |

## Promotions through the real NPCs (MM7, Standard)

| Item | Status | Evidence |
|---|---|---|
| Frederick Org (Cavalier quest, Light): Barbarian to Warmonger, Jarl to Thane, Knight to Cavalier; the dialogue text and the topic list | OK | `promo_mm7_frederick`; Quick Ref `promo_mm7_first_step` |
| Steagal Snick (Warrior Mage): Marksman to Sharpshooter | OK | `promo_mm7_first_step` (Sharpshooter); promo2 run |
| Leda Rowan (Champion): Chieftain, Warlord, Knight to Champion | OK | `promo_mm7_last_step` |
| Lawrence Mark (Master Archer, artifact handed in): Deadeye | OK | `promo_mm7_last_step` |
| Orders after each step: "Second Wind; Cleave; melee", "Thunder Rune; Thunder Bolt; melee", then "Second Wind; Frenzy; Cleave; melee", "Thunderclap; Thunder Rune; Thunder Bolt; melee" | OK | promo2 run console |
| Spellbook pages after the steps (Warmonger: Cleave and Second Wind; Warlord: all three) | OK | `promo_mm7_runes_page_warlord` |
| Other worlds and MAW (scenarios) | OK | `promotions_mm7_dark.yml`, `promotions_mm8.yml`, `promotions_mm9.yml`, `promotions_maw_party.yml` |

## MAW mercenaries

| Item | Status | Evidence |
|---|---|---|
| MAW hires the layers' class lines where the continent offers them, as Standard does | OK (unit test) | `tests/AdvancedClassesPromotionTests.cpp` "MAW hires the layers' class lines ..." and 11 more mercenary cases pass; no tavern visit (one recruit per map per month and no console list make a run check impractical) |

## HUD, screens and languages

| Item | Status | Evidence |
|---|---|---|
| Quick Reference at 1920x1080 and 1440x1080: Rage/Runic Power in the SP row, order icons with cooldown numbers | OK | `maw_mm7out_quick_ref`, `de_1440_quick_ref` |
| Fight HUD at 1440x1080 (portrait arcs in bar colours, status lines) | OK | `de_1440_fight_hud` |
| Battle Orders screen, English, 1920x1080 and 1440x1080 | OK | `std_mm7out_battle_orders`, `en_1440_battle_orders_after_fix` |
| Battle Orders screen in German: subtitle under the member tabs, distance chips overflowing, "SCHNELLTASTEN" into the first slot, "4096" over "beliebig", the fallback line under its buttons at 1440 | FIXED | before `de_battle_orders_before_fix`; after `de_1440_battle_orders_after_fix`, `cs_battle_orders_after_fix` (FIXED 1) |
| German: Choose Class, traits, class info, ability inspect texts, status lines, Quick Ref, Kampfbefehle | OK | `de_choose_barbarian`, `de_classinfo_jarl`, `de_inspect_cleave`, `de_inspect_thunder_rune`; untranslated-text logs of the de runs list only placeholders |
| Czech: Battle Orders, status lines ("Hromobití působí celkem 199 zranění!") | OK | `cs_battle_orders_after_fix`; untranslated-text log lists only placeholders |
| German skill names "Wahr nehmung", "Waffen meister" (from the imported GR MMMerge translation, in every class's table) | FIXED | before `de_choose_barbarian` (FIXED 6) |
| School medallion art reads "FURY" / "RUNES" in every language (picture text) | OK | Every school's banner is painted English (vanilla, Arcane, Summoning): `fix_medallions_banners_all_schools`; English `std_mm7out_cleave_book`, German `de_1440_runes_page_cooldowns` (FIXED 5) |
| Logs: no errors, exceptions or stuck states in any of the 25 game runs | OK | `game.log` of every run (one Lua error was the tester's own console typo) |

## FIXED

1. **Battle Orders screen text overflow in longer languages** (`game/ui/GameplayBattleOrders.cpp`). New local helpers
   `fittingHeight()` and `fittedText()` shrink a label down to 75 % of its size before `fitted()` cuts it. Used by
   `drawChip` (distance presets, any ally/own, Weapon/Hold), the subtitle (fitted up to the first member tab), QUICK
   KEYS (up to the first slot), the list hint, the palette header and the fallback row's line (up to its buttons). The
   distance track drops a tick number that would run into a longer "any". English is unchanged where it fit.
   Evidence: de and cs captures at 1440x1080 and 1920x1080 before and after; no automated test (rendering only).
2. **`maw_marksman_blaster.yml` flaked**: the rifle does about 94 a shot and, with a critical, now and then killed the
   129-HP Mercenary Captain, and `actor_count` counts only the living. The target is now a Troll Chieftain (60,
   258 HP): it passed 13 runs in a row. (`thunder_bolt.yml`'s flake had another cause, an attack press that landed
   nothing; the solo agent fixed it with a Lesser Earth Elemental.)
3. **`standard_party_abilities.yml:78` and `maw_party_bars.yml:58` flaked** (each failed once in a batch). An attack
   press at the Mercenary Captain is a plain miss about one time in three: accuracy 900 gives only +30 (the bonus caps
   at 500), and Standard raises the monsters' armour with the party's level (the solo agent's diagnosis with a debug
   build). One round of blows was not enough. Both now swing three rounds; the rune checks after the save were
   loosened to the longer time (`thunder_rune atleast 2`, `cooldown:158 atleast 3`). 8 of 8 runs each.
4. **The portrait popup lists the running class abilities** (was OPEN 2). `ClassAbilities::runningAbilities()`
   (`game/rules/ClassAbilities.h/.cpp`) gives each ability whose effect runs on the member, in the table's order:
   Cleave with its blows left, Whirlwind with its spins left, Thunder Rune and Frenzy with their seconds; Terrify
   runs on monsters and is never one. `GameplayHudOverlaySupport::updateCharacterDetailOverlay` lists them after the
   spell buffs, as buff rows: the page's spell name on the left, on the right "3 blows" / "4 spins" (`trn()`, new
   texts "{count} blow"/"{count} blows" and "{count} spin"/"{count} spins") or the buffs' own duration text
   ("6 Seconds"). `l10n.py extract` and `update`, machine drafts in all eight languages ("machine translation
   (Claude), review"), `check` reports nothing new. Test: unit test "the portrait popup's running abilities"
   (`tests/ClassAbilitiesTests.cpp`); captures in English and German at 1920x1080 ("3 blows" / "3 Schläge",
   "6 Seconds" / "6 Sekunden").
5. **The Fury and Runes medallions** (was OPEN 3): no change. The twelve original school medallions (`refs/` in
   `level_generation/ui/fury_runes_pages_20261211/`), Arcane's and Summoning's all paint the school's English name
   on the banner, and no language pack replaces any of them (only zh-cn's Arcomage `sprites.pcx`). Fury's and
   Runes' banners follow the same rule; a translated banner would be a language-pack image for every school
   (`devdocs/LOCALIZATION.md`, "Text painted into images"), not a change to these two.
6. **German skill names with a stray space** (was OPEN 4): `assets_dev/languages/de/text/engine.po`, the
   `Perception` and `Armsmaster` entries (imported from the GR MMMerge translation, the one text every class's
   skill list uses) now read "Wahrnehmung" and "Waffenmeister". A scan of every skill name in the de catalogue found
   three more of the same kind, a space before the hyphen: "Dunkelelf -Fertigkeit", "Vampir -Fähigkeiten" and
   "Drachen -Fähigkeiten", now "Dunkelelf-Fertigkeit", "Vampir-Fähigkeiten", "Drachen-Fähigkeiten". No data table
   holds a German copy; a later `l10n.py import mmmerge` keeps existing translations.

## OPEN items with recommendations

Items 2-4 were fixed (FIXED 4-6). Item 1 was fixed by the solo playtest agent: Thunderclap with no hostile
monster in its cone is refused at no cost ("No monster within reach of Thunderclap"), with no gesture, and its
battle order waits (`thunderclapFindsMonster()` in `game/gameplay/ClassAbilityCasts.h/.cpp`).

1. **Thunderclap with no monster in reach** spends its 40 Runic Power and reports "Cast Thunderclap", while Thunder
   Bolt is refused with no cost. Recommend the same refusal ("No monster within reach of Thunderclap", no cost), so a
   misplaced quick cast does not waste the bar. If the cast stays allowed, say "Thunderclap hits nothing".
2. (FIXED 4) **The portrait popup's "Active Spells" leaves out class abilities**: with Cleave's 3 blows and Thunder Rune's 7 s
   running it reads "None". Recommend listing them as buffs: "Cleave: 3 blows", "Thunder Rune: 7 s", "Frenzy: 9 s".
3. (FIXED 5, no change needed) **The Fury and Runes medallions** in the spellbook carry English words in the picture. Cosmetic. Recommend a
   picture without text, or the localised school name drawn over it.
4. (FIXED 6) **German skill names with a space** ("Wahr nehmung", "Waffen meister") come from the imported GR MMMerge
   translation (`assets_dev/languages/de/text/engine.po`, the `Perception` and `Armsmaster` entries). Not
   class-specific. Recommend "Wahrnehmung" and "Waffenmeister", checked in the skill columns of the
   creation sheet and the Skills page.

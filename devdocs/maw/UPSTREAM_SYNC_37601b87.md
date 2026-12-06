# MAW upstream sync: 88a9d7b4 → 37601b87

Our MAW ruleset follows MAW `88a9d7b4` (2026-11-26, [UPSTREAM_SYNC_88a9d7b4.md](UPSTREAM_SYNC_88a9d7b4.md)). MAW
`origin/main` is now `37601b87` (2026-12-05): 61 commits, of which about 50 are not bot manifest updates, touching
35 files (+3429/−350 lines). The local MAW clone (`/home/pjasicek/github/Maw-Mod-MMMerge`) has fetched `origin/main`,
but its `main` branch has not been fast-forwarded. MAW paths are relative to `Maw-Mod-MMMerge/Scripts/`, and line
numbers are at `origin/main`. The clone's `main` has since been fast-forwarded to `37601b87`.

**Ported 2026-12-06 (uncommitted).** Every Port row below is done in three waves, except the melee school (M), which
waits by the user's decision, and the coordinator-optional rows noted there. Per-area results, files, tests, moved
expectations and open questions: [parallel/SYNC_37601b87_RESUME.md](parallel/SYNC_37601b87_RESUME.md). In short:

- Wave 1, every mode and Austerity settled rows: B1-B11, K1-K3, I1-I4, I6, I7, O3, F1-F6, C1-C3, C5, C6, E1, E2, P1,
  P2, P4; K4 retired DEVIATIONS 18; the generator produces identical patches at 37601b87.
- Wave 2: A1-A5 (Austerity Ascension formula), C7 (Shaman in Austerity), C8 (old chance-based CC in Austerity, Blind
  treated like Enslave), E4/E5 (repair and identify rolls, **SaveVersion 208**, with the Endless Potion migration).
- Wave 3: S1-S7 (Spellstrike) and P3 (H holds back divisor masteries, saved under 208).
- New DEVIATIONS rows 210 (Carnage target count), 212 (repair/identify scope and seeding), 213-215 (Spellstrike);
  211 is GitHub issue #60's Blind row.
- Tests: `tests/MawSync37601b87*Tests.cpp` (unit and runtime). Scenarios `combat_log`, `maw_dragon_push`,
  `maw_difficulty_change` and `maw_solo_vanguard` changed for MAW's lower monster HP and damage, each with its reason.
- Still to do: the language pass for the new English texts; the user's open decisions in the resume file.

Status 2026-12-05, **paused at the user's request mid-wave 1**. Three agents were porting rows in parallel, following
[parallel/SYNC_37601b87_BRIEF.md](parallel/SYNC_37601b87_BRIEF.md):

- combat and model (`build-maw-a`): B1-B11, K1-K3, I1, I2, O3; it was editing the Carnage target count in the indoor
  world;
- Austerity spells (`build-maw-b`): F, C1-C3, C5;
- economy and items (`build-maw-c`): E1-E3, P1, P2, P4, C6, I3, I4, I6, I7, K4, the generator.

Their edits are unfinished and unverified and may not compile. On resume, review each area's diff first, then
continue. Wave 2 has not started: A, C7, C8, E4, E5, S and P3, per the user decisions below.

Legend as in the previous syncs: **Port** = we must change our code or data to match; **Have** = we already match or
never had the problem; **N/A** = engine or MMExtension plumbing with no equivalent.

Three kinds of upstream work landed:

- Malekitsu's own balance and fix commits (2026-11-28 to 12-05).
- RawSugarX's "aust-*" pull request series (#88–#106, mostly co-authored by Claude), which adds new Austerity systems:
  the Ascension spell formula, Focused Ascension, Spellstrike, the melee school ("Weapon Mastery"), repair and
  identify by skill rolls, shop prices, auto-mastery, a Shaman rebalance and the old chance-based crowd control.
  Several of these were first made global and then limited to Austerity again on 2026-12-05, so this area is still
  changing.
- Fixes for MAW's "Buff Rework off" setting. We always run with the rework on.

## Summary and suggested port order

1. **Every mode, small and settled (S each):**
   - Monster and character hits tables (B5, B6), the model statistic and order (B8, B9) and one golden-file
     regeneration.
   - Spear stack (K1), Pearl drop (I6), Endless Potion pouch (I7), Mass Distortion real level (C2).
   - Fire Spike replaces its oldest (C1), turn-based recovery floor (B11), legendary 29 speed stacks (B2, B3),
     legendary 26 shared crit (B4).
   - Enchant Item and Eye odds (I3, I4), retire DEVIATIONS 18 (K4).
2. **Every mode, medium:**
   - Carnage split by target count (B1, I2): needs the impact count carried into the hit.
   - Monster HP × resistance factor (B7).
   - Sheet power /100 (B10, which reaches Retaliation).
   - Legendary 36 (I1).
   - Revive recovery (K3) and heal pick (K2).
3. **Austerity, settled:**
   - Auto-mastery (P1, P2), no regeneration boosts (P4), Shared Life (C5), bare-handed damage (C6).
   - Mass Distortion rework (C3), shop prices (E1-E3).
   - Focused Ascension (F), Spellstrike (S).
4. **Austerity, needs a decision first:**
   - Shaman (C7, against DEVIATIONS 199) and the old chance-based CC (C8, against DEVIATIONS 188/189).
   - Repair/identify rolls (E4, E5; SaveVersion 208).
   - Ascension formula (A; flipped twice on 12-05).
5. **Wait:** the melee school (M), which was merged and rewritten on 12-05.

The open questions are listed at the end of each section.

**User decisions 2026-12-05:**
- Shaman (C7): follow MAW in Austerity only; DEVIATIONS 199 stays for the other modes.
- Old chance-based CC (C8): port it as MAW does, Austerity only, with no diminishing returns, Stun included.
- Repair and identify rolls (E4, E5): port them, including the save change.
- Second wave: Spellstrike (S, with the H toggle) and the Ascension formula (A). The melee school (M) waits.

**Defaults the coordinator chose:**
- Crafting (I3): MAW's odds only; our per-craft seeded stream stays.
- Carnage (B1): counts targets from our own area-impact list.
- Heal pick (K2): Seraph and legendary 27 only, so DEVIATIONS 137 stays.
- Revive recovery (K3): set where MAW sets it.
- Auto-mastery (P1): every skill, as in MAW.

Not in scope: the unmerged `origin/overlay` branch (52ed666b, a Lua UI overlay with its own fonts and images) and
`origin/revert-86-08-aust-auto-mastery`, which has no commits beyond `main`.

## Malekitsu's balance and fixes (all modes unless stated)

Nothing here needs a SaveVersion. One golden-file regeneration (`harness/mawmon` at `37601b87`) covers B5, B6, B8,
B9 and A5. Update the Python model and `devdocs/maw/data/difficulty.yml` with it.

### Balance and formulas

| # | MAW change | Commit | Action and where |
|---|---|---|---|
| B1 | **Carnage scales with the number of monsters the blast hits.** `carnageTargets` (`Modules/MawCore/Damage.lua:508-532`) counts monsters whose body centre lies within 512 + BodyRadius of the arrow (a sphere). Dying, dead, removed, summoned, invisible, stoned and paralysed monsters don't count; friendly ones do. Mult = **max(0.4, 1/(n × AoeMult))** on the arrow roll (:600), the bow's Fire Aura and enchantment (:1128) and legendary 17 (:1154). `aoe-density` still applies after it, so one target takes full damage and n targets take 1/n each, at least 0.4 × AoeMult | 96daa328 | **Port**: today a flat 0.4 is applied when the shot is resolved (`MawCombatRules.cpp:1996-2027`; legendary 17 at :1048-1051). The count is known only at impact (`GameplayProjectileService::updateProjectileFrame` :2506-2530, `buildProjectileAreaImpact` :1834-1864, plus the direct hit). Carry `n` on `PartyMissileSource` (:3077) and on to `MonsterDamageHit`, and apply it in a stage before `area-density` (:1139-1152). The bow artifact's whole on-hit part is folded into `blastMin/Max` (:2030-2039) and must be split out. Update the Carnage tests in `MawUpstreamSyncTests`/`MawGapTests` |
| B2 | Legendary 29: each hit's stack = 1 × the hit's speed multiplier (melee/blaster: melee mult; arrows: ranged; DK/Assassin spells: melee; other spells: 1.015^Learning), then ×0.5 for a bow arrow or ×0.25 for a Carnage arrow (`Damage.lua:479-497, 676-686`; `Formulas.lua:378-379`) | aecde600 | **Port**: the stored mark (`MawCombatRules.cpp:3651-3659`, now 1.0) and this blow's own +1 in `damage-taken-stacks` (:1122-1126). Reuse legendary 17's speed logic (:1036-1061). The save already stores floats |
| B3 | The monster panel shows legendary 29's stack with one decimal (`zzMaw-Monsters.lua:2147`) | aecde600 | **Port**: `MawMonsterInspect.cpp:196` |
| B4 | Legendary 26: weapon enchantment and aura damage crit **with the hit's own crit** instead of their own roll. This covers melee, bow, DK/Assassin blows and spells (`Damage.lua:589, 832-833, 957-958, 1097-1121`; `zzMaw-Spells.lua:2194-2217`). The sheet keeps the expected crit | aecde600 | **Port**: `enchantCrit` (`MawCombatRules.cpp:1896-1901`; spells :2627-2632) becomes `critDraw < crit.chance ? crit.multiplier : 1`. `classSpellDamage` (:2705-2714) has no legendary 26 yet |
| B5 | Monster health in hits, normal modes: {1,1.5,2,2.5,3,3.5,4,4.5,5} → **{1,1.5,2,2.5,2.7,3,3.2,3.4,3.6}** (`Estimates.lua:746`). Austerity is unchanged | aecde600, 9424fb38 | **Port**: `HitsToKillMonster` (`MawBalanceModel.cpp:328`), `HitsMon` (`mawmodel.py:47`), `monster_hp_hits` in `difficulty.yml`, golden file. DEVIATIONS 1 still holds |
| B6 | Hits to kill a character: {14,10,7,6.5,6,5.5,5,4.5,4} → **{14,10,7,6,5,4.5,4,3.6,3.2}** (`Estimates.lua:503`). Austerity is unchanged | aecde600, 9424fb38 | **Port**: `HitsToKillCharacter` (:326), `HitsChar` (`mawmodel.py:46`), `player_hits_to_die`, golden file |
| B7 | **Monster HP × resistance factor** sqrt((physical taken + mean of the 9 elemental taken)/2), where taken = 1/2^(min(base resistance, 200)/100), from the monster's own row (`Estimates.lua:727-743`). It applies to live HP and to `HPtable`. Kill experience and the panel's experience skip it (`zzzMaw_Experience.lua:193`, `zzMaw-Monsters.lua:2112`) | 3bf04338 | **Port**: multiply in `MawMonsterRules.cpp:634`; divide it back out in `mawMemberKillExperience` (`MawExperienceRules.cpp:195`), as is done for the health affix; `leechBarShare` (`MawCombatRules.cpp:3815`) uses the B row's factor. Not in the golden file |
| B8 | Model statistic: `STAT_SHARE` 0.2 → **1/6**. A new `statEnchantPower(level, caster)` first takes out the skill-enchant share. **Mana gets a flat bonus** of `statEnchantPower(caster) × (1 + min(strength/50, 5))`, and casters read the caster statistic (`Estimates.lua:251-263, 352-355`) | 499a0c56 | **Port**: `EnchantStatShare` (`MawBalanceModel.cpp:86`), a caster variant of `stat()` (:608-630), `health()` :646, `mana()` :663-673, `spellPower()` :863/888; `mawmodel.py:190, 194, 261`; golden file |
| B9 | Model power: the speed/recovery/Armsmaster/Haste factor now multiplies **after** the enchantment and aura additions (`Estimates.lua:633-639`) | 499a0c56 | **Port**: move `MawBalanceModel.cpp:833-838` below :848-851; `mawmodel.py:230`; golden file |
| B10 | Stats page powers: the per-second divisor `delay/60` → **`delay/100`** (all three powers ×0.6). `damageMultiplier` scales only the weapon average. A Master+ bow's ×2 arrows also doubles enchantment, aura and artifact (`zzMaw-Stats.lua:1225, 1246, 1297`) | 499a0c56 | **Port**: `blowPower` (`MawCombatRules.cpp:2118-2124`), ranged `extra` × arrows (:2155-2160), spell :2220, heal :2258, and `powerAndVitality` :503. The last feeds Retaliation (:2882-2885, popup :4536), whose power term drops about 12 %. DEVIATIONS 22 stays. Sheet rows in `MawSpecExampleTests` / COMBAT_SPEC §11.1. Aura pacing is Have |
| B11 | Turn-based: the attack-recovery floor is 1 tick (`Game.MinMeleeRecoveryTime = 1`, `Fixes.lua:35`) | c4ca0825 | **Port**: `MinimumPlayerRecoveryTicks = 30` (`TurnBasedCombatRuntime.cpp:32, 796`) becomes a `CombatRules` hook (Standard 30, MAW 1) |
| B12 | Turn-based: an out-of-turn action is refused; the walk limit ends movement (`Fixes.lua:131-143`, `zzMaw-Monsters.lua:3752`) | c4ca0825, f58db4a4 | **Have**: `TurnBasedCombatRuntime.cpp:781-789`, `turnBasedWalkLimit` (`MawCombatRules.cpp:3501-3511`) |

### Items

| # | MAW change | Commit | Action and where |
|---|---|---|---|
| I1 | **New legendary 36** "Your weapon enchants deal physical damage instead" (rollable; 25 → 26 legendaries). Melee and bow aura and enchantment are resisted as **physical** and leech treats them as physical. Spells and artifact on-hit effects are unaffected (`zzMaw-Items.lua:1657`, `Damage.lua:1091-1139, 1376`) | aecde600 | **Port**: `MawLegendaryAffixCount` 25 → 26 (`MawItemData.h:104`); its text in `devdocs/maw/data/legendary_affixes.yml` → regenerate `items.yml` (`harness/itemsdata/artifacts/gen.py`). `weaponElements` in the resist stage (`MawCombatRules.cpp:987-995`) use physical resistance for a wearer, and `applyLeech` sets `elementalShare` 0 for one (:3891). Missiles are already physical (DEVIATIONS 46). Localization |
| I2 | Carnage text: "Explosive Impact! (full damage to a single target, split among more targets, at least X% each)", X = 40 × AoeMult (`zzMaw-Items.lua:1893`) | 96daa328 | **Port**: `MawItemRules.cpp:2279-2289`; localization |
| I3 | Enchant Item potion: the type is **uniform over all 18 (rings 24) types**, so skills go from 10 % to 44 % (33 % on rings). The pick is the same for every item on a game day (`CraftingDay`); `vars.enchantSeedList` is gone (`zzMaw-Items.lua:893-940`, `zzMAWPotions.lua:59`) | 8fb39f7e | **Port the odds**: `addFirstEnchant` (`MawCraftingRules.cpp:1179-1186`). The pick by game day is open question 1 (DEVIATIONS 35) |
| I4 | Eye of Void: the special is **uniform** over the strongest-pool specials allowed in the slot, no longer weighted by ChanceForSlot (`zzMaw-Items.lua:928`, `zzAlchemy.lua:811`) | 8fb39f7e | **Port**: the non-choice branch of `addSpecial` (`MawCraftingRules.cpp:779-784`) |
| I5 | Hourglass: same distribution, new seed (`zzMaw-Items.lua:897-899`) | 8fb39f7e | **Have**: `addSecondEnchant` (:823-828); the seed is our own stream (DEVIATIONS 35) |
| I6 | Pearl of Purity (1066) drop chance 0.0002 → **0.0003** (`zzAlchemy.lua:1092`) | 499a0c56 | **Port**: `engine/rulesets/maw/data/crafting.yml:31`, `devdocs/maw/data/crafting_items.yml:386` |
| I7 | Endless Potion (1069) is no longer a crafting material (`zzzMaw_CraftingBag.lua:2`) and sorts with alchemy | 565d8ea9, f95f62a7 | **Port**: `MawItemRules::pouch` (`MawItemRules.cpp:3338-3343`) moves 1069 to `ItemPouch::Alchemy`. Gathering is Have (:3321-3326) |
| I8 | Sorter: crafting items in their own list; same combined order | f95f62a7 | **Have** (`orderIndex`); bag routing N/A as in the previous sync's row 28 |

### Classes

| # | MAW change | Commit | Action and where |
|---|---|---|---|
| K1 | Grandmaster Spear stack per blow (2 + 0.02 s) → **(3 + 0.03 s)** × melee speed, ×1.5 with a halberd (`Damage.lua:662`, `SkillTooltip.lua:264`) | b26356ee | **Port**: `mawSpearStackPercent` (`MawCombatRules.cpp:1790`), comments at :324 and `MawCombatRules.h:327`, fallback `MawSkillRules.cpp:614` |
| K2 | Heal target pick (`pickLowestPartyMember`, `zzClasses.lua:235-242`): when someone is at ≤ 0 HP, pick the living member at ≤ 0 HP with the **highest** HP, the one closest to waking. Used by the Seraph on-hit heal, legendary 27's overheal and auto-target heals | 4a941c94 | **Port**: Seraph (`MawCombatRules.cpp:4099-4116`) and legendary 27 (:3963-3980) through one helper. Auto-target heals are our own rule (DEVIATIONS 137); see open question 3 |
| K3 | **Recovery after a revive** (`MawReviveRecovery`, `zzMaw-Spells.lua:110-125`): when a heal clears the worst condition, recovery becomes Unconscious **60**, Dead **120** or Eradicated **180** ticks, never shorter than it already is. This applies to every waking heal, HP potions, Resurrection and the auto-heal revive | 4a941c94 | **Port**: a new rules hook (Standard: none) from `Party::healMember` when Unconscious is lifted (`Party.cpp:9299-9324`) and `Party::reviveMember` (:9365). Ticks to seconds as at `MawCombatRules.cpp:1824` |
| K4 | Teacher price after a respec: a remembered mastery counts when `old ≥ taught` (`zzMAW-Skills.lua:1904`) | 86eaeefd | **Have**: `masteryTeacherCost` (`MawSkillRules.cpp:1721-1726`). **DEVIATIONS 18 is no longer a deviation**; retire it |

### Other

| # | MAW change | Commit | Action and where |
|---|---|---|---|
| O1 | Paper doll: no two-handed grip beside an off-hand item | 822f7a1a | **Have**: `GameplayPartyOverlayRenderer.cpp:9612-9618` |
| O2 | NPCs 1059 (Ral) and 1069 (George Almond) become joinable | fa56ad63 | **Have**: `engine/data_tables/npc.txt` already has Join = 1 |
| O3 | The total-damage message counts distinct monsters and covers Carnage (`Damage.lua:1479, 1560-1593`) | 822f7a1a, 96daa328 | **Port (optional UI)**: `partyHitStatusText` (`MawCombatRules.cpp:4550`) |
| O4 | Crash and plumbing fixes (`ask` order, PickObject stack, `t.ItemAddOn`, pipeline trace, `backpackItemCap`) | 822f7a1a, 96daa328, bdeb18f8, 94718af0, f748dd6e | **N/A**: MMExtension plumbing and debug tooling |
| O5 | Multibag: a named crafting player and alchemy player take those items when sorting (`vars.craftingPlayer`) | f748dd6e | **N/A**: our own inventory (DEVIATIONS 131, 139) |

**DEVIATIONS:** none of the rows we keep is contradicted. Retire 18 (K4). Row 35's MAW column is out of date: MAW now
picks by game day. Row 22 survives, though B10 reaches Retaliation.

### Open questions

1. Enchant Item and Eye of Void picks by game day (I3): MAW gives every item the same pick on a given day. Port only
   the new odds and keep our per-craft seeded stream (DEVIATIONS 35)? The recommendation is the odds only.
2. Carnage target count (B1): MAW's filter (friendlies count, stoned and paralysed don't, a sphere of 512 + radius) or
   our area-impact list as it is?
3. Heal pick (K2): should our quick-cast "endangered" branch (`PartySpellSystem.cpp:3744`) choose the member closest
   to waking, as MAW does?
4. Revive recovery (K3): should revives from scrolls, wells and map events set it too? MAW sets it only on heals,
   potions and Resurrection.
5. Predating this sync: the sheet's `weaponExtra` (`MawCombatRules.cpp:2125-2147`) leaves out legendary 26's
   expected-crit factor.

## Austerity economy, progression and class changes

Four commits from 2026-12-05 (744c34db Shared Life, ade59c61 Shaman, da0d7bc0 old CC, c63f2610 Ascension) limit those
behaviours to **Austerity**, and every other mode is back at 88a9d7b4. The current save version is 207
(`SaveGame.cpp:30`), so the next free one is **208**. Effort per row: S/M/L. Paths below are relative to the repo root.

### Economy

| # | MAW change (net) | Commit | Action and where |
|---|---|---|---|
| E1 | **Shop identify and repair prices** (Austerity; shop types 1-4: weapon, armour, magic, alchemist). Each costs `max(1, floor(totalLevel^1.75 × cost + 0.5))`, with cost = the party's best `(1 − {0.2,0.3,0.4,0.5}[mastery]) × 0.99^merchantSkill` (skill with items, mastery capped at 4, no Glamour). This is a flat price whatever the item's value (`General/zzzzzzMaw_ShopPrices.lua:56-80, 138-148`) | b136fbaa | **Port (M, with E2)**: a new `ItemRules` hook such as `shopServicePrice(party, house, identify) -> optional<int>`, read before `PriceCalculator::itemIdentificationPrice`/`itemRepairPrice` (`game/gameplay/HouseServiceRuntime.cpp:1384, 1417, 2430, 2555`). MAW side in `MawItemRules`, using the Merchant skill only, not `merchantValue`, which adds Glamour. Note in DEVIATIONS 45 that Austerity ignores Glamour here |
| E2 | **Sell price** (Austerity): `value/(houseMult+2)` × the party's best `{1.15,1.5,2,2.5}[mastery] × 1.01^skill`, never more than the item's value (`ShopPrices.lua:58-66, 92-95`) | b136fbaa | **Port**: the same hook family around `PriceCalculator::itemSellingPrice` (`HouseServiceRuntime.cpp:1325, 1597`); keep `resaleCapPercent` |
| E3 | Buying, training, travel and inns keep the Merchant discount, capped at 100 %. Doom's identify/repair multipliers and the "Merchant &gt;15 sets multiplier 1" fix skip Austerity | b136fbaa | **Have**: `MawItemRules::merchantValue` caps at 100 (`MawItemRules.cpp:2790-2802`). The skips are N/A (Doom and Austerity never combine; DEVIATIONS 45) |
| E4 | **Repair and identify by skill rolls** (Austerity), on every 5-minute regeneration tick, over the items of living characters, worn items included. Every member who is up and has the skill rolls `2·ES/(2·ES + L)` (ES = skill × mastery with items); one success is enough. Each failure multiplies `L` by 1.25 for repair and by 2 for identify; after 7 failed repairs or 3 failed identifies only a shop can do it. A repair resets the repair count. `L` = drop level, else power × 5, else total level; an artifact uses the total level, ×100 for identify. An identify hireling (profession 4) identifies everything. Texts: "Repaired X", "Identified X", "X can't be repaired/identified by your party: take it to a shop". MAW's auto-repair is off in Austerity (`General/zzzzzzMaw_RepairIdentify.lua:44-225`, `zzMAW-Skills.lua:1358`) | 0a757246 | **Port (L, with E5)**: an Austerity branch in the regeneration tick of `MawCombatRules::updateArtifacts` (`MawCombatRules.cpp:3145-3200`). Our tick runs once however many ticks passed, so the rolls need the elapsed tick count. Use a seeded ruleset stream. Two new `ItemRulesetFields` (`game/items/ItemRulesetFields.h`: failedRepairs 0-7, failedIdentifies 0-3) written in `SaveGame.cpp:1100/1391`: **SaveVersion 208**. `autoRepairs` (`MawCombatRules.cpp:3519`) returns false in Austerity. Clear the counters on a Pandora's Cube refine. New tr() texts |
| E5 | **No click identify or repair in the bags** (Austerity). An unidentified item in an open chest or on the ground gets **one** identify try ("Couldn't identify X: take it or leave it"); an artifact gets a session-only flag. Shops still do both (`RepairIdentify.lua:229-301`) | 0a757246, 73546d53 | **Port**: an `ItemRules` hook asked by `Party::canIdentifyItem`/`canRepairItem` (`game/party/Party.cpp:7437-7460`, callers :7524, 7620, 7848, 7944); the chest path is in `GameplayItemService.cpp:92-130`. Check whether we have right-click identify on ground items at all |
| E6 | Auto-repair: a downed member is no longer the repairer (all modes; `zzMAW-Skills.lua:1366-1371`) | 6c404db6 | **Have**: `autoRepairLevel` already skips downed members (`MawCombatRules.cpp:264-279`) |

### Progression

| # | MAW change | Commit | Action and where |
|---|---|---|---|
| P1 | **Auto-mastery** (Austerity): a raise past 3/6/9 at the current mastery (Novice reaching 4 → Expert, Expert reaching 7 → Master, Master reaching 10 → GM) gives the next mastery the class allows, free, one step per raise, for every skill (`zzMAW-Skills.lua:23-48`). a62c20cf was reverted by 3b7ef3b8; fc6125c9 is the net code | fc6125c9 | **Port (S)**: `MawSkillRules::afterSkillRaised` (`MawSkillRules.cpp:274-288`) with the cap from `masteryCap`; the status text "{mastery} {skill} learned" already exists |
| P2 | Austerity no longer restores masteries remembered from a skill reset (`zzMAW-Skills.lua:295`) | fc6125c9 | **Port**: skip `restoreRememberedMastery` in Austerity (`MawSkillRules.cpp:286`) |
| P3 | The H key holds back divisor masteries (see Spellstrike S7) | fc6125c9 | **Port with Spellstrike (S)**: a `CharacterRulesetState` bool, a SaveVersion, a key and a text |
| P4 | **No regeneration boosts** (Austerity): no HP/SP ×2 after waiting, no ×4 out of combat, and the same for the dragons' SP refill (`zzMAW-Skills.lua:1447-1450, 1489-1492, 1516-1520`) | 24fb6175 | **Port (S)**: `mawRegenerationMultiplier` (`MawSkillFormulas.cpp:282-285`) returns 1 in Austerity, through its callers `MawSkillRules.cpp:1601, 1603` and `MawClassRules.cpp:570` |

### Classes and spells

| # | MAW change | Commit | Action and where |
|---|---|---|---|
| C1 | **Fire Spike** (all modes): at the per-caster limit (3/5/7/9), a cast removes the caster's oldest spike instead of failing, and only when the cast goes through (`General/zzzzzzMaw_SpellTweaks.lua`) | b5ddffc0 | **Port (S)**: `buildFireSpikeTrapSpawn` (`game/gameplay/GameplayProjectileService.cpp:2720-2745`) refuses at the limit. Add a `SpellRules` switch (Standard refuses) that returns the trap ids to remove, and have both worlds drop them before spawning (`OutdoorWorldRuntime.cpp:6454-6476`, `IndoorWorldRuntime.cpp:~18780-18800`) |
| C2 | **Mass Distortion uses the real monster level** (all modes) for the boss term `2(1+L/80)` and the `max(1,(L/250)^2)` bonus, with no 255 cap (`Modules/MawCore/Damage.lua:405-427`) | f500e556 | **Port (S)**: `massDistortionScale` (`MawCombatRules.cpp:196-224`) uses `min(level,255)` for both terms |
| C3 | **Mass Distortion rework** (Austerity). Damage `currentHP × (0.02 + 0.02 × Earth)`. Divisor = bolster tier × `2(1+L/80)` on bosses at every difficulty × 4, with no level bonus, capped at 0.9 × current HP. Recovery uses `LevelBase/7 + 4` instead of Ascension. GM cost `clamp(ceil(trainedEarth^2.1/15 × personality), 1, 65000)`. Own tooltip (`zzMaw-Spells.lua:2122-2128, 2609-2613, 2648`; `Damage.lua:418-425`; `zzMaw-Stats.lua:190-192`) | 22d14b9a | **Port (M)**: `spellDamageOnTarget` (`MawCombatRules.cpp:2465-2469`), an Austerity branch in `massDistortionScale`, the cost (`MawSpellRules.cpp:621-625`), recovery (`baseRecoveryTicks`, `:704-706`), and the tooltip (`:346-349`) plus an Austerity text variant. `texts.yml` has no mode key yet |
| C4 | Paralyze quick-casts without aiming, like Berserk and Enslave | 02d2c82f | **Have**: `MawSpellRules::quickCastSpreadsDebuff` (`MawSpellRules.cpp:1864`); DEVIATIONS 155 |
| C5 | **Shared Life** (Austerity): Base + Scaling × **full** Spirit, with Scaling 14/18 at Master/GM and no 3/4-per-point cut; scrolls too. Other modes keep the old amount (`zzMaw-Spells.lua:879-925, 2676-2690`) | 7f19b3d5, 744c34db | **Port (S)**: `MawSpellRules::healAmount` (`MawSpellRules.cpp:764-778`) and its tooltip values (`:351-364`); per-point rows at `MawSpellFormulas.cpp:161, 169` |
| C6 | **Bare-handed damage** (Austerity, any class except dragons): with both hands empty and trained Unarmed &gt; 0, melee min/max ×(1 + **0.05** × trained Unarmed). 2dd1bab2 raised it from 0.04, though the file header still says 4 %. Unarmed tooltip line (`General/zzzzzzMaw_Unarmed.lua`) | 7b6342e4, 2dd1bab2 | **Port (S)**: `MawCharacterSheet.cpp:372-375` when `emptyHands`, using the **trained** level (not `skillOf`); the tooltip line in `MawSkillRules`/`texts.yml` |
| C7 | **Shaman balance** (Austerity; ade59c61 reverted it elsewhere). R = 0.81 × estimateSkill(LevelBase). **Fire**: weapon roll × 0.15 × (Fire/R)², as fire damage. **Earth**: no flat; melee ×(1 + 0.15 × (Earth/R)²). **Water**: flat cut `round(monsterDamage(T+1) × avgTaken × 0.25 × (Water/R)²)`, never below 25 % of the hit. **Damage spells**: no Ascension (Learning from items only); cost = table × (1 + schoolSum/200)² × personality. **Heals**: cost ×(1 + sum/400), Power Cure excepted. **HP per level −1** and **Dagger capped at Expert** for the line. Austerity texts (`Formulas.lua:396-421`, `Damage.lua:1173-1185`, `zzMaw-Items.lua:2938, 3377-3392`, `zzMaw-Stats.lua:750-770`, `zzMaw-Spells.lua:2595-2597, 2749, 2976`, `zzClasses.lua:76-100`) | 40fd209a, ade59c61 | **Port (M)**, Austerity only, with no generator rerun because the data tables went back. Fire at `MawCombatRules.cpp:1916-1928`. Earth in `mawClassMeleeFlatDamage`/`mawClassMeleeMultiplier` (`MawClassRules.cpp:772-810`). Water in `mawClassDefense` (:844-858). Spells in `mawAscension` (:958-972) and the `MawSpellRules` costs (~:640-647). HP in `healthPerLevel` (:187-190). Dagger in `MawSkillRules::masteryCap`/`promotedMasteryCap` (:1658-1695). **Conflicts with DEVIATIONS 199** |
| C8 | **Old chance-based CC** (Austerity): MAW's crowd control as of a08f29f1 (2025-11-15) instead of the February 2026 rework (602412ee). Details below | da0d7bc0 | **Port (L)**, see below |

**C8 in detail.** What MAW does (`zzMaw-Spells.lua:1442-1474, 1515-1535, 1741-1746, 1879-1897, 2481-2500,
2522-2540`, `Damage.lua:364-372`, `zzMaw-Stats.lua:216`):

- **Chance:**
  - Resistance = own + `max(round((min(L,255) − tableLevel)/2), 0)`, capped at that bonus + 200.
  - `newLevel = max(round(((L/4 + res + 30)/(1 + skill × ChanceMult) − 30) × 4), 0)`, doubled on bosses.
  - `hit = 30/(30 + newLevel/4)`, with a 15 % floor except for Stun. Unstoppable bosses are immune.
  - ChanceMult: Stun .01, Slow .03, Charm .05, Berserk .04, Mass Fear .1, Fear .005, Enslave .07, Paralyze .04,
    Shrinking Ray .01, Dark Grasp .07, Turn Undead .005, Control Undead .07.
- **Duration** in flat game minutes: Slow 6, Charm 7, Dark Elf Charm 12, Berserk 3, Mass Fear 5, Fear 3, Enslave 4,
  Paralyze 4, Shrinking Ray 4, Dark Grasp 6, Turn Undead 5, Control Undead 4. No mastery, Ascension, resistance,
  solo ×2 or diminishing returns, Stun included. Stun changes only its chance.
- **Mana:** `round((BaseCost + LevelBase/ScalingCost/3) × (1 + 2×diff))` × personality, the same at every mastery,
  with `diff = max((bolster−100)/200 + 1, 1) × 2.5`.
  - BaseCost is 1 except Mind Charm 5.
  - ScalingCost: Stun 10, Slow 3, Charms 4, Berserk 1.5, Mass Fear .5, Fear 2, Enslave 1, Paralyze 3, Shrinking Ray 2,
    Dark Grasp 3, Turn Undead .5, Control Undead 1.5.
  - Dragon Fear keeps 15/15/25/30.
- **Recovery:** the normal spell path.
- **Tooltips:** "Duration: X seconds / Chance: Y% against a monster of your level (+Z% per skill level)". The
  Ascension tooltip's CC mana line reads "set by your level, not Ascension".

Ours is the February rework:

- `MawSpellRules::crowdControlSeconds` (`MawSpellRules.cpp:1744-1808`) always lands, and its duration is
  `mawCrowdControlMinutes` (`MawSpellFormulas.cpp:110-127`) with diminishing returns.
- Stun uses `mawStunChance` (:138-144) with group-3 diminishing returns.
- Cost is `mawSpellManaCost` CrowdControl; recovery is `mawCrowdControlDelay` (`MawSpellRules.cpp:697-701`).

Port:

- In `crowdControlSeconds`, an Austerity branch that rolls the old chance and returns flat seconds or 0.
- Generalise `mawStunChance` with ChanceMult and the old resistance.
- Add `tableLevel` to `CrowdControlCast` (`game/rules/SpellRules.h:36-55`, filled in `SpellRules.cpp:221-256`).
- Add ChanceMult, BaseCost and ScalingCost to `MawCrowdControlSpell`.
- Austerity cost and normal-path recovery (`:668`).
- Tooltips (`MawSpellRules.cpp:367-371`, `texts.yml:204ff`).
- No save change.

### Not ported (N/A)

| # | MAW change | Commit | Why |
|---|---|---|---|
| N1 | Seven `not x=="ON"` → `~="ON"` fixes (Haste, Meditation regen, Heroism, Regeneration, Protection from Magic cap, GM element buffs, Hammerhands) | 9cb497b6 | All inside Buff Rework off branches; with it ON nothing changes |
| N2 | Party buffs no longer run out with Buff Rework off (`zzzzzzMaw_PermanentBuffs.lua`) | 097a9da2 | Buff Rework is always ON for us |
| N3 | Item tooltip crash with Buff Rework off | 2df9bb92 | Lua plumbing |
| N4 | First auto-mastery and its revert | a62c20cf, 3b7ef3b8 | Superseded by fc6125c9 (P1) |

### Contradictions with DEVIATIONS.md

- **199** (Shaman Ascension = school sum / 7, a user decision): in Austerity MAW removes Ascension from Shaman damage
  spells and prices them by (1 + sum/200)².
- **188 / 189** (Stun and boss diminishing returns): Austerity's old CC has no diminishing returns.
- **19** (Vampire Charm and Dragon Fear mastery): moot in Austerity, where durations are flat.
- **59** (control resistance affix: X % of every CC fails): the old code cuts only Stun's chance. Keeping our
  deviation is a choice.
- **45** (Merchant/Glamour): Austerity's service and sell prices ignore Glamour.

### Open questions

1. Shaman in Austerity: follow MAW, or keep DEVIATIONS 199 in every mode?
2. Auto-mastery covers every skill, including Cover, Mana Shield, Enlightenment and Retaliation, whose own ladders
   differ, and it bypasses horizontal trainer requirements. Follow MAW literally?
3. Austerity Stun: drop the group-3 diminishing returns as the old code does, or keep DEVIATIONS 188?
4. Old CC duration: MAW caps it at the engine's expiry, but we have no engine duration to compare. Use the flat time
   alone?
5. Repair/identify rolls during rest and travel: one roll per elapsed 5-minute tick as in MAW, or a capped count?
6. Do pouch items (potions, reagents, materials) take part in the background identify?
7. Austerity texts (Mass Distortion, Shaman, CC, Unarmed) need mode-conditional `texts.yml` entries, which don't
   exist yet.

## Austerity damage systems

Every commit in this section belongs to the aust-* series. Our code has nothing for any of the four systems yet.

### A. Ascension spell formula (fce1fcbf, d2e985b2, c63f2610). Net result: Austerity only

| # | MAW change | Commit | Action and where |
|---|---|---|---|
| A1 | **Net state.** fce1fcbf added the formula for Austerity. d2e985b2 made it apply in every mode, and c63f2610 limited it to Austerity again five hours later. Outside Austerity nothing changed since 88a9d7b4. The switch is `Formulas.austerity()` = `vars.AusterityMode` (`Modules/MawCore/Formulas.lua:157`) | all three | **Have** for every other mode: `mawSpellDiceScale` and `mawSpellAddScale` (`MawCombatFormulas.cpp:332-340`) |
| A2 | **Austerity damage** (`Formulas.lua:180-225`, `General/zzMaw-Spells.lua:2309-2348`). `a` = Ascension with item bonuses (the Elementalist uses the average of the 4 elements). `s` = the trained level of the spell's own school, without items (`pl.Skills[12+floor((id-1)/11)]`, ids 1-132; 200→111 and 201→99 are aliases). Flat = dmgAdd·emp × 0.85 × (1+0.015a²) × 1.015^a × 0.7. DiceMax = diceMax·emp × 0.665 × (1+0.02a) × (1+0.02s) × 1.015^a × 0.7. DiceMin stays as it is, and the number of dice is still the school skill with items | fce1fcbf, c63f2610 | **Port**: an Austerity branch with a `school` argument in `mawAscendedSpellDice` (`MawCombatFormulas.cpp:342`). `mawCasterSpellDice` (`MawCombatRules.cpp:2302-2325`) is the single choke point; it passes the trained skill of `resolveMagicSkillName(spell)` |
| A3 | **Cheap-spell boost** (`Formulas.lua:227-238`). R = (30/costGM)^0.7. Boost = R / ((R−1)/(1+0.035a) + 1) when R &gt; 1, otherwise 1. It multiplies the flat part, and diceMax becomes diceMax·b + (b−1)·diceMin, so the average roll gets the whole ×b. A 2-mana spell gets ×1.54 at A20 and ×2.95 at A100 | fce1fcbf, d2e985b2 (constant) | **Port**: same function. costGM is the Grandmaster mana column of `patches/spells.txt` |
| A4 | **Ascension tooltip** shows the Ascension part alone: (1+0.015a²)·1.015^a and (1+0.02a)·1.015^a in Austerity (`Modules/MawCore/SkillTooltip.lua:249-262`) | fce1fcbf | **Port**: `MawSkillRules.cpp:599-600` (`asc_damage_*`), switched by mode |
| A5 | **Balance model**: `getPlayerEstimatedSpellPower` (`Modules/MawCore/Estimates.lua:668-677`) uses the mode-switched scales with s = a and no boost | fce1fcbf | **Port**: `MawBalanceModel::spellPower` (`MawBalanceModel.cpp:871-872`) when `m_config.austerity`. Only the Austerity `spell_power` column of `data/balance_golden.csv` moves; regenerate once with this sync's other Estimates changes. `mawmodel.py` has no spell power, so no change there |
| A6 | Equal dice: when the ascended diceMin equals diceMax, the roll uses the ascended diceMax (`zzMaw-Spells.lua:2170-2172`, all modes) | 797cbc04 | **Have**: our roll always uses the ascended dice |

### F. Focused Ascension (797cbc04, c2889c34, d417c78b). Austerity only, unchanged since its merge on 11-29

| # | MAW change | Commit | Action and where |
|---|---|---|---|
| F1 | **Switch** (`zzMaw-Spells.lua:2264-2307`). A character is focused when trained Ascension &gt; trained Meditation; item bonuses don't count. Excluded: dragons and the Shaman, Death Knight, Elementalist and Assassin lines. Focus spells are ids 1-99 except 44 (Mass Distortion) and 55 (Resurrection) | 797cbc04 | **Port**: a new `mawAscensionFocused(rules, character)` beside `mawAscension` (`MawClassRules.cpp:930`), plus an `isFocusSpell` helper |
| F2 | **Focused damage** (`:2321-2331`; `Formulas.lua:240-275`), with no school term and no boost. diceMax = round((diceMin+diceMax_emp) × (1 + a³/2260) × 0.7 − diceMin); diceMin is unchanged. Flat = round(dmgAdd_emp × (1 + a^3.5/2180) × 0.7) | 797cbc04, c2889c34 | **Port**: an early branch in `mawCasterSpellDice` (`MawCombatRules.cpp:2302`) |
| F3 | **Focused heals** (`:2701-2735`): spells 49, 54, 68, 74, 77. Base × (1 + a^2.5/100) × 0.997^a, perPoint × (1 + a^2.5/1000) × 0.997^a. Cost = focusMana(normal cost) × (table cost / normal cost), so the Insanity premium is kept | 797cbc04 | **Port**: `MawSpellRules::healAmount` (`MawSpellRules.cpp:754`), `mawHealAmount` (`MawSpellFormulas.cpp:193-205`), and the heal part of `manaCostBeforeTalents` (`:584-647`) |
| F4 | **Focused mana** for every other focus spell (damage, crowd control, Other; auras that reserve mana are skipped): ceil((c^(a/25+1.2) + a^3.25/500 + max(c−2,0)·a) × (1 − 0.125m) × Personality), where c = the table cost at the cast's mastery (`Formulas.lua:282-289`, `zzMaw-Spells.lua:2930-2948`). It runs last, so it overrides crowd-control costs too | 797cbc04, d417c78b | **Port**: `MawSpellRules::manaCostBeforeTalents` (`MawSpellRules.cpp:584`), placed **before** the `Other → tableCost` early return (`:600`) |
| F5 | **Immolation**: a focused caster cannot switch the aura on when its focused cost exceeds full SP. Message: "Immolation would cost %s mana, more than your maximum" (`:3238-3249`) | 797cbc04 | **Port**: `MawSpellRules::castAura` (`MawSpellRules.cpp:1202`). See the DEVIATIONS 143 note below |
| F6 | **Ascension tooltip** (`SkillTooltip.lua:227-247`): "Focused casting: ON (…)" with the focus curves and the mana-cost examples, or "Focused casting: OFF. Train Ascension above Meditation …" | 797cbc04 | **Port**: the `MawSkillRules` Ascension values (`:594-607`) plus two new text variants in `data/texts.yml` |
| F7 | Saved state: none (read from skills) | — | No SaveVersion and no golden-file change |

### S. Spellstrike (620334fa, 61a16bab, ce16e7a7; new `Modules/MawCore/Spellstrike.lua`, 604 lines)

| # | MAW change | Commit | Action and where |
|---|---|---|---|
| S1 | **Who** (`Spellstrike.lua:56-72`), Austerity only: class kinds Archer, Cleric, Dark Elf, Druid (ce16e7a7), Minotaur, Monk, Paladin, Ranger, Sorcerer, Necromancer and Seraphim | 620334fa, ce16e7a7 | **Port**: `mawHasSpellstrike` keyed on `ClassMultiplierEntry::classKind` |
| S2 | **Weapon part on offensive spells** (`:357-378`; stage `spellstrike-weapon` before `res-and-retaliation`). It applies per monster hit to spells 2..131 that have a `spellPowers` row, are not heals and have Result &gt; 0; Blades and Mass Distortion included. The weapon is the bow when only a bow is held, or when both are held and the target is beyond edge distance 400; otherwise melee (blaster and unarmed count as melee). One hit = the mean of two sheet rolls × speed × (might at the monster's level / at the player's level) × its own crit roll × 0.5 if Weak. Then × arrows (2 from Master Bow) × spell recovery / max(1, weapon recovery) ÷ divisor × (1 − reserved mana share) ÷ 2.5 for `aoespells`. It is added before resistance. Ability hits get no weapon part | 620334fa | **Port**: a new first stage in `m_damageToMonster` before `"resistance"` (`MawCombatRules.cpp:945`). The hit needs new fields: the party→target edge distance and the caster's member index. The weapon roll can reuse `classSpellDamage`'s blow code (`:2658-2725`) |
| S3 | **Divisor** 1 + 0.5n, at most 4.0 (`:74-132`). n counts: a weapon skill at the class's highest mastery (once); a magic school at the class's highest mastery (once); Meditation at Master and again at GM; Armsmaster at GM; Learning at Master or above. Skills whose class cap is below Expert never count | 61a16bab, e3713aa9 | **Port**: `mawSpellstrikeDivisor(character)` using `MawSkillRules::masteryCap` (`:1658`) |
| S4 | **Channeled healing** (`:380-468`) while extra quick spell slot 1 holds Remove Curse, Heal, Cure Disease or Power Cure. It triggers on a melee swing, a bow arrow or a blaster shot (not Whirlwind or Multishot). Share = min(1, weapon delay / spell delay), halved from Master Bow, ÷ divisor; the caster pays cost × share with a fractional carry and skips the heal when short. The heal goes to the most wounded member | 620334fa, 61a16bab | **Port**: `MawCombatRules::applyClassHitEffects` (`:3994`; the Seraph's on-hit heal is the model). It reads `Character::extraQuickSpellNames[0]`. The carry is runtime-only, as in MAW |
| S5 | **Hit messages** (`:470-541`): "Fire Bolt hits Goblin for 30 points (20 spell + 10 weapon)!" and the heal variants | 620334fa | **Port**: `partyHitStatusText`, with spell/weapon split and heal fields on `PartyHitStatus` |
| S6 | **Skill Points description** in Austerity, explaining the divisor and "This character: weapon damage divided by D" (`:547-578`) | 61a16bab | **Port**: `MawSkillRules::statTooltip` (`:943`) and `texts.yml` |
| S7 | **Holding back masteries**: H on the Stats or Skills page toggles per character (`vars.holdDivisorMasteries`) whether auto-mastery skips masteries that would raise the divisor | fc6125c9 | **Port together with Austerity auto-mastery** (see the Austerity economy section). Saved state: a bool in `CharacterRulesetState` and a new SaveVersion |

### M. Melee school, "Weapon Mastery" (e3713aa9, 74452d68; new `Modules/MawCore/MeleeSchool.lua`, 789 lines; merged 12-05)

| # | MAW change | Commit | Action and where |
|---|---|---|---|
| M1 | **Host and cap** (`MeleeSchool.lua:71-156`), Austerity only. Each class line hosts the school in the first of Water, Spirit and Dark that none of its classes can learn. The cap is the class's best weapon mastery (not Blaster), and a character with host skill 0 gets Novice 1 on every map load. The hosts are Water for Cleric, Knight, Minotaur, Monk, Paladin, Troll, Vampire, Peasant and Seraphim; Spirit for Archer, Dark Elf, Thief, Sorcerer, Necromancer, DK and Elementalist; Dark for Druid, Ranger and Shaman | e3713aa9 | **Port**: `SkillRules::masteryCap` (`MawSkillRules.cpp:1658`) for the host; the Novice 1 grant in new-game setup, `afterClassChanged` and on map load |
| M2 | **Presentation**: the host reads "Weapon Mastery"; its slots get the ability names, texts and "No mana cost"; the spellbook shows only unlocked slots; books of the host school are refused | e3713aa9, 74452d68 | **Port**: `skillDisplayName`, and `spellName`, `spellTooltip`, `manaCost`, `knows` and `castRefusal` in `MawSpellRules`. The DK/Assassin class-spell table is the model, but it needs a mode-aware lookup per line |
| M3 | **Slots** Water 26/29/24/32, Spirit 45/53/54/52, Dark 90/97/93/99, unlocking at N/E/M/G. The cast is caught first and handled | e3713aa9 | **Port**: a new shared hook that takes over a cast, asked before the spell logic |
| M4 | **Hamstring** (Novice, ×0.50 + 1 % per rank): an immediate melee hit with to-hit roll on the nearest hostile within 400, at double recovery, plus a Slow (half power, a quarter with a GM weapon) on CC duration and diminishing returns. With nothing in reach and a bow held, one poisoned bow shot instead | e3713aa9, 74452d68 | **Port**: a party melee blow on a chosen actor (the solo `TalentBlow`/Sweeping Blows code in `GameplayInteractionController.cpp:1120-1175` is the precedent) and `debuffActor(MoveSlow)` |
| M5 | **Lunge** (Expert, ×2.50): the same hit, but the character takes ×2 damage until its recovery ends | e3713aa9, 74452d68 | **Port**: a new `m_damageToCharacter` stage between `"boss-affixes"` and `"map-affixes"` |
| M6 | **Poison Multishot** (Master, ×0.40, needs a bow): Poison Spray's fan of 1/3/5/7 bow-damage shots at the nearest monster within 8000, or a plain melee attack when a monster is in reach | 74452d68 | **Port**: the talent `fanArrows` code, or a Poison Spray projectile tagged with bow damage |
| M7 | **Whirlwind** (GM, ×0.40): a melee hit on every hostile within 400, at double recovery | e3713aa9 | **Port**: multi-target blows as in Sweeping Blows |
| M8 | Damage hooks: an ability's fire aura and enchant extras scale with its multiplier; no spellstrike part; ability names in messages | e3713aa9, 74452d68 | **Port**: `resolveCharacterAttack` extras and `partyHitStatusText` |
| M9 | State: all runtime; no SaveVersion. MMExtension guards, cost borrowing, sound filtering | — | **N/A** |

### Design notes

- **Ascension formula** (size S, unstable): it changed mode twice and its boost constant once on 12-05. Port it as one
  function with its constants in a single struct, plus the tooltip, `MawBalanceModel::spellPower`, the golden file and
  unit tests (Fire Bolt at A20 gives ×1.54).
- **Focused Ascension** (size M, stable since 11-29): one predicate; branches in spell dice, heal amount and cost,
  and the mana cost; the Immolation refusal; tooltip texts. No save state.
- **Spellstrike** (size M, stable core): the hard part is the shared seam. Our spell damage is rolled at the cast, but
  MAW adds the weapon part per struck monster, depending on distance. `MonsterDamageHit` needs the distance and the
  caster's index, and both worlds must fill them.
- **Melee school** (size L, still changing): merged on 12-05 together with a same-day rewrite of 362 lines, and
  Whirlwind relies on an engine call MAW itself marks as unverified. It needs a cast-takeover hook and the solo
  talent blow code made general. Recommendation: wait for it to settle before porting.

### Contradictions with DEVIATIONS.md

- **199** (the Shaman's damage reads the schools' sum / 7): in Austerity MAW's Shaman now gets no Ascension on damage
  spells (ade59c61). Decide on the Shaman before porting A2.
- **143** (Immolation's burn rolls dice): a focused caster's burn would scale with F2 in our code; MAW's tick reads
  the buff power, so its focused burn does not.
- **26** (Elementalist stacks build on every offensive cast): melee-school ability casts must not build stacks (MAW
  guards this in `Classes.lua:510`).

### Open questions

1. Should Mass Distortion take the spellstrike weapon part? MAW adds it after MD's own ÷ and 90 % cap, in MD's HP-proxy
   units, which looks unintended.
2. Should the spellstrike weapon part include the weapon's fire aura and enchantments? (MAW uses
   `GetMeleeDamageMin/Max`.)
3. Hamstring's Slow uses the new CC duration rules, while Austerity casts now use the old chance-based CC (da0d7bc0).
   Do we follow MAW's code as it stands?
4. Should the melee-school hosts come from our merged `class_skills` or MAW's table? They differ where our generator
   patches caps.

# Saved starts — engineering recommendation

**Build two player-facing features on one shared party format.** Ready-made parties solve the harder problem of choosing a viable team. Personal starts save repeat setup. Both should produce an ordinary, editable party creation screen.

## Product decisions — my recommendation

| Question | Decision | Reason |
|---|---|---|
| Where? | **Suggested parties** on party creation. **Saved starts** on continent selection. Leave the main menu alone. | Suggestions depend on loaded rules. Personal starts supply those rules. |
| Include continent? | Yes, for personal starts. Suggestions inherit the current continent and rules. | A saved start should reproduce the intended adventure. |
| One click? | Selecting a start fills the party sheet. **Begin Adventure** remains the final click. | Players can inspect irreversible choices and change a name or skill. |
| How to save? | **Save start** beside Begin Adventure, enabled for a complete party. Suggest an automatic name using the leader and continent. Allow editing. | No mandatory typing on Android or gamepad. |
| Management? | Save as new, explicit replace, rename and confirmed delete. Confirm before replacing an edited party with a suggestion. | Protect both stored starts and unfinished work. |
| Missing content? | Keep the entry visible, explain the exact obstacle and refuse application. | Silent substitutions can ruin a build. |
| What to skip? | Sharing service, cloud sync, automatic mod activation, partial drafts, party optimizer and direct-launch shortcut. | None is necessary to deliver the core benefit. |

## Storage

**Checked.** `game/app/main.cpp` and Android’s `openyamm_android_entry.cpp` establish the writable user directory. `GameSettings.cpp` writes through temporary files. `LoadGameScreen.cpp` separates numbered filenames from editable Unicode labels. `engine/update/AppInstallation.cpp` already provides `writeTextFileAtomically`.

Loot filters live inside `RulesetPreferences` and binary saves (`RulesetOptions.h`, `SaveGame.cpp`). Their preset identifiers and validation are reusable. There is no separate named-filter library to extend.

**Proposed.** Use the existing yaml-cpp dependency. One UTF-8 YAML file per personal start in `<user-data>/starts/start<N>.yml`. Ship suggestions together in `assets_dev/engine/data_tables/starting_parties.yml`, read through `AssetFileSystem`.

| Field | Stored representation |
|---|---|
| Identity | Format version 1, editable label. Shipped entries have stable textual IDs and translated descriptions. |
| Adventure | Continent key, ruleset ID, scenario ID, difficulty, progression and challenge IDs, randomizer, all creation preferences including loot preset, Doomfall indices and density rewards. |
| Party mode | One value for Open party, Solo run or Lone hero. |
| Ordered members | Literal name, character data ID, expected race ID, voice ID, canonical class name, seven final attribute values, canonical optional skill names. |
| Mod context | Ordered enabled gameplay mod IDs and versions, existing content-mod fingerprints where available. Exclude translation add-ons. |

Never store candidate indices, translated class names, fixed skills, equipment, calculated resources, random seeds or debug flags. Reject unsupported format versions individually. Preserve unreadable files. Introduce explicit migrations only when needed.

## Applying a start

**Checked.** `NewGameScreen.cpp` already rebuilds candidates after ruleset activation. `PartyCreationSheet.cpp` supplies race-specific attribute rules. `GameApplication.cpp` creates fresh equipment, resources and adventure state. The debug MAW catalog (`game/debug/MawTestParties.h`) grants progression and gear, making it unsuitable for player starts.

**Proposed sequence**

1. Parse bounded input. Validate version, required fields, UTF-8, numeric ranges and one to six members. Resolve installed ruleset and check `RulesetDefinition::offers`.
2. Check the scenario is actually offered. `drawAdventureScenarios()` currently hides Mandate of the Hive despite its recognized ID. A preset must respect that restriction.
3. Activate the selected ruleset and scenario through the existing callback. Resolve the continent key again against refreshed tables, require a visible card and `continentOffered()`. Rebuild candidates.
4. Construct temporary creation states. Require exact portrait, race, permitted class and voice. Establish party mode before refreshing skills. Replay attribute decreases before increases using existing rules, require exact results and zero remaining points. Require distinct legal picks and the calculated pick count.
5. Install the entire valid roster together. Keep the existing `confirmCreation()` → `buildPartyCharacters()` → `startNewSessionFromCharacterCreation()` path.

Two important traps in `NewGameScreen.cpp` are that `stateComplete()` accepts negative remaining points and MAW’s dragon Knight can require four picks. Imported records need stricter checks.

**Content changes.** Warn about changed mod context and revalidate against current tables. Block missing dependencies or illegal choices, identifying the member and field. Never substitute the nearest class. Standard suggestions should explicitly supply compatible caster variants. MAW’s `content/character_selection.yml` enables free selection.

**Co-op.** Keep starts local. Existing `CoopCharacter.cpp` compatibility checks remain authoritative, including scenario and Doomfall. Starting a new game already leaves a guest session. No protocol changes.

## Implementation order

| Step | Size | Files and work |
|---|---|---|
| 1 | Medium | New `game/content/StartPreset.{h,cpp}`, `game/CMakeLists.txt`. Shared member format, parser and strict validation. |
| 2 | Large | `NewGameScreen.{h,cpp}`, `PartyCreationSheet.{h,cpp}`. Reuse creation rules to construct validated editable states. Avoid stale references across table reloads. |
| 3 | Medium | `starting_parties.yml`, `NewGameScreenPartySheet.cpp`, `tests/NewGameScreenTests.cpp`. Ship and test suggestions first. |
| 4 | Medium | `StartPreset.cpp`, `GameApplication.cpp`, `NewGameScreen.cpp`. Personal files, mod context, atomic writes and restoration. |
| 5 | Medium | Both screen implementations, `continent_selection.yml`, party layout generator `make_layout.py` and generated `character_creation.yml`. Management controls, gamepad targets, touch, translated strings and language catalogs. |

**Regression test.** Extend `NewGameScreenTests.cpp` in `openyamm_runtime_tests`. Load real composed tables for every advertised ruleset, scenario and continent combination. Apply every applicable suggestion with incomplete creation disabled, confirm through a captured continuation and compare the resulting members and options. Add round-trip, missing-class, malformed-input and invalid-stat cases. Restore Standard skill display names after MAW tests. This proves legality. Viability still needs gameplay review.

## Three strongest recommendations

1. Ship one carefully tested beginner party per ruleset first, including necessary caster variants.
2. Share creation validation and keep Begin Adventure as confirmation.
3. Add named personal starts only after the shared path works. Keep their files independent of saves.

**Biggest doubt:** whether repeat setup justifies the personal preset library’s maintenance cost. The beginner parties have a much stronger case.

Read-only investigation completed. No files changed, builds started or games run.
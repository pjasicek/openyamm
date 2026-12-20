## 1. Top findings

### 1. The full check can pass with failing unit tests — blocker

`devdocs/plans/modding_finish/scripts/build_all.sh:15` pipes doctest into `tail` without `pipefail`. `unit_shards.sh:16–25` records each exit code in a log but returns the status of the reporting commands. `full_check.sh:15–16` ignores the shard result anyway.

A successful scenario run can hide broken unit tests. Propagate every exit code, reject an empty test count and test the wrapper with a deliberately failing shard.

### 2. A valid selection can produce unreadable saves — blocker

`game/data/GameDataLoader.cpp:1251–1270` records every gameplay mod. Selection and preflight enforce no corresponding count limit. `game/maps/SaveGame.cpp:6154–6175,7531–7552` writes the entire list but refuses to read more than 256 entries.

The writer also accepts saves exceeding the reader's 512 MiB limit. A successful save can replace a usable one with an unreadable file.

Enforce the selection limit before activation and validate serialized size before replacing a save. Test both boundaries and preservation of the old file.

### 3. The interrupted-install test misses the dangerous interruption — major

`tests/NamedModsTests.cpp:1570–1600` leaves an abandoned staging directory and submits an invalid update. The installed version never moves.

`game/content/ContentModInstaller.cpp:1146–1164` moves the installed folder away before publishing its replacement. A process interruption between those renames leaves an enabled mod missing. Rollback has similar intermediate states at lines 1331–1351.

Construct each interrupted filesystem state, restart discovery and verify recovery, enabled order and loading an existing save. Implement explicit recovery where needed.

### 4. Joining an existing campaign can reset previously visited maps — major

`MOD_CONTINENTS.md`, package CI, allows additive mods into existing saves. `game/maps/MapAssetLoader.cpp:4892–4897,5381–5388,5639–5645` applies additions before computing layout identity. `devdocs/SAVED_MAP_STATE_IDENTITY.md:108–119` explains that a reset loses chests, doors, floor items and local variables.

Adding a decoration or entrance can therefore affect unrelated saved progress. Define eligibility by saved-state compatibility. Test a previously cleared map with opened chests, changed doors, dropped items and completed quests before accepting an additive mod.

### 5. Registry review scenarios omit required checks and can use the wrong dependencies — major

`openyamm-studio/core/Mods.cpp:3325–3338,3698–3742` resolves requirements from `--mods` but generates a scenario using the candidate's parent directory. Required mods elsewhere disappear. The generated scenario also contains no save or load.

`../openyamm-mods/REVIEW_AGENT.md:81–93` requires both dependency checking and a save/load under Standard and MAW.

Generate an isolated selection containing the actual resolved dependencies. Include a save, reload and post-load assertion. Test with the candidate and dependencies in separate directories.

### 6. Negative load scenarios accept unrelated failures — major

`game/scenario/ScenarioRunner.cpp:11578–11593` accepts any failed load. `ScenarioRuntimeDriver.cpp:1297–1310` discards the actual refusal reason.

`content_mod_maw_failure.yml` and `content_two_mods.yml` can consequently pass because of a damaged save or another unrelated error. Their state checks cover only selected fields.

Expose the refusal reason and assert it. Check the party, inventory, ruleset, mounted content and a working event after refusal. Include a real save produced by a separate start with a different selection.

### 7. Map persistence and kill-credit assertions overstate coverage — major

`tests/scenarios/mods/content_map_operations.yml:25–53` kills the whole spawn together. It cannot detect credit awarded on the first kill. After reload it checks only that the outdoor sword disappeared. It never reopens the chest or reloads the indoor map.

Kill one actor, assert no credit, save, reload and kill the remainder. Reopen both chests and verify inventory totals, actor counts and ground items after revisiting both maps.

### 8. The example can pass with a broken dungeon exit — major

`tests/scenarios/mods/bloodmoon_isle.yml:35–44,91–120,159–175` accepts any nearby living actor except three excluded Wight IDs, kills actor index 10 and returns through `load_map`. It bypasses the actual return event in `maps/bloodmoon.lua:29–31`. The advertised 5,000 experience reward is unchecked.

Identify the Ghoul family positively, target Corvin by name, use the actual exit and verify experience and reward uniqueness after reload. The public example scenario has the same weaknesses.

### 9. Co-op refusal has no integration regression test — major

`game/coop/CoopSession.cpp:473,599–625,699` guards hosting, direct joining and lobby joining. Neither the mod scenarios nor the co-op scenarios exercise these guards with gameplay mods enabled.

Keep the agreed refusal. Add console `expect_refusal` cases for all three paths and verify the current game remains playable. Include a guest attempting to load an incompatible modded save. Running the existing co-op suite alone cannot establish this.

### 10. MAW and shop scenarios check incomplete outcomes — major

`content_maw.yml:31–35` accepts the substring `; damage ` at both powers. Constant or reversed scaling passes. `content_two_mods.yml:145–167` checks stock count and that gold changed, without proving the purchased item reached the party or the correct price was charged.

Assert actual damage ranges, purchased item identity, exact gold delta and persistence. Include stock regeneration and a rejected purchase. Make these acceptance criteria for Y's MAW variants.

### 11. Shared gameplay changes need targeted stock-game controls — major

The new ActualMight test in `tests/EventScriptingTests.cpp:1238–1293` covers equipment and spell bonuses. The changed calculation also introduces ageing. `tests/TableRegressionTests.cpp:1083–1146` recruits stock characters without installing the doll table used by the new identity path in `game/party/Party.cpp:5670`.

Add a shipped MM6 stat threshold with ageing and equipment, an MM7 stock dialogue and map transition with mods disabled, and an MM8 recruit with face, sex, race and voice checked across reload. Y's proposed generic smoke scenarios would miss these regressions.

### 12. Hardening coverage is difficult to reproduce — minor

`tests/FileReaderHardeningTests.cpp:317` and `tests/AssetReaderHardeningTests.cpp:233` skip the comprehensive compatibility scans. Six fuzz targets lack committed seed directories, including saves. `tests/fuzz/README.md` relies on local output files. `tests/SaveReaderHardeningTests.cpp:59–75` shares a fixed temporary filename across runs.

Schedule the skipped scans explicitly, provide reproducible seed generation and isolate temporary files per process.

## 2. Approach

- Make the combined check trustworthy before treating another wave as complete.
- Run the generated registry scenario as an acceptance test of Studio itself.
- Separate save-format compatibility checks from gameplay continuation checks. Preserve genuine pre-mod saves alongside the planned release fixtures.
- Extend existing scenarios with assertions at intermediate states, especially before rewards, before the final kill and after returning to a map.
- Use deterministic actor identities and observable state transitions where fixed indices or elapsed time currently determine success.
- Give Y explicit stock-game regression cases and include the results in release evidence.

## 3. Missing from every plan

- A Lloyd's Beacon round trip into a mod dungeon across a world switch and reload. `MOD_CONTINENTS.md:52` assumes this works. Add death and respawn from both indoor and outdoor mod maps alongside the planned Town Portal tests.
- Turn-based combat against a mod monster, including an actual attack, a party kill, credit, loot and return to exploration.
- A saved Lua observer counter checked across process restart, including whether loading counts as another map entry. `content_lua.yml` currently tests travel only.
- An Android lifecycle test beyond MT's texture checks. Verify external-folder discovery, enablement, restart, save/load and recovery with a release APK.

## 4. Confidence

High for the test wrappers, save limits, installer transitions, scenario assertions and generated registry checks. I compared the public and in-tree example scenarios. I sampled the shared gameplay implementations, hardening harnesses and existing stock regressions.

Read-only review. I did not build, run tests, fuzz or exercise Android. The existing named-mod scenario logs both contain `Permission denied`, so those logs cannot establish a current passing run.
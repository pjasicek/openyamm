## 1. First-round findings in my area

- **R5#1 — Fixed for the full check.** `full_check.sh` propagates both suites’ failures. `unit_shards.sh` rejects zero cases and requires twelve successful exits.
- **R5#2 — Fixed.** Selection tests cover 256 and 257 mods. `ContentModLifecycleTests.cpp:391–436` checks preservation of the old save and both sides of the size limit.
- **R5#3 — Fixed for install and rollback.** `ContentModLifecycleTests.cpp:159–310` exercises interruption at each rename, recovery, enabled order and repeated discovery. Removal still has a gap below.
- **R5#4 — Fixed in the plan.** `MOD_CONTINENTS.md:237,258` requires saved-state compatibility, migration on a copy and cleared-map tests.
- **R5#5 — Made worse at integration.** Studio generates dependencies and save/load correctly. The registry helper cannot consume its new fixture layout.
- **R5#6 — Partly fixed.** Refusal text and continued gameplay are asserted. The incompatible saves still come from rewriting the current game’s record.
- **R5#7 — Fixed.** `content_map_operations.yml` checks partial kills, both reopened chests, exact inventory counts and revisits.
- **R5#8 — Fixed in core.** Bloodmoon identifies the ghoul family and Corvin, uses the exit event and checks gold, experience and reward uniqueness after reload. The public copy awaits synchronization.
- **R5#9 — Fixed.** `content_coop_refused.yml` covers hosting, direct, lobby and relay joins, continued play and a guest’s refused load.
- **R5#10 — Fixed.** MAW checks exact damage ranges. The shop checks rejected purchases, item identity, price, persistence and restocking.
- **R5#11 — Fixed.** `StockGameRegressionTests.cpp` exercises MM6 ageing and equipment thresholds and MM8 recruit identity across serialization. `stock_mm7_mods_off.yml` exercises shipped dialogue and travel.
- **R5#12 / R2#7 — Partly fixed.** Six seed generators, process-specific save paths and explicit compatibility scans exist. The model scan still accepts unexpected failures.
- **R2#11 — Fixed.** The stored index is called a snapshot. Publication verification is separate and opt-in.
- **R4#7 — Fixed.** `ContentModCookTests.cpp:247–286` compares profiles, omitted portrait frames and changed overlay bytes.
- **R4#8 — Partly fixed.** Cooked navigation, hidden geometry, movement, projectiles and reload have coverage. The scenario never observes a monster navigating around the mesh.
- **R4#3 — Partly fixed.** Archive tests exercise three releases and removal. They stop before activating the restored selection and continuing the save.
- **RT follow-ups — Partly fixed.** Beacon and both defeat cases exist. Turn-based coverage bypasses turn progression. Observer counters survive reload within one process. Android lifecycle remains assigned to Y.
- **Paused-agent findings — Fixed in code.** Nonzero facing has indoor and outdoor assertions. Hidden geometry is refreshed on both movement paths. `MapAssetLoader.cpp:4820–4836` collects the outstanding worker on exit.

## 2. New findings

### 1. Registry gameplay review cannot start — blocker

`openyamm-studio/core/Mods.cpp:5163–5219` writes only `enabled.yml` into `check_mods` and supplies mod directories through `extra`. `openyamm-mods/tools/review_scenarios.py:48–68,143` requires each manifest directly under `check_mods/<id>`. Its tests construct the obsolete layout (`tests/test_registry.py:654–675`).

Every generated review stops before Standard or MAW runs. Pass the original review fixture explicitly, reconcile it with `extra`, and test the helper against actual Studio output, including a translation add-on.

### 2. The published example is incompatible with the new loader — blocker

I verified the local 1.1.0 ZIP matches the registry’s SHA-256. Its `tables/maps.yml` declares dungeon 9673. Its `tables/bolster_maps.yml` contains only 9674.

`GameDataLoader.cpp:1434–1458,3679` now refuses that dungeon. `activateContentMods` consequently clears the entire selection at lines 5073–5077. A save requiring 1.1.0 cannot continue even after restoring its exact ZIP.

Test the published release against the current loader. Define an explicit compatibility or migration decision for existing saves before enforcing the new requirement. Publishing 1.1.1 alone cannot repair them.

### 3. An incomplete save scan can destroy required releases — major

`ContentModArchive.cpp:132–170` discards directory traversal and file-status errors. An inaccessible saves directory can appear empty. Startup pruning then removes the archive. The update hook at lines 248–274 also treats unreadable saves or a failed fingerprint as permission to discard the previous release.

`ContentModArchiveTests.cpp:354–385` covers a malformed save during pruning only. Record incomplete scans and retain releases whenever their necessity cannot be determined. Test directory errors and unreadable saves during updates and removals.

### 4. The archive ordering test restores an impossible selection — major

`ContentModArchiveTests.cpp:61–77,283–308` gives `aa`, `bb` and `cc` identical QBit ranges and quest 150001. The test passes by checking `enabled.yml`. Selection rejects those overlaps (`ContentModSelection.cpp:292–301`).

Give the fixtures disjoint records. Remount and preflight the restored set, load the saved game and assert a gameplay effect from each restored mod.

### 5. Same-version restart detection can miss changed gameplay — major

`ModsFolderState.cpp:62–85` hashes paths, sizes, timestamps and manifest bytes. Replacing a script with equal-length content while preserving timestamps leaves the stamp unchanged. The lifecycle test at lines 314–357 relies on fresh timestamps or a longer edit.

Add a deterministic equal-size, preserved-time replacement case. Compare gameplay fingerprints before resuming and explicitly invalidate active packages after successful replacement.

### 6. Interrupted removal loses rollback state — major

`ContentModInstaller.cpp:1853–1907` disables the mod before journaling and moves the previous release aside. Recovery at lines 970–999 reports an unfinished removal when the installed folder remains, then processes the discard anyway.

An interruption can leave the installed mod disabled and its rollback release deleted. Journal the enabled order and restore the previous folder when removal is undone. Add removal interruption tests matching install and rollback.

### 7. Headless new games deliver the wrong Lua arrival cause — major

`ScenarioRuntimeDriver.cpp:681–742,1037–1077` loads the first map directly. Only `GameApplication::loadNewGameSessionMap` sets `m_loadingNewGameMap` (`GameApplication.cpp:14359–14374`). The scenario therefore reports `travel` where normal play reports `new_game`.

`ModLuaApiTests.cpp:449–484` supplies the cause manually. Use the same first-map initialization path and assert all three causes through `content_lua.yml`.

### 8. Scenario isolation still reaches player saves and settings — major

`ScenarioRuntimeDriver.cpp:226–258` calls normal startup. `GameApplication.cpp:12784` migrates shared slots in `saves/`. Registry installs use that same directory at line 5019. `mod_scenarios.sh:16` supplies no isolated user-data directory.

A test can rename a player’s old save or consult their campaigns. Local quest-marker settings also affect Bloodmoon. Give each run a fresh `--user-data` directory and resolve fixture paths independently of it.

### 9. Turn-based combat can pass with a broken turn queue — major

`content_turn_based.yml:37–53` enables combat and calls `party_attack` with `kill: true`. `ScenarioRuntimeDriver.cpp:3121–3152` repeatedly clears recovery, selects the attacker and supplies a synthetic melee position.

The monster need never receive its turn. Use normal attack input, assert initiative consumption and enemy action, then verify the kill, loot and exit.

### 10. Quest-marker assertions bypass the displayed state — major

`ScenarioRuntimeDriver.cpp:5791–5834` recomputes readiness independently and checks only whether a cached door exists. A stale grey marker can satisfy Bloodmoon’s gold-marker assertion. The journal text and popup are unchecked.

Assert the cached door’s state and hand-in records after taking, acquiring, loading and completing the quest. Check the visible journal entry too.

### 11. The model compatibility scan accepts broken models — major

`AssetReaderHardeningTests.cpp:254–268` accepts failed GLB loads unless the error contains one of four strings. Missing textures, invalid sparse data and other unexpected rejections can pass.

Require successful loading, with narrowly identified exceptions for documented pre-existing failures. Assert nonzero counts for each scanned asset class.

### 12. The single-scenario wrapper still conceals failures — minor

`devdocs/plans/modding_finish/scripts/one_scenario.sh:8–11` captures the game’s exit code but returns the final reporting pipeline’s status. Concurrent runs also share the same log.

Use a unique run directory and finish with `exit "$code"`.

## 3. Approach

- Make the actual Studio-to-registry scenario generation path an acceptance test.
- Run two isolated processes using the runner’s existing explicit save and load paths for observer persistence and incompatible selections.
- Include Solo recruitment into the Inn, MAW quest rewards, combat, Beacon and defeat in Y’s variants.
- Add failed replacement tests for the atomic save writer and a worker-completion assertion before stock world switches.
- Check stock music after returning from a mod world. Current headless assertions resolve filenames without proving playback.

## 4. Confidence

High for the registry mismatch, published ZIP incompatibility, archive behavior, scenario isolation and assertion semantics. I sampled the remaining content readers, Studio cooking tests, audio implementation and fuzz harnesses.

Read-only review. I did not build, execute scenarios, fuzz, or exercise Android. DF was still changing during inspection.
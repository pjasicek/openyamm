# Reviewer 1 — Engine, ownership and save lifecycle

## 1. First-round findings in my area

| Finding | Verdict and evidence |
|---|---|
| R1#1 | **Partly fixed.** `ModsFolderState.cpp:39–99` detects ordinary replacements. Active gameplay and preserved timestamps remain gaps. |
| R1#2, R5#2 | **Fixed.** Selection caps gameplay mods at 256. The writer validates the record and encoded size before replacement. Boundary tests in `ContentModLifecycleTests.cpp:391–437`. |
| R1#3 | **Partly fixed.** Engine IDs and awards are reserved. MAW checks actual monster definitions. World contributions still expose gaps. |
| R1#4 | **Fixed.** Transport explicitly preserves zero in `ContentModTableCatalog.cpp:658–662`. The full-stable regression covers the shipped row. |
| R1#5 | **Partly fixed.** Attachments, hand-in items, entrances and encounters check dependencies. Other typed references still escape. |
| R1#6 | **Partly fixed.** Combined global registration is checked. Script-only map registrations can skip preflight. |
| R1#7 | **Fixed.** `NoHeaderRow` reaches composition. `ContentModReviewFixTests.cpp:531` patches both hand-ins. |
| R1#8 | **Partly fixed.** Character art, original shipped values and hand-in messages retain provenance. Encounter ownership can still follow the wrong field. |
| R1#9 | **Partly fixed.** Missing declarations fail staging. Duplicate effective mount paths still pass. |
| R1#10, R2#9, R5#3 | **Partly fixed.** Journal recovery covers ordinary install and rollback interruptions. Removal and failed recovery remain incomplete. |
| R1#11 | **Fixed.** `GameDataLoader.cpp:3033–3041` and `MapAssetLoader.cpp:4946–4955` reject missing scenes. |
| R1#12 | **Fixed for the reported allocations.** Empty additions skip the geometry cache. The item scan exits immediately. Costs remain unmeasured. |
| R2#8 | **Partly fixed.** Update messages use the enabled list. A newly installed but already listed ID gets the wrong message. |
| R2#2, R3#1, R4#4 | **Fixed on the game side.** Add-on listings are accepted and excluded from private roots. Fixture coverage starts at `ContentModLifecycleTests.cpp:439`. |
| R4#3 | **Partly fixed.** Three-release restoration works structurally. Retention and restore failures can still strand saves. |
| R4#5 | **Fixed on the game side.** Selection checks the declared Lua version and feature revisions at `ContentModSelection.cpp:728–760,946`. |
| R4#6 | **Partly fixed.** Upper bounds are enforced. Browse checks direct installed versions only. |
| R4#7 | **Fixed.** Mounted fingerprints read both texture profiles independently of the selected overlay. |
| Facing bug | **Fixed.** Both decoration paths use degrees. Actor yaw remains in engine units. |
| MAW refusal crash | **Fixed by inspection.** The collector at `MapAssetLoader.cpp:4823–4836` joins the sprite worker on every return. |

## 2. New findings

### 1. An incomplete save scan can destroy the last matching release — blocker

`ContentModArchive.cpp:132–170,248–279,284–301` drops directory iteration and file-status errors. Publication also ignores `unreadable`. A temporarily unreadable save can therefore lose its release when another update displaces `.previous`. An inaccessible save directory can make startup prune the entire archive.

Return an explicit scan-completeness result. Refuse destructive pruning and retain displaced releases whenever the scan or fingerprint is inconclusive. Test both directory and individual-file failures.

### 2. Closing Load can destroy a registry client still in use — blocker

`LoadGameScreen.cpp:2107–2118,2327–2339` launches an asynchronous restore using a raw job pointer. Member destruction destroys `pRegistry` before the `running` future waits. Cancel requests cancellation without waiting. The worker calls synchronous `installNow`, which the registry client's own queues do not join (`ModRegistryClient.cpp:403–409,745–756`).

Cancel and join the restore worker before destroying its client. Cover cancellation followed immediately by leaving Load or quitting.

### 3. Active gameplay can still mix two releases — blocker

The console publishes installs and restores immediately (`GameApplication.cpp:5024–5044,5098–5104`). Restart checks guard loading and new games, while an existing session can travel and save. Map scripts are read again at `GameDataLoader.cpp:9885–9907`. Saves retain the startup record (`GameSession.cpp:3790–3795`).

Defer active replacements until restart or prohibit publication during gameplay. Track successful replacements explicitly. File size and mtime alone also miss equal-size edits with preserved timestamps.

### 4. A failed restore can leave an incompatible enabled combination — major

`ContentModArchive.cpp:407–458` publishes each download before attempting the next. If A requires B at a matching revision, restoring A and failing on B leaves the old enabled list pointing at incompatible releases. `LoadGameScreen.cpp:2222–2225` nevertheless promises the previously active mods stay on.

Stage and verify the whole set first. Journal the set switch and enabled order together, with recovery to a complete selection.

### 5. Archive restoration trusts the directory name — major

`ContentModArchive.cpp:339–355` accepts a matching fingerprint prefix from the archive name. `ContentModInstaller.cpp:2140–2159` checks the manifest and folder structure without recomputing the saved fingerprint. Edited or damaged archived files can be published successfully and still fail the subsequent load.

Check the full fingerprint immediately before publishing every restore source, including rollback.

### 6. Script-only map mods evade combined preflight — major

`GameDataLoader.cpp:4928–4929,4999–5003` loads map statistics for map declarations and certain tables. A selection containing only map-bound scripts misses that condition. `:2755–2760` silently skips unresolved maps. Two scripts registering the same map event can consequently pass individually and lose a handler in play.

Load map statistics for every map-bound script. Refuse unknown maps and undeclared provider dependencies. Add a script-only duplicate-registration test.

### 7. Staging and mounting disagree about duplicate files — major

A script declared as `assets/quest.lua` passes `ContentModManifest.cpp:136–152` and `ContentModInstaller.cpp:1485–1493`. `NamedMods.cpp:560–573` supplies it explicitly and through `assets/`. `AssetFileSystem.cpp:568–632` rejects the duplicate. Startup then disables the selection. Explicitly declaring an automatic map companion has the same problem.

Share the effective file enumeration and uniqueness check between staging, fingerprinting and mounting.

### 8. World-owned IDs are collected under inconsistent domains — major

Xeen declares `transport` 401–499 and uses `npc_topics` for both topic tables (`assets_dev/worlds/xeen/world.yml:74–85,140–141,153`). Format 2 reserves `transport_locations` and `npc_texts` separately. The shipped-ID collector reads engine paths only (`ContentModSelection.cpp:547–568,634–670`). Xeen destination 413 and text 40050 illustrate the mismatch.

Reserve effective world rows under each table's actual lookup. Use those same rows for attachment validation instead of reopening the base file.

### 9. Several typed references still have no dependency check — major

`ContentModCharacters.cpp:239–257` checks only portrait existence for roster pictures. `GameDataLoader.cpp:1302–1313` resolves topic text without checking its provider. Transport destinations likewise lack map-owner validation. At `:2264–2285`, encounter provenance prefers the picture field even when the effective family comes from the monster field.

Resolve the effective referenced value and its writer together. Check existence and direct requirements for each.

### 10. Removal changes enabled state outside its journal — major

`ContentModInstaller.cpp:1853–1886` disables the mod before writing a journal. With no previous folder it writes none. A failed rename leaves the installed mod disabled. Failed moves back at `:1170–1175,1892–1906` can also discard the journal while a kept folder remains stranded.

Journal the original enabled state and every removal. Retain the journal until every required move succeeds.

### 11. Update warnings and predictions are incomplete — major

The file picker calls `install` directly (`ModsScreen.cpp:2714–2717`), bypassing the affected-save confirmation at `:2737–2757`. Browse counts disabled dependencies as available (`:1638–1654`). Both installation messages assume every fresh install is off despite `listedAsEnabled` potentially returning true.

Route every ZIP through one confirmation path. Preview the resulting enabled selection and report its actual state.

### 12. Disabled packages still cost startup time and memory — minor

`NamedMods.cpp:592–623` reads every installed package, including its tables and operations. `GameApplication.cpp:17536,17887` repeats discovery for restart and Load. The archive scan is correctly gated on archive contents, but one unreadable save suppresses pruning indefinitely. Interrupted pre-journal staging also has no cleanup pass.

Read lightweight metadata for disabled packages. Measure disabled-package startup separately. Report blocked pruning and reclaim abandoned staging folders safely.

## 3. Approach

- Use one effective record inventory for reservations, references and field ownership.
- Use one file inventory for validation, mounting and fingerprints.
- Make the complete saved selection the unit of restoration and recovery.
- Treat uncertain storage state as a reason to preserve data.
- Exercise failure paths with interrupted removals, partial restores and unreadable saves.

## 4. Confidence

High for the installer, archive, restart checks, save writer, script preflight and identified ownership gaps. I traced the relevant callers and inspected regression tests.

I reviewed MAW, media and defeat handling selectively. I ran no builds, tests or game sessions. Runtime costs and interruption behavior remain unmeasured.
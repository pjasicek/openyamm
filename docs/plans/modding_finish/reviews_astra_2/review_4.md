# Reviewer 4 — Plans and overall approach

**Recommendation: hold the 1.1.1 release.** The current changes break compatibility with published examples, and the registry cannot complete its review of the new one.

## 1. First-round findings in my area

| Finding | Verdict |
|---|---|
| R4#1, R5#4 — Joining campaigns | **Partly fixed.** The revised CI plan protects visited maps and migrates a copy. Script eligibility remains unresolved. |
| R4#2, R3#3 — ID allocation | **Partly fixed.** Studio allocates requested domains and reads published allocations. The registry still misses fixed claims outside ranges. |
| R4#3 — Older campaigns | **Partly fixed.** `ContentModArchiveTests.cpp:230–387` covers three versions, removal and pruning. Recovery still has data-loss cases. |
| R4#4, R2#2, R3#1 — Translation add-ons | **Partly fixed.** `ContentModLifecycleTests.cpp:439–520` covers listing installation and absent targets. The registry review workflow remains broken. |
| R4#5 — API enforcement | **Partly fixed.** `ContentModReviewFixTests.cpp:718` and `ModPathTests.cpp:334,557` cover required revisions and export refusals. Browse lacks Lua compatibility information. |
| R4#6 — Dependency bounds | **Partly fixed.** `below` reaches the manifest, registry and game. `ModRegistry.cpp:884–950` checks direct version relationships only. |
| R4#7 — Platform fingerprint | **Fixed.** `NamedMods.cpp:917–976` hashes physical package contents. `ContentModCookTests.cpp:247` compares profiles and ZIP. |
| R4#8 — Collision reuse | **Fixed for the identified behavior.** Shared placement, cooked navigation, visibility and reload have coverage in `DecorationMeshCollisionTests.cpp:175,316` and `content_walkable.yml`. |
| R4#9 — Continent semantics | **Fixed in design.** `MOD_CONTINENTS.md:243–256` separates start, pedestal and MAW resolution and introduces C0. |
| R4#10 — Bake staleness | **Fixed in source.** Both pack scripts call `mod_bakes.py`, and `sync_demo_repo.sh` takes the scaffold. Public refresh remains pending. |
| R4#11 — Registry publishing | **Partly fixed.** Digest caching and count/size checks exist. Publication can still produce an index the game refuses. |
| R2#4 — Review responsibilities | **Fixed in the main design.** `MOD_REGISTRY.md`, Decisions, separates the three results. The RG2 package row still promises headless CI. |
| R4 — Stale handoff | **Not fixed.** Completed packages remain in the active queue alongside contradictory progress notes. |

## 2. New findings

### 1. Published API 1.0 examples become unloadable — blocker

I verified the local Bloodmoon 1.0.0 and 1.1.0 ZIPs against the registry SHA-256 values. Both declare maps 9673 and 9674 but supply a continent only for 9674.

`GameDataLoader.cpp:1434–1458,3679` now refuses either release. VR can restore the exact files and still leave a campaign unusable. This breaches `MOD_REGISTRY.md:85–103`.

Keep the new validation. Define an explicit compatibility migration for affected published releases, preserve their save identity, and test the original ZIPs and saves. Publish the strengthened requirement under an appropriate API revision.

### 2. Studio and registry review fixtures no longer agree — blocker

`openyamm-studio/core/Mods.cpp:5162–5220` writes only `enabled.yml` under `check_mods/`. Actual packages are listed under `extra`.

The registry's `tools/review_scenarios.py:48–70,143` requires every manifest under `check_mods/<id>/`. It exits before either gameplay review. Its test at `tests/test_registry.py:654–680` constructs the obsolete layout.

Consume Studio's actual output. Test the complete command sequence with the example, a dependency and an add-on. Remove the obsolete instructions in `REVIEW_AGENT.md:194–205`.

### 3. Registry refuses the example's music — blocker

The candidate contains `assets/music/bloodmoon_isle_moonrise.mp3`. Registry `tools/registry_lib.py:49–50,329–333` excludes MP3 and applies only the generic cap.

Implement the same location and 24 MiB rules as `engine/ModFileRules.h:48–81`. Check the actual candidate ZIP before publishing it.

### 4. VR can discard releases when the save scan is incomplete — major

`ContentModArchive.cpp:132–169` ignores directory iteration and file-status errors. An inaccessible saves directory can appear empty. Startup then prunes the archive. The publication hook at lines 248–280 also ignores unreadable saves when deciding whether to discard `.previous`.

Track scan completeness. Preserve releases or refuse destructive replacement when the scan is inconclusive. Test inaccessible directories, interrupted enumeration and unreadable saves during updates.

### 5. Archived releases are trusted by folder name — major

`ContentModArchive.cpp:339–354` selects an archive by version and fingerprint prefix. `ContentModInstaller.cpp:2111–2166` checks its structure and ID but never recomputes the saved fingerprint. `finishDiscard` at lines 789–802 also deletes another copy when that archive name exists.

A damaged archive can displace a working installation or cause deletion of the good copy. Verify the complete fingerprint before restoring or deduplicating. Test a modified archived table.

### 6. The signed index omits required Lua revisions — major

Registry `tools/registry_lib.py:676–701` and `tools/build_site.py:196–212` omit `lua_api`. `ModRegistry.cpp:755–779` classifies only content API and worlds.

Two API 1.0 builds already differ in observer revisions. Browse can recommend an update that activation refuses.

Publish required Lua versions and feature revisions per release. Apply the same compatibility predicate in Browse and activation. Assign ownership for the promised public API range.

### 7. Registry allocations do not cover the game's actual claims — major

`ContentModSelection.cpp:333–350` permits most fixed records without a declared range. Registry `tools/registry_lib.py:637–675,731–780` collects ranges and map numbers only. `build_site.py:531–537,594–607` merely warns about overlaps discovered at publication.

Two accepted releases can therefore conflict. Require ranges for published fixed claims or export actual claims from Studio. Make unresolved new conflicts block publication, including concurrent submissions.

### 8. An accepted release URL can invalidate the whole index — major

Registry `schema/entry.schema.json:51–56` and `tools/registry_lib.py:210–215` accept HTTPS addresses with explicit ports or uppercase hosts. `ModRegistry.cpp:343–346,663–698` rejects them, including secondary URLs when the mirror is valid.

Validate every emitted URL against the client grammar before signing. Run the game's parser over the candidate index before deployment.

### 9. Dependency resolution depends on traversal order — major

Registry `tools/review_fixture.py:121–138` chooses the newest release satisfying the first requirement and stops when a later requirement excludes it. A shared dependency allowing 1.x–2.x through one parent and only 1.x through another can fail despite a valid selection.

Intersect constraints before choosing versions. Record transitive dependencies too. `review_record.py:63–86` currently records direct dependencies only. Display upper bounds on the website, which still says “or newer” at `build_site.py:414`.

### 10. CI promises state isolation the Lua contract cannot establish — major

`MOD_CONTINENTS.md:257–264` prohibits writes to existing campaign variables. `ModLuaApi.yml:128–137` exposes shared map variables and numbered selectors. `ModLuaSandbox.cpp:76–96` stores private map integers in that same named-variable store.

Declare a restricted migration-compatible subset. Initially exclude scripts capable of shared-state writes and reserve private variable names at runtime. Test an otherwise eligible continent with a map-enter observer.

### 11. C0 can pass without exercising the new start semantics — major

`ScenarioRunner.cpp:3323–3347,3406–3407` reads `deathMap1` and passes continent zero. `ScenarioRuntimeDriver.cpp:741` discards the continent argument. C0 proposes one tiny map.

Give C0 distinct start and death destinations. Share the real start resolver with scenarios and assert continent identity, position and persistence after reload.

### 12. The release checklist predates the final fixtures — minor

`FINISH_PLAN.md:383–390` omits version assertions in `content_turn_based.yml:28` and `content_beacon_defeat.yml:18,48,78`. It also validates the source before the demo sync creates another ZIP.

Update all pins together. Compare the synced ZIP's digest and run the installed candidate through the release checks before creating the release.

## 3. Approach

- Replace HANDOFF's competing resume sections with one dated status table covering all three repositories, outstanding checks, release authorization and the next action.
- Freeze compatibility and recovery first. Then produce one candidate ZIP, run Y against its exact bytes, publish registry support, and release the example.
- Split Y into implementation, packaged compatibility, and platform/performance acceptance. WP9's medium estimate is obsolete. The RPC handler, 22 failing contract steps, Windows, Android and long fuzz runs need separate owners.
- Start X's generated references now. Reopen premature ticks in `MODDING_IMPLEMENTATION.md:335–340,383–387` for editor declarations and complete translation diagnostics. Assign owners to unfinished step 8 features, especially voices, projectiles, sets and cinematics.
- Use the revised five-week wave 8 estimate provisionally. Re-estimate after C0. Correct the conflicting four-week schedule and move continent-specific release criteria after implementation.

## 4. Confidence

High on release compatibility, registry integration, archive retention and planning contradictions. I checked the relevant code, tests, adjacent repositories and two digest-matched release archives. I skimmed rendering, collision internals and individual Lua bindings.

Read-only review. I did not build, run tests, launch the game or verify live deployments. DF was still changing the tree.
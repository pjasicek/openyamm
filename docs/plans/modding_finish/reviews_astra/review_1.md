# Reviewer 1 — Engine, loader and save identity

## 1. Top findings

### 1. Same-version updates can invalidate the running game's save identity — blocker

`ModsFolderState.cpp:10–20,49–61` compares version strings. `ContentModInstaller.cpp:1135–1168` replaces the installed folder immediately. The gameplay fingerprint is calculated once at startup (`NamedMods.cpp:1134–1152`).

Installing changed files under the same version leaves the restart check satisfied. Subsequent map loads can read new files while saves still record the old fingerprint.

**Fix:** Require a restart after every successful replacement of an active package, including rollback. Detect externally changed gameplay files before resuming play.

### 2. A valid selection can produce unreadable saves — blocker

`ContentModSelection.h:255` limits saved gameplay mods to 256. Selection accepts more (`ContentModSelection.cpp:691–785`). `SaveGame.cpp:6154–6176` writes the entire list but refuses to read more than 256 entries.

A campaign with 257 small gameplay mods can start and write saves it cannot reload.

**Fix:** Enforce the limit during selection and validate the record before writing any save. Test 256 and 257 packages.

### 3. Declaring a range can grant ownership of shipped records — major

`NamedMods.cpp:833–861` collects declared reservations and legacy map numbers. It does not collect every effective engine record. `MapScriptSources.cpp:405–439` grants ownership of entire declared ranges.

For example, engine award 1 exists in `assets_dev/engine/data_tables/english/awards.txt:2`. A mod can claim that number through `idRanges.awards` without appending an award. The Lua API then permits changing it. Monster bindings and MAW balance have similar range-based checks (`GameDataLoader.cpp:4799–4829`, `ContentModMaw.cpp:419–423`).

**Fix:** Reserve effective shipped identities before accepting ranges. Require ownership of actual definitions for bindings that modify existing records.

### 4. Attaching a route can delete a shipped destination — major

`ContentModTables.cpp:1083–1098` treats zero as an empty attachment slot. Transport location zero is real. `house_rules.txt:289` gives stable 1 destinations `0,2,3,15`. `transport_locations.txt:2` defines destination zero. `HouseTable.cpp:1535–1548` accepts it.

An attachment replaces a valid route on an already full stable.

**Fix:** Define empty values per slot group. Add a regression test using the shipped stable and its four distinct destinations.

### 5. Cross-mod references are inconsistently checked — major

The composer checks ownership of the attachment target (`ContentModTables.cpp:1039–1045`). It accepts the attached number after checking its numeric bounds. Hand-ins check item existence (`GameDataLoader.cpp:1352–1358`). Entrance destinations check map existence (`:2820–2845`). Encounter families check existence (`:2143–2154`).

These paths can reference another enabled mod without declaring it. Monster drops already enforce the stronger rule (`:2073–2088`).

**Fix:** Resolve every typed reference against its defining owner and the referencing mod's direct requirements. Test each reference with its provider present, absent and present without `requires`.

### 6. Script preflight can accept a combination that loses handlers in play — major

`MapScriptSources.cpp:557–615` tests scripts individually. `GameDataLoader.cpp:2439–2481` checks only selected combinations of map events. The generated global topics and all global chunks first meet during map loading (`:9350–9387`).

`ScriptedEventProgram.cpp:847–891` removes a failing chunk and retries. Two individually valid scripts can therefore leave a mod's tables active while its quest handlers disappear.

**Fix:** Preflight the combined global program and each affected map's complete registration set. Treat registration conflicts as selection failures. Keep runtime handler isolation for errors that genuinely depend on gameplay.

### 7. The first hand-in cannot be patched — major

Hand-ins start with an empty table (`GameDataLoader.cpp:1317–1321`). Their descriptor declares header row zero and permits patches (`ContentModTableCatalog.cpp:731–737`). `ContentTableComposer.cpp:241–245,295–299` excludes that row from patch lookup.

Consequently, a dependent mod cannot patch the first appended hand-in. An unrelated earlier hand-in can make the same patch succeed.

**Fix:** Represent headerless tables explicitly. Test patching the first and second hand-ins across two mods.

### 8. Patches lose field ownership downstream — major

`ContentModCharacters.cpp:55–75,118–166` attributes an entire character to its last field writer. A mod changing an unrelated field can make the original mod's portrait prefix fail validation. Patched shipped rows also contribute their new values to the supposedly shipped layer and prefix sets.

`ContentModHandIns.cpp:194–201,245–258` retains the original record owner for generated messages after another mod patches their text.

**Fix:** Preserve the original definition owner and resolve each changed field through its own provenance. Build reusable shipped-art sets before applying patches.

### 9. Installation can publish an incomplete package — major

`ContentModInstaller.cpp:835–964` checks declared tables and map files but never checks every declared script and binding. Installation publishes the folder after this reader succeeds (`:1129–1155`). Private mounting catches missing files later (`AssetFileSystem.cpp:550–579`), potentially disabling the entire content selection.

**Fix:** Validate every declared file during staging using the same file enumeration as mounting. Test missing scripts and bindings during an update and verify the installed version remains intact.

### 10. Interrupted updates can leave an enabled mod missing — major

`ContentModInstaller.cpp:1142–1168` deletes the previous backup, renames the installed folder away, then publishes the new folder. A process interruption between those renames leaves no installed folder. Restore errors are ignored.

`NamedModsTests.cpp:1570–1596` tests abandoned staging before publication. It misses the critical interruption window.

**Fix:** Recover interrupted publication at startup. Test interruption after each rename, including rollback, and report failed restoration explicitly.

### 11. Map additions silently disappear without scene YAML — major

`MapAssetLoader.cpp:4866–4898,5334–5391` applies additions only inside the scene-YAML branches. Legacy companion loading at `:5017,5420` skips them. New mod maps may omit scene YAML (`NAMED_MODS.md:265–270`).

A dependent mod's entrance, chest or actor can pass preflight and never appear.

**Fix:** Reject unsupported targets during preflight or apply additions to the common constructed map state. Verify both indoor and outdoor cases.

### 12. Empty selections still allocate an indoor geometry cache — minor

`GameDataLoader.cpp:9203` always supplies a non-null additions pointer. `MapAssetLoader.cpp:5383–5386,4435` consequently constructs an `IndoorFaceGeometryCache` even for an empty list. `IndoorGeometryUtils.cpp:919–924` allocates three arrays sized by face count.

**Fix:** Skip addition processing for empty sets. Also skip the full item-row scan in `GameDataLoader.cpp:1658–1698` when there are no added items.

## 2. Approach

- Make one resolved selection responsible for definitions, reservations, references and field ownership. Several loaders currently reconstruct these independently.
- Keep fixed numeric IDs as decided. Distinguish reserving unused numbers from permission to change existing records.
- Use the actual composed script programs for registration checks. Individual syntax checks remain useful diagnostics.
- Share activation validation between the game and scenarios. `ScenarioRunner.cpp:14990–15001` clears failed content without the game's private-mount cleanup or sky validation.
- Keep strict save matching. Updates, removal, reorder, renamed maps and changed ranges correctly require the original gameplay selection under the current policy.
- `ContentModSelection.cpp:996–1001` ignores saved assignments when mod lists match. Reject unexpected assignments while symbolic allocation remains deferred, then compare resolved bindings when introduced.
- Include disabled installed packages in performance measurements. `NamedMods.cpp:578–624` reads their folders and tables, and `GameApplication.cpp:17406–17414` repeats discovery when checking restart state.

## 3. Missing from every plan

- **Recovering an exact campaign configuration after multiple updates.** One rollback slot cannot support several campaigns requiring different releases. Provide a saved-selection export and a way to restore matching archived packages and order.
- **Compatibility testing across independently released mods.** Maintain fixtures where one mod patches another's records, a third supersedes those patches, and dependencies change between releases.
- **A published-ID retirement check.** The design mentions tombstones. Add an automated comparison against previous releases that catches reassignment of retired IDs to unrelated content.

## 4. Confidence

High for the save limits, restart detection, transport regression, headerless patch failure, installation sequence and empty-map allocation. I traced these through their callers and consumers.

I reviewed map composition, MAW, translations and script integration selectively. I did not exhaustively audit every table field or binding.

This was a read-only review. I ran no builds, tests or game sessions. Runtime costs remain unmeasured.
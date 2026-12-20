## 1. First-round findings in my area

| Finding | Verdict and evidence |
|---|---|
| R2#1, R5#1 — hidden test failures | **Fixed.** `build_all.sh` retains the test exit status, `unit_shards.sh` requires twelve successful exits, and `full_check.sh` propagates failures. |
| R2#2, R3#1, R4#4 — translation listings | **Fixed for ordinary packages.** Registry fixtures cover both listing forms. `ContentModLifecycleTests.cpp:439–514` checks installation and mounting. `NamedMods.cpp:561–570` excludes listing assets. |
| R2#3 — Lua reference | **Fixed.** `REVIEW_AGENT.md:104–111` names the contract and `--mod`. `review_record.py:55–60` records its revision and digest. |
| R2#4 — automated versus manual review | **Partly fixed.** `MOD_REGISTRY.md:179–197` and the review schema separate the three results. The actual workflow has a circular prerequisite, finding 1. |
| R2#5, R5#5 — save and reload | **Partly fixed.** Studio generates both and checks the result at `Mods.cpp:5186–5193`. The registry cannot consume that scenario. |
| R2#6, R3#6 — review dependencies | **Made worse at integration.** Studio and the registry each assemble dependencies, but their new fixture layouts disagree. |
| R2#7, R5#12 — reproducible reader checks | **Fixed in tooling.** `make_seeds.py`, `FuzzSave.cpp:20–21`, the music corpus and the release criterion in `tests/fuzz/README.md` address reproducibility. Long runs remain with Y. |
| R2#8 — update messages | **Fixed.** `ModRegistryClient.cpp:315–325`, `ModsPageText.cpp:254–266` and `registry_install.yml` distinguish both retained states. |
| R2#9, R1#10, R5#3 — interrupted publication | **Partly fixed.** Lifecycle and archive tests cover install, rollback and restore rename boundaries. Removal recovery remains incomplete. |
| R2#10 — Windows transport | **Not fixed yet.** Explicitly assigned to Y in `FINISH_PLAN.md:239`. |
| R2#11 — snapshot presented as live | **Fixed.** `ModRegistryTests.cpp:139,203` separates the snapshot and publication cases. `mod_registry_publication_check.sh` invokes the latter. |
| R1#9 — incomplete staged package | **Fixed for declared files.** `ContentModInstaller.cpp:1485–1493,1708–1718` checks the shared enumeration before publication. |
| R1#6 — combined script preflight | **Fixed in the reviewed path.** `GameDataLoader.cpp:2688–2798` constructs combined global and map programs. Regression coverage starts at `ContentModReviewFixTests.cpp:495`. |
| R3#3, R4#2 — registry allocations | **Partly fixed.** All releases contribute ranges and map numbers. Publication still permits overlaps. |
| R4#3 — older campaigns | **Partly fixed.** The archive and exact-download path exist. Retention and restoration have remaining correctness problems. |
| R4#5 — Lua compatibility | **Fixed at activation.** `ContentModSelection.cpp:728–765` checks versions and feature revisions. Browse lacks these facts. |
| R4#6 — dependency bounds | **Partly fixed.** Index parsing and direct dependency previews work. The review resolver can reject a compatible set. |
| R4#7 — platform fingerprints | **Fixed.** `ContentModCookTests.cpp:247–285` compares desktop, Android and release contents. |
| R4#11 — publication cost and limits | **Partly fixed.** Digest caching and count limits exist. Client URL compatibility remains unchecked. |

## 2. New findings

Registry paths below refer to `/home/pjasicek/github/openyamm-mods`.

### 1. Every ordinary submission fails before review — blocker

`.github/workflows/check.yml:39–44` runs all tests against the pull request. `tests/test_registry.py:754–755` requires every release already to have a passing review or exemption. `REVIEW_AGENT.md:36–37` reviews only successful checks.

The first check therefore fails before the reviewer can create the record. Run the repository-wide completeness assertion on main and publication. Keep the pending-record behavior tested at `test_registry.py:462–466` for submissions.

### 2. The review scenario helper cannot read Studio's output — blocker

`openyamm-studio/core/Mods.cpp:5169–5178,5201–5220` writes `check_mods/enabled.yml` and supplies actual mod folders through `mods.extra`. Registry `review_scenarios.py:48–70,143` reads every manifest beneath `check_mods`. Those files are absent.

This stops both gameplay reviews, including a standalone mod. The translation workaround also omits the candidate from the target's generated scenario. Consume `mods.extra`, pass the original review fixture explicitly, and test actual Studio output.

### 3. Bloodmoon Isle's new music prevents publication — blocker

Registry `tools/registry_lib.py:49–50,329–334` refuses MP3. The example declares `bloodmoon_isle_moonrise` in `tables/music.yml:4` and ships its track. `engine/ModFileRules.h:28–29,70–81` permits it.

Implement the same folder and 24 MiB rules in the registry, update `CONTRIBUTING.md:25`, and include an MP3 in the registry ZIP fixture.

### 4. Incomplete save scans can discard irreplaceable releases — major

`ContentModArchive.cpp:137–170` ignores directory iteration and file-status errors. Pruning checks only `unreadable`. The displacement hook at lines 256–274 ignores even that list. An unsuccessful read can therefore appear to establish that no campaign needs a release.

Track scan completeness. Suspend pruning and preserve displaced releases whenever the scan is incomplete. Test unavailable directories and unreadable saves during updates.

### 5. Archived releases lack the full restore check — major

`ContentModArchive.cpp:339–355` selects an archive entry by version and fingerprint prefix. `ContentModInstaller.cpp:2140–2159` checks its manifest and package structure. The full fingerprint comparison at `ContentModArchive.cpp:417–432` applies only to downloads.

A damaged archived copy can replace a working installation and still leave the save unloadable. Compare the archived folder's full fingerprint with the save before publishing it.

### 6. Interrupted removal loses rollback state — major

`ContentModInstaller.cpp:1853–1886` disables the mod and moves its previous release aside before completing removal. Recovery at lines 971–999 reports an unfinished removal but sends that previous release through normal discard processing.

An interrupted removal can leave the mod installed, disabled and without its rollback copy. Journal the original enabled state and restore the previous folder when removal did not finish. Add removal interruption tests.

### 7. Mirroring precedes the review gate — major

`tools/publish_prepare.py:217–239` creates public mirror releases and discussions. Only the subsequent `build_site.py:496–500` checks `missing_reviews`.

A failed publication can already have redistributed a release lacking its required record. Check review completeness before the first public write, retaining the build check.

### 8. Allocation conflicts survive publication — major

`registry_lib.py:806–832` skips comparison when the published allocation list is unavailable. `build_site.py:531–537,594–607` recomputes overlaps from the complete registry but emits warnings only.

Two submissions checked against the same earlier allocation list can both publish conflicting ranges. Reject newly introduced overlaps against the complete proposed registry before publication.

### 9. Compatible dependency sets can fail review — major

`review_fixture.py:124–135` picks the newest matching dependency on first encounter and never revisits that choice. Two requirements of `>=1` and `>=1,<2` can fail when both 1.5 and 2.0 exist.

Resolve the combined constraints and reconsider earlier choices when necessary. Test both traversal orders. Record transitive dependency versions too, since `review_record.py:63–86` records only immediate requirements.

### 10. Download cancellation can be forgotten — major

`LoadGameScreen.cpp:2331–2338` offers cancellation immediately. Registry refresh uses `m_stopping` at `ModRegistryClient.cpp:523`, while `startInstall` clears `m_cancelInstall` at line 768.

Cancelling during refresh can still lead to installation. Give the restore operation a cancellation state that persists across refresh and every release. Check it before starting each publication.

### 11. The file picker skips affected-save confirmation — major

`ModsScreen.cpp:2714–2717` sends the selected ZIP directly to `install`. Only `requestUpdate` at lines 2737–2756 checks affected saves for local updates.

Selecting a replacement ZIP through the file picker can silently change the release a campaign needs. Route replacements through the same confirmation, including downgrades and same-version replacements.

### 12. The publisher accepts URLs the game cannot parse — major

Registry `schema/entry.schema.json` permits HTTPS release URLs with an explicit port or uppercase hostname. `ModRegistry.cpp:663–698` rejects both. `registry_lib.py:837–864` checks URL counts only.

One otherwise valid release can make the entire published index unreadable. Apply the client's URL grammar before publication and add shared acceptance fixtures.

## 3. Approach

- Exercise the complete submission workflow twice, before and after the review record is added.
- Use actual Studio-generated scenarios in registry integration tests.
- Share package acceptance fixtures across the registry, Studio and installer.
- Distinguish an incomplete save scan from a successful scan finding no matching saves.
- Validate the complete proposed catalogue before creating public releases.

## 4. Confidence

High confidence in the workflow contradiction, scenario incompatibility, MP3 refusal and archive lifecycle findings. I traced the download version selection, checksum comparison, redirect checks, listing mounts, cache and store conditions. I also reviewed the music decoder, loading-picture ownership and Lua contract changes.

Read-only review. I ran no builds, tests, game sessions or live deployments. I did not assess exploitability, hostile journal or archive inputs, race attacks, or cache-poisoning techniques.
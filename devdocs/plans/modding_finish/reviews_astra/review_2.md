# Reviewer 2 — Security and the registry

## 1. Top findings

**1. The release check can pass with failing unit tests — blocker**

`devdocs/plans/modding_finish/scripts/build_all.sh:15` pipes the focused tests through `tail` without `pipefail`. `unit_shards.sh:16–25` records failure codes but does not propagate them. `full_check.sh:15–16` continues to scenarios regardless.

A successful overall command therefore cannot certify the reader, Lua or registry tests. Preserve each test process's exit status, aggregate all shard failures and return failure from the full check. Test the wrapper with an intentionally failing test.

**2. Translation add-ons cannot satisfy registry and installer rules — major**

The registry's `REVIEW_AGENT.md:38` explicitly admits translation add-ons. Its `tools/registry_lib.py:443–446,507–508` requires `listing.yml` for every release. The game's `game/content/ContentModInstaller.cpp:961–1006` accepts only the manifest and PO catalogues for an add-on.

An author cannot produce a ZIP satisfying both contracts. Give translation add-ons a registry listing derived from their target and language, preserving the game's restricted package format. Add an end-to-end translation submission fixture.

**3. The review instructions use the wrong Lua reference — major**

Registry `REVIEW_AGENT.md:70–73` directs reviewers to `MOD_LUA_API.md` and `oymap event-functions`. The former includes proposed and internal functions. `openyamm-studio/cli/main.cpp:132–134` distinguishes the general catalogue from `event-functions --mod`.

Reviewers can reach inconsistent verdicts about supported calls. Make `game/events/ModLuaApi.yml` and `oymap event-functions --mod` authoritative throughout the review instructions. Record the API revision reviewed.

**4. The registry promises automated checks that actually require a separate review — major**

`devdocs/plans/MOD_REGISTRY.md:51–55,176–183` assigns Studio validation and headless gameplay to pull-request CI. Registry `.github/workflows/check.yml:35–40` runs the Python entry check. `CONTRIBUTING.md:39–46` explicitly assigns gameplay to the reviewer.

A green registry check establishes less than the plan claims. Update the plan and define separate recorded results for package validation, Studio validation and gameplay review.

**5. The generated review scenario omits mandatory save/load coverage — major**

Registry `REVIEW_AGENT.md:86–90` requires a save and reload. `openyamm-studio/core/Mods.cpp:3698–3739` generates map loads and assertions only. `tests/scenarios/mods/check_template.yml:16–28` ends the same way.

Following the generated scenario alone leaves a release requirement untested. Generate a save, reload and post-load assertion. Exercise that generated scenario under Standard and MAW.

**6. The review procedure has incompatible dependency layouts — major**

Registry `REVIEW_AGENT.md:54–56,81–95` unpacks the candidate separately and passes a registry mods folder to `mod check`. Studio resolves dependencies from that supplied folder during checking, but the generated scenario uses the candidate's parent directory. Staging also searches beside the candidate.

Evidence in `openyamm-studio/core/Mods.cpp:3324–3332,3727–3729,3753–3769`.

A dependent mod can pass structural checking and then fail staging or gameplay because its dependencies disappeared from the review fixture. Prepare one isolated fixture containing the candidate and the selected dependency versions. Use it throughout.

**7. Reader hardening lacks reproducible completion evidence — major**

`devdocs/modding/SECURITY.md:58–64` requires a committed seed and at least ten minutes of ASan fuzzing for each new reader. `HANDOFF.md:94–99` reports runs of seven to fourteen minutes. `tests/fuzz/README.md:36–40` places several seeds and required companion data in local output directories.

The planned longer run is useful. Make its results a release criterion and provide reproducible seed generation for a clean checkout. Record duration, target, corpus revision and outcome separately.

**8. The update messages disagree about activation — major**

`game/mods/ModRegistryConsole.cpp:178–180` says every installation stays off, including updates. `game/ui/screens/ModsScreen.cpp:2462–2467` tells every updating player that the new version loads at next start. `tests/NamedModsTests.cpp:1533–1563` establishes that updates preserve enabled state.

Both messages can mislead players. Report the actual retained state. Extend `registry_install.yml` to cover updating an enabled mod and a disabled one.

**9. The interrupted-install test proves a narrower guarantee than documented — major**

`devdocs/NAMED_MODS.md:514–519` promises that an interrupted installation leaves the installed folder unchanged. `tests/NamedModsTests.cpp:1570–1600` constructs leftover staging data and exercises a validation refusal.

That establishes recovery from abandoned staging. It does not establish the entire documented interruption guarantee. Add publication and rollback interruption tests with restart verification. Document the precise recovery contract they establish.

**10. Windows registry transport has no runtime acceptance check — major**

`devdocs/plans/MOD_REGISTRY.md:272–278` explicitly records that WinHTTP received a syntax check only. The registry scenario uses local fixtures. Package Y's release checklist does not explicitly require Windows registry transport testing.

Add a Windows release-build acceptance run covering refresh, installation, update, offline browsing and recovery from an unsuccessful download.

**11. Registry tests can give a misleading impression of live verification — minor**

`tests/ModRegistryTests.cpp:133–176` calls a stored snapshot the live index. The comparison against the registry repository's public key returns early when the sibling checkout is absent.

Keep the deterministic fixture tests. Label them as snapshots and add a separate publication acceptance check using the current registry output and the release game's verifier.

## 2. Approach

- Treat the installer, Studio and registry as three consumers of one published package contract. Maintain shared acceptance fixtures.
- Separate automated package checks from the gameplay review. Publish exactly which checks passed.
- Keep the user's delegated merge and publication decision. Record the reviewed release, test results and corresponding deployment together.
- Make the release checklist enforce the documented guarantees. A handoff note describing unfinished verification needs an owner and completion criterion.
- Maintain one authoritative Lua contract. Generate review-facing references from it.
- Track desktop platform acceptance separately from deterministic, offline unit tests.

## 3. Missing from every plan

- A registry-specific signing-key rotation and recovery procedure, including compatibility expectations for older game releases.
- A release withdrawal procedure covering the catalogue, mirror, installed copies, affected saves and player communication. The existing takedown paragraph covers redistribution only.
- A durable review record identifying the game version, Studio version, reviewed package hash, dependency versions and test results.
- A periodic registry recovery exercise using preserved signed catalogue data and release fixtures.
- A clean-checkout acceptance test for the full submission, review and installation workflow, including a dependent mod and a translation add-on.

## 4. Confidence

High confidence in the documented contract mismatches, test-wrapper exit handling, scenario generation and review fixture layout. I checked the relevant source, tests, registry workflow declarations and review instructions.

I did not conduct exploit discovery or establish the sandbox's resistance to hostile inputs. The read-only brief precluded builds and runtime tests. Live GitHub environment settings and deployment approvals remain unverified.
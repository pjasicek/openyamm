# Content mods: hand-off

Finishing format 2 content mods, the example mod (Bloodmoon Isle) and the mod registry. This page is where a later
session starts. The status table below is the only "resume here": the sections after it are reference.

## Status (2026-12-20, 23:00)

Nothing in the core repository is committed (the user commits). The registry (6fa999a) and the demo repository
(fef36ab, v1.1.1) are pushed and clean. Every package up to SP3 is done and the combined tree is green (22:10: build, 12 unit shards, every
mods scenario, `l10n.py extract`, `update`, `check`; Studio 629/629 and registry 72/72 by their last packages).
**Released:** the registry tooling and the example's 1.1.1 are live (row below). The game release with format 2 follows
separately (the user, after 2026-12-20); released v3.26 has no format 2 support, so no player game reads these mods yet.

| Package | State | Where |
|---|---|---|
| A-W, Z, BF, SF, MF, MC, RM, RG1-RG5 | done | FINISH_PLAN hand-over notes |
| MT texture cooking, DM walkable decorations | done; 1.1.1 release steps left (below) | `paused/MT_STATE.md`, `paused/DM_STATE.md` |
| RX registry fixes | done in the clone, unpushed; `below` and the review fixture's bounds added by the orchestrator | `paused/RX_STATE.md` |
| EF-A, EF-B, SP, RT, MA, VR | done (first-round review fixes; mod music, loading pictures, ambient sounds; versions a save needs) | FINISH_PLAN notes "... done" |
| DF small fixes (continent of every new map, Lua `map_enter` cause, contract additions, installer cap per type, ZIP contents, `engine.pot`) | done: a new map without a row takes its world start continent; published 1.1.0 verified | "DF done" note |
| RX2 registry blockers of round 2 | done (72 registry tests; real Studio scenarios ran in the game) | `paused/RX_STATE.md` "RX2" |
| EF2-L lifecycle fixes of round 2 (archive, restore, removal journal, restart detection, confirmations) | done (a running game refuses to replace an active mod; whole-set restore journal) | "EF2-L done" note |
| EF2-D data fixes of round 2 (script-only preflight, one file inventory, world-owned ids, typed references, disabled-package cost) | done (range rule: added records must sit in declared ranges) | FINDINGS round 2 |
| SP2 modder-path fixes of round 2 (release audit provenance, add-on translations, mounts, updates, loading PNG freshness, sound check, docs) | done (release ZIP passes the strict audit; add-on translations from the target) | "SP2 done" note |
| RT2 test fixes of round 2 (isolated user data, turn queue, quest markers, model scan, new-game cause) | done (each scenario run has its own user data; it found a journal bug, fixed by the orchestrator: an added `quests` row now requires its own QBit, in `completeAddedRow`, test in `ContentModFormatTests.cpp`) | "RT2 done" note |
| EX: the example also shows walkable decorations, `evt.AskQuestion`, PlayerBit and the arrival cause | done (ruined arch 5002 on Evenmorn, altar question and player bit 51520, landing line) | "EX done" note |
| SP3: Studio places a mod's own decorations (mount) and the audit runs the mod's map-bound scripts | done (`staged_mods.yml` in the mount; 629 Studio tests) | "SP3 done" note |
| 1.1.1 release of the example | **done 2026-12-20 22:55**: registry tooling pushed (52fc854); demo fef36ab, GitHub release v1.1.1 (sha256 7c074fbb…43c9, with `lua_api`); issue 8 → PR 9 reviewed per REVIEW_AGENT.md (record `reviews/bloodmoon_isle/1.1.1.yml`), merged 6fa999a, publish 50682621402 approved and passed; live index, mirror ZIP, allocations and page verified | — |
| X docs, Y release criteria | after the release | FINISH_PLAN rows X, Y and FINDINGS (both rounds) |
| Wave 8 continents (CA, C0, CB-CI) | after X | MOD_CONTINENTS.md, about five agent-weeks, re-estimated after C0 |

Checks: `scripts/full_check.sh` (build, focused tests, 12 unit shards, every mods scenario; each run logs to its own
folder under `output/modding_finish_checks/`), Studio's `oymap_tests`, the registry's
`python3 -m unittest discover -s ~/github/openyamm-mods/tests`. A third Astra round (`reviews_astra_2/run_reviews.sh`
with a new folder) is worth running after the release hold lifts.

**1.1.1 release steps** (after every row above it is done; S4#12):
1. Bump `mod.yml` to 1.1.1 and every version pin at once: `grep -rn '1\.1\.0' tests/scenarios/mods/ examples/mods/bloodmoon_isle/`
   (at least bloodmoon_isle, check_template, content_maw, content_two_mods(_order), content_turn_based,
   content_beacon_defeat and the example README).
2. `tools/cook_mod.py` on the example; every mods scenario; `oymap mod check` clean, strict audit clean.
3. `oymap mod zip` twice, equal SHA-256; run `sync_demo_repo.sh`, build the ZIP again from the synced demo repository
   and compare its SHA-256; install that exact ZIP into a scratch mods folder and run the review procedure on it
   (`REVIEW_AGENT.md`, registry tools) before anything is published.
4. Commit and push the demo repository (the user is the sole author), `gh release` v1.1.1 with notes (Android cooking,
   music, loading picture, ambient sounds, continent rows, Vela's portrait, W's bake), `tools/mod_submit.py`.
5. Review per `REVIEW_AGENT.md` (delegated by the user), merge, approve the publish deployment, watch the first
   publish with records and the cache.

Smaller open items: run `tools/l10n.py update` once after the last package (EF2-L appended 14 texts to `engine.pot` by hand); the affected-saves text lists same-named saves twice; Studio's RPC contract suite fails 22 steps with the older binary too (re-record); the user's
checks: Android release APK with the mod, frame rate with walkable decorations on a quiet machine.

## Read first, in this order

1. This page.
2. [FINISH_PLAN.md](FINISH_PLAN.md): the decisions, the package table (waves 0-7, registry packages RG1-RG5, and the
   later packages MF, MC, RM), "Settled with the user", and **"Hand-over notes from finished packages"**: every note
   addressed to a remaining package (Q, R, S, T, U, V, W, X, Y, RG3) is there.
3. [AGENT_BRIEF.md](AGENT_BRIEF.md): the brief every implementing agent gets (ownership, build lock, shell rules,
   done criteria, report format). Launch each package's agent with it and with its row and notes.
4. When a package needs detail: [REVIEW_ENGINE.md](REVIEW_ENGINE.md), [REVIEW_CONTENT.md](REVIEW_CONTENT.md),
   [REVIEW_DOCS.md](REVIEW_DOCS.md), [MAW_MOD_AUDIT.md](MAW_MOD_AUDIT.md), [../MOD_REGISTRY.md](../MOD_REGISTRY.md),
   [../MODDING_IMPLEMENTATION.md](../MODDING_IMPLEMENTATION.md) (the original plan; its "As built" notes).

The modders' side is [devdocs/modding/README.md](../../modding/README.md), the single root a modder's agent starts
from; `AGENTS.md` and `README.md` point at it. Its "Not yet" list names the package that adds each missing feature:
keep it true as packages land.

## State at the checkpoint

*Historical (the first pause, 2026-12-20 noon).*

**Nothing in the core repository is committed.** The user commits; never stage or commit (AGENTS.md rules). The two
GitHub repositories below are committed and pushed.

Checks on the combined tree at the checkpoint: see "Last full check" at the bottom.

Done (details in FINISH_PLAN.md's hand-over notes):

| Package | What |
|---|---|
| A | Lua sandbox for event scripts: no code loading, instruction cap |
| B | Format envelope: id limits, `bindings:`, `ContentModIdMaxLength` 48, descriptors |
| C | The example rebuilds from a clean clone; Studio's outdoor materials script fixed |
| D | No private paths in the scripts the modding pages link |
| E | `tools/install_model.py --mod` cooks models into a mod |
| F | Paperdoll bench in `tools/paperdoll_bench/` with its generator |
| G | Hand-in check and take through one plan; quest markers; `_ModText`; kill hook `group` |
| H | Loader wiring: additions on mod maps, NoRandom mod items, item_effects, kill_credits, B15 |
| I | `oymap mod check/stage/pot/enable/disable/install --rollback`, the shared installer, `pack` keeps hand-written files |
| J | Sky themes from a mod for its own maps |
| K | Scenario docs for mods; `tools/run_game.py --mods <folder>` |
| L | Mods page mockups (artifact https://claude.ai/artifact/X5zer3qYTK88jnpVTSZzrT) |
| M | Monsters: stats, descriptors, drops, models, sounds, relations, modifiers, shields |
| N | Per-mod translations, `_ModText` translated, add-ons in play |
| O | Mod sounds and decorations; NoRandom items out of shop stock |
| P | The game's Mods screen (own main menu row, restart flow, Example badge, registry link), save version 237 with mods in the summary |
| Z | File reader hardening: one allowed-type list and caps (`engine/ModFileRules.h`), bounds checks in every reader a mod reaches, 16 fuzz targets (`tests/fuzz/`), `devdocs/modding/SECURITY.md` |
| MF | Modder flow: the cold-start root, `oymap mod new/zip`, `tools/mod_submit.py`, the demo repository as a template |
| MC | Ten `finish.*` map audit rules; `devdocs/modding/MAP_FINISHING.md` |
| RM | Mod content under MAW (items, artifacts, relics, maps, monsters); `RULESETS_MAW.md`; MAW handoff section 0.9 |
| RG1, RG2 | `listing.yml`; the registry, its CI, website, signing and the demo's releases |
| RG4, RG5 (site halves) | Likes and downloads in the index; giscus comments and likes on the mod pages |

## What is left, in order

*Historical (written at the second pause): the status table at the top supersedes the order below. Kept for the
descriptions of X, Y, the follow-ups and wave 8.*

Respect the file ownership rules in FINISH_PLAN.md, at most three agents with heavy jobs, and run the full check
(below) after each wave. Done since the checkpoint (hand-over notes in FINISH_PLAN.md): Q, R, S, T, U, V, W, BF, SF,
RG3 (the Browse tab) and Z (the BMP header checks, in BF). Bloodmoon Isle 1.1.0 is published.

1. **Paused mid-way (finish first; see "Resume here" above and `paused/`):**
   - **MT** mod texture cooking for desktop and Android (FINISH_PLAN "MT"); also the scaffold's `pack.sh` (stage,
     cook and W's bake staleness step), a platform-independent save fingerprint (review R4#7), and the example's
     1.1.1 release (with W's bake and Vela's portrait), not yet made; once submitted, review it per the registry flow
     below.
   - **RX** registry fixes (paused/RX_STATE.md).
   - **DM** walkable decorations outdoors (FINISH_PLAN "DM"), told to reuse Studio's `OutdoorDecorationCollision`
     and cover cooked navigation (review R4#8).
2. **Review fixes** from the five Astra reviews: verdicts, owners and evidence in
   [reviews_astra/FINDINGS.md](reviews_astra/FINDINGS.md); packages in FINISH_PLAN.md "Review fixes".
   - **EF Engine fixes** (after MT, which touches the installer and fingerprints): restart after any replacement,
     the 256-mod and save-size limits, shipped records inside declared ranges, attach slot 0, cross-mod references,
     combined script preflight, headerless patch, field provenance, full staging validation, interrupted install
     recovery, additions without scene YAML, no allocation for empty sets, update messages, API revision and
     dependency ranges.
   - **SP Studio and modder path**: overlays on a required mod's map, allocation of used domains only, map numbers
     from `map_stats`, repack ownership of copied outputs, review scenario with dependencies and save/load, the docs'
     commands, `.gitattributes` in the scaffold, the example's audit gate, art-pass prerequisites, version before
     tests and the zip size cap.
   - **RX Registry**: translation add-on listings (with EF's installer half), the Lua reference, the review procedure
     under Standard and MAW, a registry-wide allocation list, cached publishing and client limits.
   - **RT Test hardening**: assertions on real outcomes, refusal reasons, co-op refusal, stock-game regressions,
     Lloyd's Beacon, death and turn-based combat on mod maps, observer counters across restart, reproducible fuzz
     seeds.
3. **X Docs** (the notes addressed to X, plus SP's doc fixes if SP leaves any) and **Y Release and hand-off** (the
   release-cooked test, an RPC handler for check, the release criteria of MODDING_IMPLEMENTATION.md, co-op `run.sh`
   with and without `COOP_LINE`, a Windows registry transport run, the long fuzz run as a criterion, Android
   lifecycle with a release APK after asking the user).
4. **Smaller follow-ups** (schedule where they fit):
   - MAW extras from RM's audit: mod halberds, a regeneration column in `item_effects`, special powers for mod
     artifacts, mod maps in the dimension pool (about 2-3 days together).
   - MC: teach `finish.monster_off_floor` which monsters fly and `finish.water` which live in water.
   - From V: `oymap edit` reads no mount (edits naming mod monsters need `--allow-issues`).
   - **A long fuzz run** when the PC is otherwise idle: each target 30-60 minutes with `-fork=24` (libFuzzer spreads
     one target over 24 workers; the checkpoint runs were 7-14 minutes on one core each). Build per
     `tests/fuzz/README.md`, then for each target, e.g.
     `tools/heavy.sh 24 build-fuzz/tests/fuzz/openyamm_fuzz_blv -fork=24 -max_total_time=3600 -rss_limit_mb=3072
     -malloc_limit_mb=2048 -timeout=10 -artifact_prefix=output/fuzz_work/blv- output/fuzz_work/blv
     tests/fuzz/corpus/blv`. Any crash: fix, keep the input in `tests/fuzz/regressions/`, add the regression case.
5. **Wave 8, continents from mods** (user, 2026-12-20): packages CA-CI in [MOD_CONTINENTS.md](MOD_CONTINENTS.md),
   order in FINISH_PLAN.md "Wave 8". The reviews changed two things first: CI (joining a game in progress) needs
   eligibility by saved-state compatibility, since an addition on a visited map resets its saved state; and a
   minimal continent fixture (start, death, MAW bank, reload) comes before CG's example. Re-estimate after it.

Deferred by decision (FINISH_PLAN "Settled with the user"): buildings on shipped outdoor maps, symbolic ids, co-op
with content mods, saved deferred Lua text. Later work the reviews found and no plan covers (profiles, withdrawal,
key rotation, review records, ...): the end of reviews_astra/FINDINGS.md.

## Outside the repository

- **Registry** https://github.com/pjasicek/openyamm-mods (public; local clone `~/github/openyamm-mods`), served at
  https://mods.jasicek.net/ (GitHub Pages, HTTPS enforced; DNS `mods CNAME pjasicek.github.io` at WEDOS).
  Workflows: `check.yml` (pull requests, no secrets), `submission.yml` (issue form bot), `publish.yml` (mirror, build,
  sign in the `publish` environment, deploy), `comments.yml` (likes and comments hourly). giscus app installed;
  discussion category `Mods` is open-ended (CI cannot post in an announcement category; it cannot move a discussion
  either, so move strays with the owner's `gh`).
- **Demo** https://github.com/pjasicek/openyamm-mod-bloodmoon-isle: template repository, releases v1.0.0 and v1.0.1
  (both in the index; v1.0.1 is `example: true`). `examples/mods/bloodmoon_isle/sync_demo_repo.sh` refreshes it.
- **Index signing key**: slot 3, public key in the registry's `keys/mod_registry_ed25519.pub`, private key in
  `~/openyamm-keys/mod_registry_ed25519` and the `publish` environment's secret. Never print it.
- **Reviews**: the user delegated them (2026-12-20). On "review pending mods" the agent follows the registry's
  `REVIEW_AGENT.md` end to end with the user's `gh`: admission, security read, tests (also under MAW), verdict,
  merge, and approving the `publish` deployment of its own merge.
- **Lobby VM** (`ubuntu@oylobby.jasicek.net`): a ratings service was deployed and removed the same day; the VM is back
  to ssh and the lobby only. The Oracle security list still has an ingress rule for TCP 443, harmless (nothing
  listens, the VM's firewall rejects it); the user may delete it.

## Checks

Scripts (logs in `output/modding_finish_checks/`):

- `bash devdocs/plans/modding_finish/scripts/full_check.sh`: build under the lock, the focused mod tests, the 12
  unit-test shards, every `tests/scenarios/mods/*.yml`.
- `scripts/one_scenario.sh <scenario>`, `scripts/build_all.sh`, `scripts/unit_shards.sh`, `scripts/mod_scenarios.sh`.
- Studio: `openyamm-studio/build.sh` under the same lock, then its `oymap_tests`.

### Last full check

2026-12-20, after every package above had finished: the build, the focused mod tests (220 of 220), the 12 unit-test
shards (3895 cases, all 12 shards exit 0) and all 8 runnable `tests/scenarios/mods/*.yml` (bloodmoon_isle,
content_deco_sound, content_map_additions, content_maw, content_mod_maw_failure, content_monster, named_mod_off,
named_mod_on) passed. Studio's `oymap_tests`: 602 of 602 on MC's last run. Not run at the checkpoint: the co-op
`run.sh` and the long playthroughs.

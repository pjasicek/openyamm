# RX (Registry fixes): final state, 2026-12-20

Done. Nothing is pushed, committed or staged: the orchestrator reads the diff and pushes. The registry clone
(`/home/pjasicek/github/openyamm-mods`) sits on `origin/main` (da2af96, Bloodmoon 1.1.0) with RX's changes
uncommitted on top. Registry tests: 45 of 45 pass.

## Items

| # | Item | State |
|---|---|---|
| 1 | R2#3: `ModLuaApi.yml` / `oymap event-functions --mod` as the Lua reference, API revision recorded | **done.** REVIEW_AGENT.md section 4 and CONTRIBUTING.md name `game/events/ModLuaApi.yml` and `oymap event-functions --mod`; MOD_LUA_API.md is background only. The record's `lua_api` (api, features, the file's SHA-256) is filled in by `tools/review_record.py`. |
| 2 | R2#4: three recorded results | **done.** Schema `results.package_check`, `studio_check`, `gameplay{standard, maw, save_load}`; stated in REVIEW_AGENT.md (top table, section 8), CONTRIBUTING.md, README.md, modders.html and MOD_REGISTRY.md (CI section: the package check only, CI runs neither oymap nor the game; "Review" decisions). |
| 3 | Durable review record | **done.** `schema/review.schema.json`, `tools/review_record.py`, the publish gate (`lib.missing_reviews` in `build_site.py`), `reviews/exempt.yml` (1.0.0 and 1.0.1 without records; 1.1.0 under `before_cook_rule`), `reviews/bloodmoon_isle/1.1.0.yml` (backfilled), check_pr validates a carried record. REVIEW_AGENT.md section 8: worktree of the PR branch merged with main, `review_record.py`, commit, `check_pr.py --base origin/main`, push, then merge and publish. The git half was dry-run end to end in a throwaway bare-repository copy (`scratchpad/RX/scripts/git_dry_run_*.sh`): record written, check_pr "passed" with "the review record of bloodmoon_isle 1.1.0 matches its release", pushed, publish gate `missing reviews: []`. |
| 4 | Review procedure on Bloodmoon 1.1.0 | **done** (see "End-to-end run" below). Tools: `fetch_release.py`, `review_fixture.py`, `review_mount.py` (new: copies the new maps of `check.json` into the staged mount and prints the audit commands), `review_scenarios.py`, `review_record.py`. REVIEW_AGENT.md sections 1, 3, 4, 5, 8 rewritten; the SP-waiting step is marked, with `review_scenarios.py` as the manual route. |
| 5 | Translation add-on listings | **done.** Registry as before; `tools/mod_submit.py` (game) accepts an add-on without `listing.yml` and refuses a bad file set or manifest key before submitting (checked on the registry fixtures: de and fr pass; an add-on with `scripts/extra.lua` and `worlds`, one without a catalogue, and a normal mod without listing.yml are refused). MOD_REGISTRY.md has a "Translation add-ons" section with EF's allowance. |
| 6 | Allocation list | **done.** Registry as before; documented in README.md, CONTRIBUTING.md, modders.html, MOD_REGISTRY.md. `https://mods.jasicek.net/allocations.json` is 404 until the first publish with these tools. |
| 7 | Publish cost and limits | **done in the registry, not exercised on GitHub** (needs a push). README.md describes the release cache and limits. |
| 8 | Tests, CI | **done.** `tests/test_registry.py` (45 tests); check.yml runs `python -m unittest discover -s tests` before the check. |

## End-to-end run on Bloodmoon Isle 1.1.0 (scratch: `scratchpad/RX/work/`, scripts in `scratchpad/RX/scripts/`)

- Section 1: `gh pr list` (none open), `gh pr checks 7` (Registry check pass), `gh pr view 7` (one file,
  `mods/bloodmoon_isle.yml`), `gh run list` (both forms). GitHub writes (`gh api .../approve`, `gh pr comment`,
  `gh pr merge`, `pending_deployments` POST, `gh pr checks --watch`) were not run: RX may not act on GitHub.
- Section 3: `review_fixture.py` downloaded 1.1.0, passed the package check (the 24 cook refusals reported as one
  warning, `before_cook_rule`), wrote fixture + previous (1.0.1).
- Section 4: `git diff --no-index --stat` previous vs fixture: 116 files, +760 -67.
- Step 1 `oymap mod check --json --scenario`: **not clean**: 24 problems, all "no Android counterpart in
  cooked/android/assets/ (a half cook)"; 1 note (56 portrait frames without a face atlas). The release predates the
  cook rule.
- Step 2 `mod stage`, `review_mount.py`, `oymap audit --strict --reach --dressing`: `bloodmoon.blv` no error (one
  info each for a squashed texture and a silent click); `bloodmoonisle.odm` **5 errors**, all on `thing:boat`
  (3 `geometry.coplanar` among faces 292/293/295 vs 297, 2 `faces.back_to_back` 59/147 and 62/145), "no original to
  match". For the orchestrator: a modder fix (a new release) or an audit rule for BModels copied from a shipped
  map (SP), whichever applies.
- Steps 3-4: `review_standard.yml` and `review_maw.yml` validated and passed (17 and 19 steps), also for a dependent
  candidate (fc_trader over 1.1.0: 19 and 21) and a German add-on with its target (19 and 21).
- Step 5: two desktop tours, three shots (`work/shots/`).
- So a fresh review of 1.1.0 today would record `studio_check: fail`. The backfilled record says pass (it predates
  the cook rule and ran no audit); 1.1.0 is already published and in `before_cook_rule`, so nothing blocks.

## Files changed (all uncommitted)

Registry: modified `.github/workflows/check.yml`, `publish.yml`, `CONTRIBUTING.md`, `README.md`, `REVIEW_AGENT.md`,
`schema/entry.schema.json`, `site/templates/modders.html`, `tools/build_site.py`, `check_pr.py`, `data_branch.py`,
`fetch_release.py`, `publish_prepare.py`, `registry_lib.py`, `submission.py`; new `schema/review.schema.json`,
`reviews/`, `tests/`, `tools/review_fixture.py`, `review_mount.py`, `review_record.py`, `review_scenarios.py`.
Not RX's: `tools/cook_check.py` and its call in `registry_lib.py` (package MT).

Game: `tools/mod_submit.py`, `devdocs/plans/MOD_REGISTRY.md`, this file.

## Tests

```sh
python3 -m unittest discover -s /home/pjasicek/github/openyamm-mods/tests     # 45 tests, OK
python3 -m py_compile /home/pjasicek/github/openyamm-mods/tools/*.py          # OK
```

## For EF (installer half of translation add-ons)

`ContentModInstaller` (readManifest's add-on loop, game/content/ContentModInstaller.cpp around line 990) must allow,
in a translation add-on, exactly: `listing.yml` at the mod's root and PNG files `listing/<name>.png` (name: lower case
letters, digits, `-`, `_`, at most 64 characters, the listing schema's `imagePath`), within the existing 512-entry
limit. These files must never be mounted or read as gameplay assets (no asset lookup, no table, no binding): only the
Mods screen's listing reader may open them, as for any mod. An add-on with listing files must still be refused if it
holds anything else. Test with the registry fixtures `tests/fixtures/addons/isle_target_de` and `isle_target_fr`
(in the registry repository), including an absent target. The index carries `translation_for` and `languages` on an
add-on's releases; the Browse tab may use them (needs the target installed).

## RX2 (second-round review fixes), 2026-12-20 evening: final state

Done, still uncommitted and unpushed in the registry clone (no git or GitHub writes). Rows of
`reviews_astra_2/FINDINGS.md` owned by RX2. Registry tests: 72 of 72 pass (also with `REGISTRY_REQUIRE_REVIEWS=1`);
`py_compile tools/*.py` passes. Scratch: `/tmp/claude-1000/s/358260606292/scratchpad/RX2/` (not durable).

| Finding | State |
|---|---|
| S2#2, S3#1, S4#2, S5#1 review scenarios vs Studio's output | **fixed.** `tools/review_scenarios.py <check.yml> --fixture <review fixture> --out <work>` reads Studio's real layout (`mods.fixture` = `check_mods/` with `enabled.yml`, `mods.extra` = mod folders), refuses an `extra` folder that is not the review fixture's own, a fixture mod the check did not read, an add-on's own map-less scenario and a scenario without save/load; writes the scenario on the review fixture with every fixture mod asserted on before and after the reload, plus the MAW variant. Real Studio output kept as `tests/fixtures/studio_scenarios/` (standalone Bloodmoon 1.1.0, fc_trader over it, a German add-on and its target; `source.yml` has the commands); obsolete REVIEW_AGENT text (SP/EF waits, the old route) removed. |
| S2#3, S3#2, S4#3 MP3 | **fixed.** `registry_lib.is_allowed_mod_file` / `mod_file_size_limit` mirror `ModFileRules.h` (extensions, `.mp3` only directly in `assets/music/`, 24 MiB, only `cooked/android/assets/**.oytex` under `cooked/`), on paths inside the mod folder in both ZIP layouts. Fixture `tests/fixtures/mods/isle_target/assets/music/isle_target_theme.mp3`; the current example zipped both ways passes. CONTRIBUTING, modders page. |
| S2#1 completeness test on pull requests | **fixed.** `missing_reviews(..., allow_pending=True)` on pull requests (a record that is there must still approve); `REGISTRY_REQUIRE_REVIEWS=1` in `publish.yml` (new test step before mirroring). |
| S2#7 mirroring before the review gate | **fixed.** `registry_lib.require_reviews` first in `publish_prepare.py` (test: no GitHub call without a record) and again in `build_site.py`. |
| S2#8, S4#7 allocation overlaps | **fixed for ranges and map numbers.** `check_pr.py` compares with `allocations.json` plus every release in the branch's `mods/` it does not list (read from its ZIP; all when the file is unreadable); `build_site.py` refuses an overlap involving a release not in the signed index (`registry_conflicts`), old-only overlaps warn. `allocations.json` now lists every mod. Fixed claims outside `idRanges`: **not covered**, needs Studio (below). |
| S2#12, S4#8 URLs | **fixed.** `client_url_problem` = `parseHttpsUrl`; applied to entries (release URL, repository), listing links, the submission form and every address of the built index before signing; shared cases `tests/fixtures/client_urls.json`; index schema URL pattern tightened. |
| S2#9, S4#9 dependency resolution | **fixed.** `review_fixture.Resolver`: backtracking over every chosen release's constraints, order-independent (tested both listing orders and both id orders), clear failure; `review_record.py` records transitive dependencies (`direct: false`); site shows "or newer, below X". |
| S4#6 `lua_api` in the index | **fixed (registry half).** Shape below; `lua_api` checked as the game reads it, forbidden in add-ons; release cache format 2 (one re-read). |

**Game runs** (`tools/heavy.sh 6 timeout 600 build/game/openyamm --headless-run-scenario <file> --scenario-no-color`,
scenarios from real Studio output through `review_scenarios.py`): standalone Bloodmoon 1.1.0 Standard and MAW, fc_trader
over it Standard and MAW, the German add-on with Bloodmoon Standard and MAW: all six `Scenario passed`. No continent
refusal with the current example.

**Index shape for EF2-L (Browse):** every release object has `"lua_api"`: `null` when `mod.yml` declares none (the
release needs no more than its `api`), else `{"version": "<major>.<minor>", "features": {"<name>": <revision>, ...}}`
(features sorted by name, possibly `{}`, revisions whole numbers from 1). Browse applies `contentModLuaApiProblem`:
same major as the game's `ModLuaApi.yml` api, minor at most the game's, each feature's game revision at least the
listed one. Translation add-ons always carry `null`. The game's reader ignores the key today.

**For Studio / SP2 (fixed claims outside ranges, S4#7):** the registry sees only `idRanges` and `map_stats` numbers.
To cover the rest, `oymap mod check --json` (and the ZIP, since CI runs no oymap, e.g. a generated
`claims.yml` written by `oymap mod zip` and verified by `mod check`) must export every fixed number each appended or
overridden row takes, per game lookup name (`{"<lookup>": [n or [begin, end], ...]}`, the names of
`allocations.json`). Alternatively Studio refuses, for registry submissions, fixed claims outside the declared ranges.

**For the game:** a unit test reading the registry's `tests/fixtures/client_urls.json` (copied into the game's tests)
against `parseHttpsUrl`, so the two grammars cannot drift. Still SP2's: `oymap mod check` on an add-on reports every
catalogue entry stale (S3#4; REVIEW_AGENT says to read them instead). Of the RX items "For SP" below, the overlay on
a required mod's map and the add-on scenario without its target are fixed in Studio (fc_trader's check is clean; the
add-on's scenario copies in its target), and EF's installer takes an add-on's listing.

## For SP

- Allocation list: `https://mods.jasicek.net/allocations.json` (unsigned, published with each deploy; 404 until the
  first publish after this change). Format 1: `{"format": 1, "generated": ..., "description": ..., "mods": {"<id>":
  {"ranges": {"<lookup>": [[begin, end], ...]}, "maps": [numbers], "releases": ["x.y.z", ...]}}}`. Lookups use the
  game's names (`placed_monster_names` for MAW's `monster_names`). `oymap mod check` can warn when a mod's idRanges
  or map numbers overlap another id's entry (skip the mod's own id).
- The review procedure assumes `oymap mod check --scenario` will write the save, reload and post-load check and use
  the `--mods` folder as the fixture; until then `tools/review_scenarios.py` adds them, and skips its own addition
  once the generated scenario has `save_game` and `load_game`.
- `oymap mod check <fixture>/fc_trader --mods <fixture>` (fc_trader from `tests/scenarios/mods/fixtures/
  content_two_mods/` beside Bloodmoon 1.1.0, `enabled: [bloodmoon_isle, fc_trader]`) reports the problem
  `maps/bloodmoonisle.yml: world mm7 has no map bloodmoonisle.odm`: an overlay on a map that a required mod adds is
  refused, though the game runs it (the generated scenarios pass). Evidence: `scratchpad/RX/work/dependent/check.json`.
- `oymap mod check <add-on> --scenario` writes `enabled: [isle_target_de]` without the target
  (`scratchpad/RX/work/addon/isle_target_de.check.yml`). REVIEW_AGENT.md routes around it (scenario from the target).
- `oymap audit --strict` on Bloodmoon 1.1.0's `bloodmoonisle.odm` reports 5 errors on `thing:boat` with "no original
  to match" (`scratchpad/RX/work/audit_bloodmoonisle.odm.txt`). If that BModel is copied from a shipped map, the audit
  could compare it with its source; otherwise it is the modder's.

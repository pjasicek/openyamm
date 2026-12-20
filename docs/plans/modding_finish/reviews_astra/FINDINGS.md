# Astra review findings: verdicts and owners (2026-12-20)

Five independent reviews (Codex `gpt-6.3-astra`, reasoning high, read-only) of the content mod work, at the user's
request: `review_1.md` engine, `review_2.md` security and registry, `review_3.md` the modder's path, `review_4.md`
plans, `review_5.md` tests. Brief: `BRIEF.md`, `FOCUS.md`; rerun with `run_reviews.sh`. The orchestrator verified the
check-script finding and spot-checked R1#2, R1#4 and R1#10 in the code (all hold); the other verdicts rest on the
reviews' evidence, and each owner package confirms its findings before fixing. "R3#2" means review 3, finding 2.

Packages for the accepted findings (added to FINISH_PLAN.md as "Review fixes"):

- **EF Engine fixes** (game/content, GameDataLoader, MapAssetLoader, SaveGame, ContentModInstaller after MT).
- **RT Test hardening** (scenarios and unit tests that assert real outcomes; stock-game regressions).
- **SP Studio and modder path** (openyamm-studio mod commands, scaffold, the modding pages' commands).
- **RX Registry** (/home/pjasicek/github/openyamm-mods and the game's add-on install).
- **Plans**: changes to existing plans, by the orchestrator.

## Fixed already

| Finding | Fix |
|---|---|
| R2#1, R5#1 check scripts hide failures | `scripts/*.sh`: `pipefail`, focused tests and every shard propagate their exit, empty test count fails, `full_check.sh` fails if units or scenarios fail (orchestrator, 2026-12-20). Earlier results stand: each run's per-shard exit lines were read. |
| R4#7 MT fingerprint per platform | Sent to MT while it runs: fingerprint independent of the selected profile, with a test. |
| R4#8 DM duplicates Studio's collision BModels | Sent to DM while it runs: share `OutdoorDecorationCollision`, cover cooked navigation, hidden decorations, reload. |
| R4 "HANDOFF stale" | HANDOFF.md refreshed with this ledger. |

## Accepted

| Finding | Severity | Owner | Note |
|---|---|---|---|
| R1#1 same-version update while running | blocker | EF | Restart required after any replacement of an active package (and rollback); detect changed gameplay files before resuming. |
| R1#2, R5#2 more than 256 gameplay mods, oversized saves | blocker | EF | Enforce the limit at selection; check the serialized size before replacing a save; boundary tests. |
| R1#3 a declared range grants shipped records | major | EF | Reserve the effective shipped identities; a range overlapping a shipped record is refused; bindings that modify a record require its ownership. |
| R1#4 attach treats 0 as empty | major | EF | Empty per slot group; regression test on the shipped stable 1 with destinations 0,2,3,15. |
| R1#5 cross-mod references without `requires` | major | EF | Resolve each typed reference against its owner and the referencing mod's requirements (as monster drops do). |
| R1#6 script preflight per script | major | EF | Preflight the combined global program and each affected map's full registration set. |
| R1#7 first hand-in cannot be patched | major | EF | Headerless tables explicit; test across two mods. |
| R1#8 patch field provenance | major | EF | Owner per field, shipped-art sets before patches. |
| R1#9 install publishes an incomplete package | major | EF | Validate every declared file (scripts, bindings) while staging, same enumeration as mounting. |
| R1#10, R2#9, R5#3 interrupted install | major | EF | Startup recovery of interrupted publication and rollback; tests for each rename window. |
| R1#11 additions without scene YAML vanish | major | EF | Apply to the common map state or refuse in preflight. |
| R1#12 allocation with no mods | minor, but AGENTS' no-cost rule | EF | Skip addition processing and the item scan for empty sets; measure. |
| R2#8 update messages disagree | major | EF | Say the retained state; scenario for updating an enabled and a disabled mod. |
| R2#2, R3#1, R4#4 translation add-ons cannot be published | blocker | RX + EF | `listing.yml` and its pictures allowed in an add-on, never mounted as gameplay assets; registry-to-game fixture. |
| R2#3 review uses the wrong Lua reference | major | RX | `ModLuaApi.yml` / `oymap event-functions --mod` authoritative; record the API revision reviewed. |
| R2#4 plan says CI does what the reviewer does | major | Plans | MOD_REGISTRY.md: three recorded results (package check, Studio check, gameplay review). |
| R2#5, R2#6, R3#6, R5#5 review scenario lacks save/load, loses dependencies | major | SP + RX | `mod check --scenario` assembles one fixture with the candidate and its resolved dependencies, includes save, reload and a post-load check; REVIEW_AGENT runs it under Standard and MAW. |
| R2#7, R5#12 hardening evidence not reproducible | major | RT | Committed seeds or a seed generator for a clean checkout; per-process temp files; the long fuzz run recorded as a release criterion (Y). |
| R2#10 Windows registry transport untested | major | Y | A Windows release-build acceptance run. |
| R2#11 snapshot called live | minor | RT | Rename; separate publication acceptance check. |
| R3#2 Studio refuses overlays on a required mod's map | blocker | SP | Resolve maps from the whole dependency set; `fc_trader` fixture in Studio's tests. |
| R3#3, R4#2 unused id blocks collide | major | SP + RX | Reserve only domains in use; a registry-wide allocation list and a check before first release. Symbolic ids stay deferred. |
| R3#4 scaffold pack.sh lacks staging | major | MT (running) | Already in MT's brief. |
| R3#5 map numbers can repeat | major | SP | Read format 2 `map_stats` contributions; MAPS.md command with `--mods/--mod`. |
| R3#7 repack overwrites hand-written map files | major | SP | Track copied outputs too; refuse unowned changes before writing. |
| R3#8 playtest commands fail | major | SP | Absolute scenario paths; `--map/--save/--menu` in RULESETS_MAW; `--visible --seconds 0` for interactive passes. |
| R3#9 outdoor start instructions | major | SP | Document `oymap new --kind outdoor`; the example as the advanced reference. |
| R3#10 example fails the zero-error audit gate | major | SP | Fix the inherited boat geometry or a narrowly checked exception for inherited geometry. |
| R3#11 art pass depends on local state | major | SP | `--rebuild-index`, declared Python deps, real donor-file checks, portable Astra script. |
| R3#12 version set after tests; zip size cap | major | SP | Version before final checks; `mod zip` enforces the registry's 512 MiB. |
| R3 missing: `.gitattributes` in the scaffold | major | SP | Byte-preserving attributes in generated repos (fingerprints). |
| R4#1, R5#4 joining a game in progress resets maps | blocker for CI | Plans | CI redesigned: eligibility by saved-state compatibility (no layout change on visited maps), migration on a copy, tests on cleared maps. |
| R4#3 older campaigns stranded after two updates | major | Plans: new package VR | Keep every installed release a save needs; a save-driven restore; show affected saves before update or removal. |
| R4#5 API compatibility not enforced | major | Plans: R2 follow-up in EF | Required API revision in mod.yml validated before activation; Studio export refuses non-contract calls. |
| R4#6 dependency upper bounds | major | EF + RG3 follow-up | Version ranges in `requires`; Browse previews the whole resulting selection. |
| R4#9 continent semantics | major | Plans | MOD_CONTINENTS: distinct start destination, separate pedestal collection, one host-continent resolver for MAW; a minimal continent fixture before CG; re-estimate. |
| R4#10 bake staleness on both pack routes | major | MT (scaffold) | Sent with W's `mod_bakes.py`. |
| R4#11 registry publish cost and limits | major | RX | Cache approved metadata by digest; validate against client limits (index 4 MiB, 256 releases). |
| R5#6 negative load scenarios accept any failure | major | RT | Expose and assert the refusal reason; check state after refusal. |
| R5#7, R5#8, R5#10 weak assertions | major | RT | Partial kills, reopened chests, real exits, rewards, damage ranges, exact gold and item. |
| R5#9 co-op refusal untested | major | RT | Host, direct join, lobby join with mods on. |
| R5#11 stock-game regressions | major | RT | MM6 stat threshold with ageing and equipment, MM7 dialogue and map transition with mods off, MM8 recruit with face, sex, race, voice across reload. |
| R5 missing: Lloyd's Beacon into a mod dungeon, death/respawn on mod maps, turn-based vs a mod monster, observer counters across restart, Android lifecycle | major | RT (Android: Y) | |

## Added to the plans as later work (not in this hand-off unless the user asks)

Per-campaign mod profiles; a registry withdrawal procedure (catalogue, mirror, installed copies, saves, notice);
signing-key rotation and recovery; a durable review record (game, Studio, package hash, dependencies, results);
ownership transfer of a mod; localized listings; mod settings with save-impact rules; startup, memory and frame budgets
with many mods and on Android; a safe-mode start without mods plus a diagnostic report; a check that retired ids are
never reused.

## Not accepted

None outright. R1 "keep strict save matching" and R4 "keep the refusal of co-op" agree with the user's decisions.

## Found by the paused agents (2026-12-20)

| Finding | Severity | Owner | Note |
|---|---|---|---|
| Map additions write a decoration's facing in 2048-unit yaw (`contentModYawUnits`, `appendContentModAdditions` in `MapAssetLoader.cpp`); decorations read degrees | major | EF | Found by DM; its fixture uses facing 0. Test a non-zero facing. |
| `movement_segment` with `actor_ai: false` never updates hidden decorations | minor | RT | Found by DM; predates it, affects cylinders too. |
| `content_mod_maw_failure` crashed once at step 24, passed twice on rerun | major until explained | RT | Found by MT; get a core or ASan run. |

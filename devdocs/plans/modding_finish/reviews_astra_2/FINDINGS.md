# Second-round Astra review findings: verdicts and owners (2026-12-20, evening)

Five independent reviews (Codex `gpt-6.3-astra`, reasoning high, read-only), run after packages EF-A, EF-B, SP, RX,
RT, MT, DM, MA and VR landed and while DF was still editing: `review_1.md` engine and lifecycle, `review_2.md`
security and registry, `review_3.md` the modder's path, `review_4.md` plans, `review_5.md` tests. Brief `BRIEF.md`,
`FOCUS.md`; rerun with `run_reviews.sh`. "S1#3" means second round, review 1, finding 3. Each owner confirms a finding
in the code before fixing it and adds the regression test the finding names.

First-round verdicts: most accepted first-round findings are fixed; the partly fixed ones are listed in each
review's section 1 and folded into the rows below.

## Release hold

The example's 1.1.1 release and the registry push wait until the blockers below are fixed (S4 recommendation).

## Blockers

| Finding | Owner | Note |
|---|---|---|
| S4#1, S5#2 published 1.0.0/1.1.0 unloadable under DF's continent rule (dungeon 9673 has no `bolster_maps` row) | DF (sent while it runs) | Derive the continent of a new map without a row from the mod's map leading to it; refuse only when undeterminable; `mod check` warns; a test on the published 1.1.0 layout. |
| S2#2, S3#1, S4#2, S5#1 registry `review_scenarios.py` cannot read Studio's `--scenario` fixture (`check_mods/enabled.yml` + `mods.extra`) | RX2 | Consume the real output; test with real Studio output, a dependency and a translation add-on; drop obsolete REVIEW_AGENT text. |
| S2#3, S3#2, S4#3 registry refuses MP3 | RX2 | Same folder and 24 MiB rule as `engine/ModFileRules.h`; fixture with an MP3; CONTRIBUTING. |
| S2#1 `check.yml` runs a test that needs every release reviewed, so every submission fails before review | RX2 | Completeness assertion on main and publish only; pending-record behaviour stays tested. |
| S3#3 the example fails the strict audit from its release ZIP (`model_copies` lives in an excluded file) | SP2 | Ship minimal verifiable provenance in the mod, or fix the boat; test the extracted ZIP. |
| S1#2 Load screen restore: closing Load destroys the registry client under a running restore | EF2-L | Cancel and join before destruction; test cancel then leave or quit. |
| S1#3 console install/restore publish during play; restart stamp misses equal-size edits with kept timestamps (S5#5) | EF2-L | Defer replacements of active packages to restart (or refuse during play); compare gameplay fingerprints, not size/mtime. |

## Major

| Finding | Owner | Note |
|---|---|---|
| S1#1, S2#4, S4#4, S5#3 incomplete save scan can delete a needed release | EF2-L | Scan completeness result; keep releases when inconclusive; tests for directory and file errors during update, removal, prune. |
| S1#5, S2#5, S4#5 archive trusted by folder name; dedup can delete the good copy | EF2-L | Full fingerprint before restore, rollback and dedup; test a modified archived table. |
| S1#4 failed multi-mod restore leaves an incompatible set | EF2-L | Stage and verify the whole set, journal the switch with the enabled order. |
| S1#10, S2#6, S5#6 interrupted removal loses rollback state | EF2-L | Journal enabled state and every move; tests per window. |
| S1#11, S2#11 file picker skips the affected-save confirmation; Browse counts disabled dependencies; fresh-install message wrong when listed | EF2-L | One confirmation path for every ZIP; preview the resulting enabled set. |
| S2#10 restore cancellation lost across refresh | EF2-L | Persistent cancel state checked before each publication. |
| S5#4 archive ordering test restores an impossible selection | EF2-L | Disjoint fixtures; remount, preflight, load, assert each mod's effect. |
| S1#6 script-only map mods skip combined preflight | EF2-D | Load map stats for every map-bound script; refuse unknown maps; duplicate-registration test. |
| S1#7 staging and mounting disagree on duplicate files | EF2-D | One effective file inventory for staging, fingerprint and mount. |
| S1#8 world-owned ids under inconsistent domains (Xeen) | EF2-D | Reserve effective world rows under each table's lookup; same rows for attachments. |
| S1#9 typed references without dependency checks (roster pictures, topic text, transport maps, encounter provenance) | EF2-D | Resolve value and writer together. |
| S1#12 disabled packages cost startup | EF2-D | Lightweight metadata for disabled packages; measure. |
| S2#7 mirroring before the review gate | RX2 | Check review completeness before the first public write. |
| S2#8, S4#7 allocation overlaps only warn; fixed claims outside ranges | RX2 (+ SP2 export of actual claims if needed) | Block new overlaps against the whole proposed registry. |
| S2#12, S4#8 URLs the game cannot parse | RX2 | Client URL grammar before signing; run the game's grammar over the candidate index. |
| S2#9, S4#9 dependency resolution depends on order; record transitive deps; site says "or newer" | RX2 | Intersect constraints; both orders tested; site shows bounds. |
| S4#6 index lacks `lua_api` | RX2 + EF2-L (Browse predicate) | Publish required Lua versions/features per release; Browse uses activation's predicate. |
| S3#4 translation maintenance extracts from the add-on | SP2 | Extract from the target, write to the add-on; refuse a missing target; docs. |
| S3#5 project previews lose the staged mount | SP2 | Mount through inspection commands; staging before map building in the docs. |
| S3#6 updates can ship old maps and lighting | SP2 | Repack changed projects before final checks; check expected bakes either way. |
| S3#7 edited loading PNG can vanish from a release | SP2 | Source hash check before excluding the PNG. |
| S3#8 sound validation weaker than promised; `evt.PlaySoundName` in AUDIO.md | SP2 | Share the runtime clip check; fix the doc. |
| S3#9 walkable-decoration verification can check zero models | SP2 | Mod-specific commands; an empty explicit verify fails. |
| S3#10 Astra rebuild needs private donors | SP2 | Configurable donors or labelled non-reproducible. |
| S3#11, S3#12 template docs and failing commands | SP2 | Repository-relative paths; the listed command fixes. |
| S5#7 headless new game reports `travel` not `new_game` | RT2 | Same first-map path as play; `content_lua.yml` asserts all causes. |
| S5#8 scenarios reach the player's saves and settings | RT2 | Fresh `--user-data` per run in the scripts and runner. |
| S5#9 turn-based scenario bypasses the turn queue | RT2 | Normal input, initiative and enemy action asserted. |
| S5#10 quest-marker assertions bypass displayed state | RT2 | Assert the cached door state and the journal text. |
| S5#11 model scan accepts broken models | RT2 | Require success with named exceptions; nonzero counts. |
| S5#12 `one_scenario.sh` hides failures | orchestrator | Done with this ledger. |
| S4#10 CI's state isolation vs the Lua contract; S4#11 C0 start semantics | Plans (orchestrator) | MOD_CONTINENTS updated. |
| S4#12 release checklist pins; S4 "HANDOFF has competing resume sections" | Plans (orchestrator) | Release steps and HANDOFF rewritten. |

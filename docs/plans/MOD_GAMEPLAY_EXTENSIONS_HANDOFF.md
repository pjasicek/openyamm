# Format 2 gameplay extensions handoff

## Resume here · 2026-12-22

The gameplay extensions requested by the H3 Treasures & Questlines team are implemented locally.
Five reviewers examined the changes and the follow-up fixes passed the focused checks below.
The team’s full conversion has yet to be tested. No release, submission or commit was made for this work.

The checkout is shared. Review individual changes in VS Code and preserve the staging area. The new
guides, plan, scenario and both fixture directories were untracked at handoff. Include them in review.
The companion checkout at `/home/pjasicek/github/openyamm-mods` has changes to `tools/registry_lib.py`,
`tests/test_registry.py` and `CONTRIBUTING.md`. Coordinate the registry update before accepting mods
that ship ending movies. An older checker may reject the ZIP.

**Keep the single damage modifier for now.** The current contract covers changes to a resolved hit.
Ask for a concrete mechanic that needs pre-resistance changes before considering another stage.
`damage_raw` was discussed only. New spell IDs, targeting, costs and replacement spell behavior remain
outside scope. For a constant change to a supported party spell roll, patch `party_damage_percent`.

For authors and their agents, start at the [modding root](../modding/README.md), then read
[equipment and combat](../modding/COMBAT.md) and [options and endings](../modding/OPTIONS_AND_ENDINGS.md).
The [implementation plan](MOD_GAMEPLAY_EXTENSIONS.md) includes the wider release checklist and timings.

### Added later on 2026-12-22: a modder's list for 3.28

Uncommitted, in the same files. [Behaviours](../modding/MONSTERS.md#behaviours-the-mods-own-actor-scripts) (`bindings:
behaviors`, `game/content/ContentModBehaviors.*`, one Lua state per mod in `ActorBehaviorRuntime`), Lua features
`behaviors` 1, `party` 1 and `map_objects` 3, and cooking on Windows (`tools/cook_support.py`). Checks:
`tests/ContentModBehaviorTests.cpp` and `tests/scenarios/mods/content_behaviors.yml`. Left out on purpose: decoration
sprites and the NPC exit veto. `oymap mod check` now builds each map's and the global
event program with the mod's scripts, as the game does (`checkModScriptPrograms`), so it names an event number the
shipped map already has. The Windows changes are compiled with
MinGW and unit-tested on Linux, but nobody has run them on Windows yet.

Declared replacement of a shipped event (Lua feature `event_replacement` 1, `replaces_events` in `mod.yml`,
[LUA.md](../modding/LUA.md#replacing-an-event-of-a-shipped-map)) came after that:

- `ModLuaSandbox.cpp` (`api.replaceEvent`, `api.original`) keeps the game's handler and runs it with the game's rights.
  `ContentModSelection` refuses two mods on one event. `openyamm-studio/core/EventFlow` (`summarizeEventFlow`) gives
  `mod check` what the shipped event does and its fingerprint.
- Bloodmoon Isle 1.2.0 uses all of this work: the altar on Evenmorn, Abbot Corvin's behaviour, the moon hunters' set, the
  settings and the ending. `tests/scenarios/mods/bloodmoon_isle_hunters.yml` plays it.
- Three reviews (engine, tools, docs) on 2026-12-22 led to: a crash fix in `fireHealthThresholds`, a limit on
  `evt.TriggerActor`, questions that run only the mod's own events, `mod.original()` once a run, `mod check` beside the
  events the game generates and MAW's scripts, literal names and `api` checked, a flow that is the same in every run.
  Settings, endings and the functions newer than v3.28 now need `api: "1.1"`.
- Open: `replacements[owner][event].resumes` is one flag an event, not a player (co-op refuses content mods today).
- A mod's ending picture was never found before (`MenuScreenBase::resolveTexturePath` did not take `@mods/` paths).

## Where to make changes

Paths below are relative to the OpenYAMM checkout.

| Area | Entry points and invariants |
|---|---|
| Format and tooling | `game/content/ContentModManifest.*`, `ContentModTableCatalog.cpp`, `ContentModSelection.cpp`, `openyamm-studio/schema/mod2.schema.json` and `openyamm-studio/core/Mods.cpp`. Studio and the game share skill validation through `core/CMakeLists.txt`. |
| Equipment and spells | `game/tables/ItemTable.cpp`, `game/party/Party.cpp`, `PartySpellSystem.cpp` and `game/ui/GameplayPartyOverlayRenderer.cpp`. Count intact slots per member. All reached thresholds stack. Rebuild formulas on training. Preserve MAW’s item regeneration rules. |
| Lua contract | [ModLuaApi.yml](../../game/events/ModLuaApi.yml) defines signatures and revisions. Keep `ModLuaSandbox.cpp`, `ScriptedEventProgram.cpp`, `EventRuntime.cpp` and the [generated reference](MOD_LUA_API.md) aligned. Run `python3 tools/mod_lua_api_doc.py` after API edits. |
| Combat | Start at `IGameplayWorldRuntime::configureModHooks` in `game/events/EventRuntime.cpp`. Follow `modifyPartyHit`, `applyMemberHit`, `finishDamage` and `dispatchPendingModEvents` in `game/gameplay/GameplayCombatController.cpp`. Check both world runtimes and the shared action and projectile services. |
| Saves and transitions | `game/maps/SaveGame.cpp` gates projectile attribution at **239**. Keep the existing mod-state gate at **238**. Older saves lack the new projectile fields. Check both scene runtimes, `GameSession::applyNamedGlobalVarsToRuntime` and `GameApplication::captureCurrentSceneState`. |
| Player choices and loot | `game/ui/screens/MainMenuScreen.cpp`, `game/app/GameApplication.cpp`, `game/gameplay/GameplayLootFilter.cpp`, `CorpseLootRuntime.cpp` and `GameplayOverlayInputController.cpp`. Commit choices after successful Apply or display confirmation. MAW category choices take precedence even with rarity Off. Bulk pickup skips Ground items. Manual pickup clears the marker. |
| Endings | `engine/ModFileRules.h`, `engine/ModVideo.h`, `game/audio/HouseVideoPlayer.cpp` and `game/app/GameApplication.cpp`. Studio decodes the required PNG. Optional OGV files go directly under `assets/videos/` and have a 64 MiB limit. A full video queue waits for playback. Failure or skip should still show the certificate. |

## Hook contract to preserve

- The new feature revisions are `combat: 1`, `equipment: 1`, `observers: 3`, `settings: 1` and
  `endings: 1`. The [Ember manifest](../../tests/scenarios/mods/fixtures/combat_hooks/ember/mod.yml)
  shows how to request a subset.
- `mod.modify("damage", filter, handler)` runs synchronously after hit and resistance checks. Downstream
  shields, story rules and other protections can still change HP loss. Match exact fields in C++.
  Run globals before map handlers, then use enabled mod order and registration order within each scope.
- Each handler sees the original amount and the running amount. Return nil or nothing to preserve it,
  or a single integer in 0–10,000,000. Zero ends the chain and preserves cast costs and melee on-hit
  effects. An invalid result or error disables that callback for the map session. Keep the last valid
  amount and continue. Preserve both programs when restricting event lookup to one scope.
- `damage_applied` receives the recorded outcome. `equipment_changed` and `spell_cast` also use deferred
  delivery. Drain before saving or leaving a map. `event_completed` extends a completed event, including
  a resumed answer. A chest refusal that aborts the event must skip that observer.
- With no damage subscriptions, cached native flags skip Lua setup and dispatch for these hits.
  Subscribed scenes initialize the session during loading. Callbacks run on the game thread. The 20,000
  instruction limit guards against runaway Lua loops. Native calls, allocation and many callbacks can
  still stall a frame.

## Verification record

The game, Studio CLI and Studio tests built. The focused game runner linked selected unit and runtime
test sources against the rebuilt game libraries. Its 573 passing cases are a subset of the full suites.

| Check | Result |
|---|---|
| Focused game checks | 573 passed, 25,871 assertions. Includes missing subscriptions, ordering, invalid returns, cached RNG aliases, aborted chests, training, loot, projectile saves and pending endings. |
| Studio and registry | 40 Studio tests and 74 companion registry tests passed. Studio refused a truncated PNG, a misspelled skill and a seven-ring threshold. |
| Two-mod combat scenario | Passed indoors and outdoors under Standard and MAW, real time and turn based. A separate zero-return variant passed. Only the Standard real-time case is stored as the scenario. |
| Video | Both existing streaming tests passed. A temporary 1080p60 Theora/Vorbis test reached the last frame and stopped while the queue was full on a second play. |
| Dispatch cost | On a Ryzen 9 5950X, one simple modifier took about 1.11 µs per hit. Eight took about 260 µs for 32 hits. The no-mod and unrelated-mod cases each took about 1.91 ns per hit, including the arithmetic control work. |

The [timing methodology](MOD_GAMEPLAY_EXTENSIONS.md#dispatch-measurements-on-2026-12-22) describes
the temporary benchmark. It isolates dispatch and excludes full game simulation and rendering.

## Reproduce the main checks

Read the current repository instructions first. The commands below assume the local checkout and
configured non-Vulkan build trees. Run each separately. The scenario uses a fresh user-data directory.

```bash
python3 /home/pjasicek/github/OpenYAMM/tools/mod_lua_api_doc.py --check
/home/pjasicek/github/OpenYAMM/tools/heavy.sh 24 cmake --build /home/pjasicek/github/OpenYAMM/build --target openyamm -j16
/home/pjasicek/github/OpenYAMM/tools/heavy.sh 24 cmake --build /home/pjasicek/github/OpenYAMM/openyamm-studio/build --target oymap oymap_tests -j6
/home/pjasicek/github/OpenYAMM/tools/heavy.sh 6 /home/pjasicek/github/OpenYAMM/openyamm-studio/build/oymap mod check /home/pjasicek/github/OpenYAMM/tests/scenarios/mods/fixtures/combat_hooks/ember --assets /home/pjasicek/github/OpenYAMM/assets_dev
/home/pjasicek/github/OpenYAMM/tools/heavy.sh 6 /home/pjasicek/github/OpenYAMM/build/game/openyamm --user-data "$(mktemp -d)" --headless-run-scenario /home/pjasicek/github/OpenYAMM/tests/scenarios/mods/combat_hooks.yml --scenario-no-color
python3 -m unittest discover -s /home/pjasicek/github/openyamm-mods/tests
```

In the [scenario](../../tests/scenarios/mods/combat_hooks.yml), Ember sets each qualifying hit to 17
and Dampen subtracts 5. Expect two casts, three hits at 12 and three equipped pieces after the last
reload. For MAW add `ruleset: "maw"` under `new_game_flow` in a scratch copy. For turn-based play
enter combat before each cast, assert it is active, advance two seconds and leave combat. Keep a copy
of the adjacent fixture directory with the scenario.

## Remaining release checks

1. Manually exercise the Rules menu, including display preview rejection and failed settings persistence.
   Reload indoors and check the same choice in the menu, Lua and actual loot behavior.
2. Play an ending requested on leaving a map, return to a previously visited map and check that the
   certificate appears once. Try video skip, disabled cutscenes, decode failure and save/reload.
3. Before release, run the normal unit and runtime targets and the remaining combat cases in the plan,
   especially solo play, MM9 story damage, shield interactions and a caster switch with a missile in flight.
4. Validate the conversion against actual author examples before committing to broader hooks. Ask for
   a complete set, difficult formulas, a reactive effect, a spell change and an existing event to extend.

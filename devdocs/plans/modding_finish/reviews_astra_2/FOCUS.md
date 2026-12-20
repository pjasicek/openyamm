# The five review focuses (second round)

Each reviewer reads BRIEF.md and only its own focus below.

## 1. Engine: format, loader, saves and the mod lifecycle

The fixes of EF-A, EF-B and VR (their "done" notes in FINISH_PLAN.md) against review_1.md's findings in
`reviews_astra/`: `game/content/*` (manifest, selection, tables, composer, map additions, hand-ins, characters, MAW,
media, installer with its journal, archive, folder state), `game/data/GameDataLoader.cpp` (`activateContentMods`,
`checkContentModPrograms`, `checkContentModAttachments`), `game/maps/MapAssetLoader.cpp` (additions, facings, the
sprite-table worker guard), `game/maps/SaveGame.*` (writer refusals, temporary file and rename, summary reading),
`game/app/GameApplication.cpp` (restart detection, defeat respawn, music choice). Questions: does the ownership model
now hold (shipped ids reserved, cross-mod references, field provenance)? Does every install, update, rollback,
removal, restore and interrupted run end in a state the game can load, and is the player told the truth? Does the
archive grow without bound, and can it lose a release a save needs? Any cost with no mods mounted (startup, map load,
memory, the save scan)? Duplicated ownership, adapter layers, indoor/outdoor divergence, hack fallbacks?

## 2. Security and the registry

New attack surface since the first round: the MP3 path a mod reaches (`engine/ModFileRules.h`, `game/audio/*`,
`tests/fuzz/FuzzMusic.cpp`), loading pictures, the installer's journal and recovery (paths in the journal, a crafted
journal or archive folder, TOCTOU), the archive and the Load screen's "Download and restore" (`ContentModArchive.*`,
`ModRegistryClient.*`: exact version and SHA-256, hosts, redirects), translation add-on listings (never mounted), the
mod Lua contract changes (`game/events/ModLuaApi.yml`, `ModLuaSandbox.*`). The registry clone's unpushed changes
(`git -C /home/pjasicek/github/openyamm-mods diff` and its untracked files): review records and the publish gate,
`allocations.json`, the release cache on the data branch (can a pull request or a cached entry poison a later
publish?), `check.yml` running the tests from the pull request's tree, `publish.yml`'s new store conditions,
`REVIEW_AGENT.md`'s procedure. Re-check the first round's security findings (review_2.md).

## 3. The modder's path, end to end

Pretend you are a modder's coding agent on a cold start with only the core cloned. Follow `devdocs/modding/README.md`
and every page it links (now also AUDIO.md, the cooking step, walkable decorations, loading pictures, music) and the
example `examples/mods/bloodmoon_isle/` plus its public repository and the layout `sync_demo_repo.sh` produces (the
demo has not been synced since 1.1.0: judge what the sync will produce, from the script). Check every command
against the code (`openyamm-studio/cli/*`, `tools/*.py`, `tools/cook_mod.py`, `pack.sh`, `bake.sh`): flags that do
not exist, steps in the wrong order, private paths, our private tools a modder lacks, contradictions between pages,
stale text, the "Not yet" list's honesty. Is making music, a loading picture, ambient sounds and a walkable decoration
possible from the docs alone? Is submitting a release and a translation add-on clear?

## 4. Plans and overall approach

`FINISH_PLAN.md` (including the new VR, MA and the EF split), `HANDOFF.md`, `MOD_CONTINENTS.md` (its new "Changes
from the Astra reviews" block), `devdocs/plans/MOD_REGISTRY.md`, `MOD_LUA_API.md`, `CONTENT_MODS.md`,
`MODDING_IMPLEMENTATION.md` (ticks and "As built" notes: are they true?). What remains (X docs, Y release criteria,
the 1.1.1 example release, wave 8): is the order right, are sizes realistic, is anything over-built or under-built?
What will be expensive to change after the first outside mods ship (manifest keys, id ranges, the save record,
the archive layout, the registry's index format)? What does the hand-off leave unclear for the next session?

## 5. Tests and gameplay integration

RT's hardening and the tests every package added today: `tests/Content*`, `ModLua*`, `ModRegistry*`, `ModsPage*`,
`NamedMods*`, `StockGameRegressionTests.cpp`, `tests/scenarios/mods/*.yml` (new: content_coop_refused,
content_beacon_defeat, content_turn_based, content_stable_full, stock_mm7_mods_off, the extended bloodmoon_isle),
the scenario runner's new keys (`game/scenario/*`), `tests/fuzz/` seeds, `tests/TestTempPath.h`, Studio's tests
(`openyamm-studio/tests/ModPathTests.cpp`, `ModCookCheckTests.cpp`). Do they assert real outcomes? What is still only
happy-path? Flakiness (timing, shared folders, real user saves, network)? Do the shared-code changes made today
(MapAssetLoader worker guard, SaveGame atomic writes, GameApplication restart detection and music, the stat fix,
recruit) have MM6-MM8 regression coverage? Gaps: Solo mode, MAW with each new feature, Android lifecycle, Lloyd's
Beacon, death, journal and quest markers with mods.

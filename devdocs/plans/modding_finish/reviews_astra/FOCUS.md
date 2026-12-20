# The five review focuses

Each reviewer reads BRIEF.md and only its own focus below.

## 1. Engine: format, loader and save identity

`game/content/*` (manifest, selection, tables, table catalog, composer, map additions, hand-ins, characters, MAW,
installer, folder state), the content mod paths in `game/data/GameDataLoader.cpp`, `game/maps/MapAssetLoader.cpp`,
`engine/AssetFileSystem.*`, `engine/ModTextCatalogs.*`, save records (`game/maps/SaveGame.*`). Questions: is the
ownership model sound (id ranges, Append/Patch/Attach, collisions between two mods, a mod patching a row another mod
added)? Save identity: what happens on update, removal, reorder, a renamed map, a mod's id range change? Layering
(AGENTS.md "Architecture"): duplicated ownership, adapter layers, indoor/outdoor divergence, hack fallbacks? Any cost
when no mod is mounted (startup, memory, map load)? Error handling: does a broken mod fail clearly and early, or late
and confusingly?

## 2. Security and the registry

Threat model in `devdocs/modding/SECURITY.md`; the Lua sandbox (`engine/scripting/*`, `game/events/ModLuaSandbox.*`,
`game/events/ModLuaApi.yml`), `engine/ModFileRules.h`, `engine/BoundedYaml.h`, the readers a mod reaches and
`tests/fuzz/`, the installer (`game/content/ContentModInstaller.*`: ZIP handling, paths, links, sizes), the registry
client (`game/mods/ModRegistry*.*`: signature, hosts, redirects, hashes, caching), and the registry repository
/home/pjasicek/github/openyamm-mods (workflows, secrets, the `publish` environment, what a malicious pull request or
issue could do, `REVIEW_AGENT.md`). Look for escapes: path traversal, symlinks, zip bombs, Lua escapes (metatables,
string methods, coroutines, debug, `collectgarbage`, error objects, gsub callbacks), resource exhaustion, TOCTOU in
install, trust in unsigned data, supply-chain risk in CI.

## 3. The modder's path, end to end

Pretend you are a modder's coding agent on a cold start with only the core cloned. Follow `devdocs/modding/README.md`
and every page it links (MAPS, MAP_FINISHING, TEXTURES_AND_PROPS, MONSTERS, PCS_AND_PAPERDOLLS, RULESETS_MAW,
SECURITY, TABLES if present) and the example `examples/mods/bloodmoon_isle/` plus its public repository
/home/pjasicek/github/openyamm-mod-bloodmoon-isle. Find every place you would get stuck: missing steps, commands that
do not exist or take other arguments (check the code: `openyamm-studio/cli/*`, `tools/*.py`), private paths, our
private tools or libraries a modder will not have (anim_library, Meshy accounts, Codex), contradictions between pages,
stale text. Is the submission and update flow clear? Is the documentation honest about what does not work yet?

## 4. Plans and overall approach

`FINISH_PLAN.md`, `HANDOFF.md`, `MOD_CONTINENTS.md`, `MAW_MOD_AUDIT.md`, `devdocs/plans/MOD_REGISTRY.md`,
`MOD_LUA_API.md`, `CONTENT_MODS.md`, `MOD_TABLES.md`, and the remaining packages (MT texture cooking for desktop and
Android, DM walkable outdoor decorations, wave 8 continents CA-CI, W, X, Y). Is the order right? Are sizes realistic?
What is over-built, what is under-built? What does a complete mod ecosystem need that nobody planned (for example:
API versioning and deprecation, mod updates with existing saves, dependency resolution and version ranges, conflicts
between mods, load order UI, uninstall, mod settings, localisation of listings, moderation and takedown, telemetry of
crashes per mod, performance budgets per mod, Android parity, co-op)? Which decisions will be expensive to change
later?

## 5. Tests and gameplay integration

`tests/` (unit tests named Content*, ModLua*, ModRegistry*, ModsPage*, NamedMods*, the hardening tests) and
`tests/scenarios/mods/*.yml` with their fixtures, `tests/fuzz/`, the example's scenario. Questions: what is untested
or only tested on the happy path? Are scenarios asserting real outcomes or only that steps ran? Flakiness risks
(timing, ordering, shared state, files written beside the repo)? Do MM6-MM8 paths get regression coverage for the
changes made in shared code (GameDataLoader, MapAssetLoader, EventRuntime, GameMechanics stat fix, Party recruit,
save version bumps)? Gameplay integration gaps: MAW, Solo mode, turn-based combat, co-op refusal, journal, quest
markers, shops, Town Portal and Lloyd's Beacon into mod maps, death and respawn on mod maps, Android.

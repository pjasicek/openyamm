# Review and finish plan: modding docs, the example mod's hand-off, the paperdoll tools

Reviewer 1 of 3 (2026-12-20). Scope: `devdocs/modding/*`, `examples/mods/bloodmoon_isle/` as a hand-off, the
paperdoll and PC art tools. The engine and format (steps 5-7) and the content and art (step 8) have their own reviews;
where a finding belongs there it is marked **(overlap: engine)** or **(overlap: content)** and kept short.

Method: every path, command, flag, step key and table field in the five modding pages, the example's three READMEs
and `pack.sh` was checked against the code (`game/content/ContentModTableCatalog.cpp`, `ContentModMapAdditions.h`,
`ContentModManifest.cpp`, `ContentModSelection.cpp`, `game/scenario/ScenarioYamlLoader.cpp` and `ScenarioRunner.cpp`,
`openyamm-studio/cli/main.cpp`, `Commands.cpp`, `QueryCommands.cpp`, `core/Mods.cpp`, `core/Project.cpp`), and every
linked file was checked with `git ls-files`, `git check-ignore -v` and the `assets_source` submodule's own index.
Nothing was built or run.

## 0. The ten things that block a complete hand-off

1. **`pack.sh` cannot run on a fresh clone.** Line 31 copies `bloodmoon.lighting` from the mount, but nothing writes it
   there: `oymap install` never installs a `.lighting`; it only got there because the house README's "Lighting" step
   copies it from `output/bloodmoon/mount`, an earlier private run. With `set -e` the script stops.
2. **`pack.sh` and both Studio READMEs hard-code `tools/heavy.sh 8`.** `heavy.sh` waits until cap + 24 GB are free and
   then needs `systemd-run --user`. On a 16 or 32 GB machine, or without systemd (macOS, many WSL setups), it waits
   forever or fails. The index calls it optional, but the scripts do not treat it that way.
3. **`pack.sh` step 4 writes a wrong build into the example tree.** `oymap mod pack --build` builds each project into
   `<project>/build/` (`stageModProject`, `core/Mods.cpp:672`) without the mount, so the house's exit loses
   `entrance:house_door`: `studio/house/build/bloodmoon.lua` line 30 reads `evt.MoveToMap(0, 0, 0, 0, ...)` while the
   shipped `mods/bloodmoon_isle/maps/bloodmoon.lua` reads `evt.MoveToMap(0, -1024, 416, 512, ...)`. Both `build/`
   folders (2.9 MB, untracked, not ignored) would be committed with that trap in them. **(overlap: engine:** `mod pack`
   needs `--mount`, or must read the build from the `--out` of an earlier build.)
4. **The example and MAPS.md lean on an untracked project.** `level_generation/projects/bloodmoon/` (sources,
   README, `lighting.json`) is untracked: MAPS.md:41, :115, :146 and the house README (lines 4, 7, 12, 65-76) send the
   reader there and to `output/bloodmoon/mount`.
5. **`tests/scenarios/README.md` does not document the keys the modding index sends agents to it for.** The `mods:`
   root key (`fixture`, `enabled`, `user_data`) and `assert` keys `qbit_set`, `qbit_clear`, `inventory_any_member`,
   `held_item`, `dialog.action_label_present|absent`, `press_interact.expect.kind: event_target` and
   `select_topic.kind: map_transition_confirm` all exist in the runner but not in the README. Index line 189 says
   "Every step and key: tests/scenarios/README.md", which is not true.
6. **The paperdoll bench cannot be run locally.** Its base site (`index.html`, `bench.js`, `bench.css`, `layers/`,
   `openyamm_paperdolls.zip`) exists only on the server and in `output/pc_bench/` here, and the script that generated
   it is not in the repository or anywhere local (section 3).
7. **Kore is still cited** (index:84, MONSTERS.md:13-18, plan step 9 box 1) although the user decided its GLBs will not
   be published.
8. **The "uses every one of them" claims are false.** Index:18-19 and example README:3 say the example uses every
   kind of content. It has no `placed_monster_names`, no `map_stats` patch, no `add: actor` and no `stable_routes`.
9. **No way to look at a mod in a window with our runner.** `tools/run_game.py --isolated` has no option to bring a mods
   folder into its private user data, so the index's "Desktop look" (line 195) cannot show a mod. Only scenarios
   (`mods: fixture`) and a hand-run `--user-data` can.
10. **AGENTS.md makes an outside agent obey our machine's rules.** The heavy-job caps, the shared PC, the kill rules,
    Vulkan, Android and Discord all apply to us only. The modding index line sits at line 230 of AGENTS.md. Nothing at
    the top tells an outside agent where to start or which rules are ours alone.

## 1. Accuracy (wrong or stale items, with the fix)

### devdocs/modding/README.md

| Line | Problem | Fix |
|---|---|---|
| 13 | Dated "today (2026-12-20)": becomes stale as steps land. | Keep a date, but update it with every step; add the API version it describes (`api: "1.0"`). |
| 18-19 | "the example mod below uses every one of them": false (no `placed_monster_names`, `map_stats` patch, `add: actor`, `stable_routes`). | Either add them to the example (work package P3) or say "uses all but X, Y; fixtures `first_change` and `content_map_additions` show those". |
| 35-36 | The translation add-on as "partly there": correct today, but it must change when step 5 box 3 lands. | Replace with a TRANSLATIONS.md link (section 4). |
| 49-52 | "Check that list before you write a table file": correct, but an agent must read C++ to learn the fields. | Add a generated table reference (section 4, P5): `devdocs/modding/TABLES.md` from the catalogue's own `description` strings, checked by a unit test, or an `oymap mod tables` command. |
| 56-63 | Clone instructions: correct. Missing: the submodule's checkout size, and that `assets_source` is needed only for art work and cooks. | Say what works without the submodule (maps, tables, quests) and what needs it (textures, models, the bench build). |
| 65-66 | The build: correct. Missing: Map Studio's `build.sh` needs Ninja (`-G Ninja`); with `assets_source` present the first `openyamm` build runs every desktop cook (`OPENYAMM_COOK_ON_BUILD` is ON, `game/CMakeLists.txt:670`). | Add Ninja; mention `-DOPENYAMM_COOK_ON_BUILD=OFF` for a map-and-tables mod. |
| 67-70 | Prerequisites: `uv` (used by every Playwright command), MediaPipe (`delta_gate.py`), Node for `oymap studio`, the PartUV and sparrow venvs (optional) are missing. | Add them, each with the page that needs it. |
| 84-85 | Kore: "Kore's bindings only, as examples". | Delete the Kore bullet. Use Xeen's `assets_dev/worlds/xeen/models/actors.yml` (Xeen descriptors on MM6-MM8 models, e.g. `Xeen Giant A`, `Xeen Lich A`) and the Rise of Baa layer (`assets_dev/engine/layers/rise_of_baa/`: new descriptors, stats and models, sources `assets_source/engine/models/rob_*.glb`, published). |
| 86 | "Our server copy of the paperdoll bench: the hosted bench". | Replace with the local bench once it is in the repository (section 3). |
| 89-90 | Names one hard-coded path; there are more in scripts the pages send agents to: `mm6_heather_pc_20261217/run_codex.sh` (`REPO=`), `girle/run_A.sh`, `run_B.sh`, `repair_*/run.sh`; `mm6_bar1_claude/scripts/libpath.sh`, `mm6_gob2_claude/scripts/libpath.sh`, `mm6_natm_claude/scripts/libpath.sh` (point into `anim_library/`); `mm6_natm_claude/scripts/run_fit.py:36`; `mm6_gua_rebuild_claude/scripts/{codex_run,final_sheets,head_sheets,textures_all}.sh`; `CLAUDE_HD_MASTER_REFERENCES.md:86` (`codex exec ... -C /home/pjasicek/github/OpenYAMM`, the step-0 command every creature uses). | Fix at the source (P2): derive the root from the script's path (`Path(__file__).resolve().parents[n]`, `git rev-parse --show-toplevel`), `-C "$PWD"` in the playbook. Then drop the paragraph. |
| 91 | "heavy.sh ... optional": the example's own `pack.sh` hard-codes it. | Fix `pack.sh` (P1), then say how to opt in (`RESERVE_GB`, `HEAVY=`). |
| 97-98 | `id` rule incomplete. The game: 1-48 characters, starting with a letter, lower case letters, digits and `_`, not a reserved name (`engine`, `worlds`, `mods`, `game`, `standard`, `maw`, `mm6`...`mm9`, `xeen`, `hesper`, `rise_of_baa`, `summoner`, ...: `ContentModManifest.cpp:20`). | State it; name `oymap schema mod2` (the schema is embedded by `openyamm-studio/CMakeLists.txt:73`). Studio's own message says "2 to 32" (`core/Mods.cpp:718`), which is wrong **(overlap: engine)**. |
| 104-132 | The minimal mod omits `idRanges` domain names other than `maps`. | List the domains a mod uses today: `maps`, `qbits`, `items`, `npcs`, `npc_topics`, `npc_texts`, `houses`, `transport_locations`, `placed_monster_names` (spelled also `monster_names`); say that a declared domain keeps every fixed number inside it (`ContentModSelection.cpp:279`) and that a domain left out is checked only for collisions. |
| 134-137 | Key forms: only `world.<w>.map.<stem>` is shown. | Add `engine:npc/<n>`, `engine:boat/<n>`, `engine:stable/<n>`, `engine:qbit/<n>`, `engine:item/<n>`, `engine:house/<n>`, `engine:npc_topic/<n>`, `engine:npc_text/<n>`, `engine:transport_location/<n>`, `engine:placed_name/<n>` (from `numberedTable`), and the three operations' record forms (`append` record; `patch` `{target, expect, set, supersedes}`; `attach` `{target, <group>: <n>}`). |
| 148-150 | `tests/fixtures/content_mods/design/` "written before the tables were built". | Say whether the game loads them today (they are test fixtures); otherwise move them under the plan and stop listing them to modders. |
| 154 | "not yet committed (2026-12-20)". | Delete at commit. |
| 170-189 | Scenario keys: right, but see blocker 5; `mods: {fixture, enabled: [ids]}` is missing (NAMED_MODS.md documents `enabled`). | Add `enabled`; add the keys to `tests/scenarios/README.md` (P4). |
| 192-194 | Console: `--set debug.console=true` is right for desktop runs. The scenario's `console:` step needs no setting. | Say so. |
| 195-196 | "Desktop look" with `run_game.sh --isolated`: cannot load a mod (blocker 9). | Add `--mods <folder>` to `tools/run_game.py` (P4), then document it; until then document `./build/game/openyamm --user-data output/<name>` with `output/<name>/mods/`. |
| 209-210 | `mod pack` usage: correct (`--description` exists in `runMod`, missing only from `oymap help`, `cli/main.cpp:84`). | Fix the help text **(overlap: engine)**. |
| 216-221 | Says what the packer does not pack. Missing: `--build` writes into `<project>/build/` and resolves arrivals without a mount (blocker 3). | Document it, or fix `mod pack` first. |
| 229-233 | `mod install` without `--assets`: valid for `--layout named` (`Commands.cpp:328`), but the example README passes `--assets`. | Use one form in both pages. Say what `<user data>` is for a development run without `--user-data` (the game's `resolveUserDataRoot`) and recommend always passing `--user-data output/<name>`. |
| 234-236 | `enabled.yml` `format: 1` next to a format 2 mod looks like a mistake. | Say "the list's own format". |
| 236-237 | ZIP install, `oymap mod check`, release packs: planned. | Replace with links to PACKING.md when step 7 lands. |

### devdocs/modding/MAPS.md

| Line | Problem | Fix |
|---|---|---|
| 7 | `build.sh` needs Ninja. | Mention. |
| 41-44 | `level_generation/projects/bloodmoon/` "untracked today"; the example's sources "(being built)". | Delete the bloodmoon bullet; the example's `studio/isle/` and `studio/house/` are done and are the references. |
| 55-56 | `mod map-number --world mm7 --assets $A` proposes from the world's range, not the mod's. | `$O mod map-number --world mm7 --assets $A --mods <mods folder> --mod <id> [<project>...]`. |
| 96 | "(or the example mod's `studio/isle/` once it lands)". | It has landed: make `studio/isle/` the first choice, `odm_v2_vale` the second. |
| 115 | `bloodmoon/playtest.yml`. | `examples/mods/bloodmoon_isle/studio/house/playtest.yml` and `studio/isle/playtest.yml`. |
| 120 | Audit command shows `<stem>.blv` only. | `<stem>.blv` or `<stem>.odm`. |
| 133-153 | The bake recipe: indoor is proven (the example's BLV); outdoor is not proven for a mod map (the isle has no bake; `outdoor_materials.py` is broken, isle README step 6). | Say "outdoor bakes of a mod map: untested until the isle is baked" until P3 bakes it; then give the isle's real commands. |
| 146 | Profile to copy: `level_generation/projects/bloodmoon/lighting.json` (untracked). | `examples/mods/bloodmoon_isle/studio/house/lighting.json`. |
| 175-176 | Correct (`ContentModMapAdditionLimit` 256, events 62000-64899). | - |

### devdocs/modding/TEXTURES_AND_PROPS.md

| Line | Problem | Fix |
|---|---|---|
| 47-50 | "(or build openyamm, which runs the cook)": true only with `assets_source` present and `OPENYAMM_COOK_ON_BUILD` ON. The cooker `openyamm_model_texture_cook` is `EXCLUDE_FROM_ALL`. | Give `cmake --build build --target openyamm_model_texture_cook` explicitly. |
| 104 | Same cooker requirement for `install_model.py`. | Same. |
| 5-9 | "cannot ship new textures, models or decoration rows yet": correct today. | Rewrite when step 8 lands (section 4). |

### devdocs/modding/MONSTERS.md

| Line | Problem | Fix |
|---|---|---|
| 11-18 | Kore: `level_generation/projects/web_world2/kore/world/models/actors.yml` and the unpublished `assets_source/worlds/kore/models/` (not in the submodule's index). | Replace with Xeen's `actors.yml` (rebinding MM6-MM8 models under new descriptors) and the Rise of Baa layer (a complete new species package: `monster_data.append.txt`, `monster_descriptors.append.txt`, `actors.yml`, published `rob_*.glb` sources). |
| 73 | `mm8_m436_claude/requests/API_SETTINGS.md`: tracked. | - |
| 83-85 | "The playbook chooses clips from our private animation library first": right, but the playbook's own gate table names `retarget.py` on "the set" (the private humanoid pack), and the scripts' `libpath.sh` files hard-code `anim_library/`. | Add one sentence: "where the playbook says *the set*, use an MM9 donor (below)"; fix the `libpath.sh` files (P2). |
| 98-114 | Astra: the brief's stage 2 names `anim_library/` (`CLAUDE_ASTRA_BLENDER_ROUTE.md:49`). Said. Codex `gpt-6.3-astra` is our model name. | Keep; say outside agents use any coding model of that class. |
| 118-121 | Donors: correct. | - |
| 172-185 | `check_viewer.mjs` needs `google-chrome` on `PATH` (it spawns that binary). `hh_overseer_claude/viewer/` is tracked; say which model files its manifest needs. | Add both. |

### devdocs/modding/PCS_AND_PAPERDOLLS.md

| Line | Problem | Fix |
|---|---|---|
| 38-58 | Hosted bench only. | Section 3: local bench first, hosted copy second. |
| 60-64 | `test_site.py` takes a local folder or the https URL: correct. | Add the local form. |
| 66-71 | "Local copy ... not in git ... Use the hosted page." | Replace (section 3). |
| 77 | "two folders it cites (`../kreegan_race_20261216/`, `../mm9_pc_dolls/`) are absent": the second exists and is tracked as `level_generation/ui/hud_inventory/mm9_pc_dolls/` (`README.md`, `dolls.py`, `install.py`); only `codex_run.log` files cite it by the wrong relative path. The first was parked to `~/github/OpenYAMM-parked/` (2026-12-19). | Point to `hud_inventory/mm9_pc_dolls/` as the doll builder `girle_dolls.py` came from; say the Kreegan recipe is not published. |
| 86-90 | `portraits.py` "cannot run as it stands": true for `survey`, `prepare`, `extract`... (private `characters.json`, `mm9/`). But `girle_portraits.py` (tracked, the MM6 wrapper) exists; and `slot_usage()` runs (reads only tracked files), which `tools/pc_art/build.py` imports. | Mention `girle_portraits.py` and what parts of it run without our data. |
| 90 | `delta_gate.py` "playbook Prerequisites": the file is `level_generation/ui/mm6_heather_pc_20261217/delta_gate.py`, not the playbook's folder. | Give the full path. |
| 93 | `girle_dolls.py` `REPO` hard-coded. | Fix at the source (P2); drop the sentence. |
| 95 | "95.9-96.2 %": matches the heather README line 67 (edge-smoothed doll), while its line 28 gives 99.91-99.92 % (the workshop's match). Two different measures. | Name which bench view and score the target refers to. |

### examples/mods/bloodmoon_isle/README.md

| Line | Problem | Fix |
|---|---|---|
| 3 | "uses every kind of content a mod can add today": false (see index 18). | Same fix as the index. |
| 22-25 | "Not in it yet: a new monster species ... MONSTERS.md is how they are made": fine; "the mod's own Lua and translations": fine. | Update as P3 adds them. |
| 59-63 | The id ranges: correct (`mod.yml`). | Also say these blocks are the example's; a copy must move all of them, the game names the clash otherwise (said in line 62; keep). |
| 80-88 | "Play it": installs, then "start a new MM7 game", without the command. `mods` needs the console. | Give `./build/game/openyamm --user-data output/bloodmoon_play` (mods folder `output/bloodmoon_play/mods`) and `--set debug.console=true`, or `tools/run_game.sh --isolated ... --mods` after P4. |
| 92-102 | "Rebuild it": blockers 1-3. | Rewrite with the fixed `pack.sh` (P1): lighting kept when the BLV bytes are unchanged, otherwise the bake command; no `heavy.sh` unless asked; no build into `studio/*/build/`. |
| 116-127 | "Make your own from it": good. Missing: change the mod's `name`, `description`, `author`; renumber the map numbers in both `project.yml` `map_stats.id`; check names with `oymap mod map-number`. | Add. |

### examples/mods/bloodmoon_isle/pack.sh

- Line 18-23, 41: `tools/heavy.sh 8` (blocker 2). Use `${HEAVY:-}` (empty by default) or run `heavy.sh` only when
  `systemd-run` exists and `OPENYAMM_HEAVY=1`.
- Line 31: `bloodmoon.lighting` from the mount (blocker 1). Compare the newly built `bloodmoon.blv` with the mod's; keep
  the mod's `.lighting` when they are equal; otherwise delete the stale `.lighting` and print the bake command
  (MAPS.md "Lighting").
- Line 41-44: `mod pack --build` (blocker 3). Either drop `--build` and let `mod pack` read the builds of step 1 (needs
  `mod pack --build-dir`/`--mount`, overlap: engine), or keep writing only the two table files but into `output/`, and
  add `examples/mods/*/studio/*/build/` to `.gitignore`.

### examples/mods/bloodmoon_isle/studio/house/README.md

- Lines 4, 7, 12: "a copy of `level_generation/projects/bloodmoon/`" and "read its README for its design": the source is
  untracked. Either commit `level_generation/projects/bloodmoon/` (sources and README only, not `build/`), or move its
  design notes into this README and describe the copy as history. Recommended: the latter, so the example is
  self-contained.
- Lines 63-76: "Lighting" copies from `output/bloodmoon/mount`. Rewrite: the mod's committed `bloodmoon.lighting` is the
  bake of this BLV; `cmp` the new build against `mods/bloodmoon_isle/maps/bloodmoon.blv`; re-bake with this folder's
  `lighting.json` when they differ (full command, without `heavy.sh` by default).
- Line 30 "(line 1232)": fragile line reference; name the object id instead.

### examples/mods/bloodmoon_isle/studio/isle/README.md

- Lines 50-52, 131-132, 166, 177, 193: `tools/heavy.sh` in every command; say it is our machine's wrapper and optional.
- Line 159-161: `openyamm-studio/calibration/outdoor_materials.py` broken. **(overlap: engine)**: fix it and drop the
  local `terrain_materials.py` copy, or keep the copy and stop calling the Studio script broken in the hand-off docs.
- Line 209: "Not done: an outdoor lighting bake": keep until P3 bakes it.

### Other pages

- `devdocs/NAMED_MODS.md:165` "Saves do not record which mods were on": true of format 1 only; add "(format 1; content
  mods do, see below)".
- `devdocs/plans/MODDING_IMPLEMENTATION.md:359-360` step 9 box 1 names Kore as the candidate creature: drop it (user
  decision); the content reviewer proposes the replacement.
- `devdocs/plans/MODDING_IMPLEMENTATION.md:371-373` box 3 is ticked although "run them locally" is not possible: untick
  until section 3 is done.
- `packaging/MODDING.md:45-47`: a release player gets one sentence about named mods. It needs a "Content mods" section
  (install a ZIP, enable, new game, saves, refusals, where the log says why); the release criteria (plan line 412)
  ask for it.
- `openyamm-studio/cli/main.cpp:84-88` (`oymap help`): `mod install` shown as needing `--assets`, `assets --kind` shown
  as `decoration|texture` only (`QueryCommands.cpp:613` takes `monster|item|sound` too), `mod pack` without
  `--description`. **(overlap: engine)**.
- `game/app/main.cpp:90` usage still lists `--scenario ... kreegan` for `--headless-validate-actor-models` (parked
  content). **(overlap: engine)**.

Checked and correct: every `mapStatsFields()` name the index cites; the `ContentModMapAdditions.h` grammar in MAPS.md and
the index; the example's tables against their descriptors (`hand_ins` `topic` field, `npcs` attach group `topics`,
`boat_routes` attach group `destinations`, `transport_locations` weekdays and `direction` 0-2047, `bolster_maps`
markers, `items` `content_flags`); every scenario step used in `bloodmoon_isle.yml` exists in the runner; `oymap`
`new --stats-id`, `render`/`audit`/`solve`/`things` on a project folder (`takeWorld` accepts a project and infers the
world of a map path), `export --pretty --out`, `assets --kind monster|item|sound`, `mod pack --description`;
`render_paperdoll_equipment_preview.py` has `--extra-items-table`, `--extra-complex-picture-table`, `--character-ids`;
`tools/creature_workspace.py claim` flags; `tools/creature_meshy.py` reads `MESHY_API_KEY` (an outsider's single key
works; `MESHY_API_KEY_BACKUP` is optional); `ItemTable.cpp:1088` doll types 0-5; `character_data.txt` rows 39 and 89.

## 2. Agent usability: from zero to a working mod

### The walk an outside agent takes, and where it stops

| Step | Works? | Where it stops |
|---|---|---|
| Clone, submodule over HTTPS | yes | Needs to know the submodule is large and only for art. |
| Read AGENTS.md (loaded automatically) | partly | Maintainer rules (heavy.sh caps, shared PC, kill rules, Vulkan, Android, Discord, `AI:` notes) read as binding; the modding line is at line 230. |
| Build the game | yes | First build may cook every asset (`OPENYAMM_COOK_ON_BUILD`). |
| Build Studio | likely | Ninja not listed. |
| Copy the example, renumber | yes | Field and key reference must be read from C++ (no TABLES.md). |
| Rebuild maps with `pack.sh` | **no** | Blockers 1, 2, 3. |
| Bake the dungeon | only by reading two pages | Profile and the copy source point to untracked paths (MAPS.md:146, house README). |
| Play the mod headless | yes | Scenario keys partly undocumented (blocker 5). |
| Look at the mod in a window | **no** with `run_game.sh` | Blocker 9. |
| Share the mod | yes (zip by hand) | ZIP install and `mod check` are step 7. |
| New art, monsters, PCs | dev checkout only | Scripts with `/home/pjasicek` and `anim_library/` paths (index table line 89-90 above); bench not local. |

### Linked files that are not in git

Not yet committed (expected to be committed with the feature; the hand-off fails if any is left out):
`devdocs/modding/*.md`, `devdocs/plans/{CONTENT_MODS,MODDING_IMPLEMENTATION,MOD_TABLES,MOD_LUA_API}.md`,
`examples/mods/bloodmoon_isle/**`, `tests/scenarios/mods/{bloodmoon_isle,content_map_additions,
content_mod_maw_failure}.yml`, `tests/scenarios/mods/fixtures/{content_map_additions,content_mods}/`,
`tests/fixtures/content_mods/{first_change,design}/`, `tests/ContentModSelectionTests.cpp`,
`game/content/ContentMod*.{h,cpp}`, `openyamm-studio/schema/mod2.schema.json`.

Untracked and **not** meant to be published as they are, yet linked: `level_generation/projects/bloodmoon/` (MAPS.md:41,
:115, :146; house README), `output/bloodmoon/mount` (house README:68-73).

Ignored by design and correctly described as absent: `anim_library/` (only README), `mm9/`, `reference/`, `output/`,
`openyamm-studio/build/`, `build/`, `assets_source/worlds/kore/` (not in the submodule's index).

Tracked and fine: every creature, texture, prop and PC script and playbook the pages name (138 paths checked), except
`level_generation/creatures/mm6_rat_claude/build_runtime.sh` (it is `scripts/build_runtime.sh`; MONSTERS.md:89 lists it
after `scripts/...` names, so readable, but give the full path).

### Playbooks an outside agent is sent to

| Page | Private dependencies | Verdict |
|---|---|---|
| `CLAUDE_HD_MASTER_REFERENCES.md` | `-C /home/pjasicek/github/OpenYAMM` (line 86); `native/` inputs (their own game data) | Fix line 86. |
| `CLAUDE_CREATURE_TEXTURES.md` | none found | Usable. |
| `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` | "the set" = the private humanoid pack (gate G3, lines 25, 61, 111, 225); reference projects' `libpath.sh` | Needs a one-line substitution rule in MONSTERS.md and fixed `libpath.sh`. |
| `CLAUDE_QUADRUPED_PLAYBOOK.md` | `native/` (2 mentions, own data) | Usable. |
| `CLAUDE_ASTRA_BLENDER_ROUTE.md` | `anim_library/` (line 49), our model name | Usable with MONSTERS.md's note. |
| `claude_shared/TEXTURE_QUALITY_PASS.md` | `creature_meshy.py` lease lock (fine) | Usable. |
| `textures_x4/PLAYBOOK.md` | local `inventory.json`, `ledger.jsonl` (rebuildable) | Usable for shipped textures, as the page says. |
| `.agents/skills/creature-to-3d/SKILL.md` | `anim_library/README.md`, `meshy_anim_library.py`, budgets for our accounts | A skill an outside Codex will auto-load: add an "outside modder" line pointing to MONSTERS.md donors. |

### What the index should add for outside agents

- A short "Rules for outside agents" section: which AGENTS.md rules apply (core rules, coding style when touching the
  engine, never edit generated Lua, install models only with `install_model.py`, assets_dev hard links), and which
  are ours (heavy.sh caps and the shared-PC paragraph, kill rules, Vulkan, Android cooks, Discord, release steps,
  review notes, staging rules).
- Where to keep a mod's sources: their own folder or repository; a fork only if they change the engine; scratch under
  `output/`.
- AGENTS.md: one sentence right after its first paragraph: "Making a content mod as an outside modder? Start at
  devdocs/modding/README.md; its 'Rules for outside agents' says which rules below apply to you." Keep the index line
  in the Topic Index too.

## 3. The paperdoll tools hand-off

### Where things are now

| Part | Where | In git? |
|---|---|---|
| Bench base: `index.html` (9.8 KB original, 17 KB with the PC section), `bench.js` (29 KB; line 2 is generated data `const D = {...}`), `bench.css` (7 KB) | server `/var/www/oyeditor/paperdoll/`; local copies `output/pc_bench/original/` (2026-11-26) and `output/pc_bench/site/` | no |
| `layers/`: 511 PNGs, 19 MB (per-body doll layers `t<T>b<id>_*`, per-type `t<T>_*`, reference items `ref_*`) | same | no |
| `openyamm_paperdolls.zip`: 18 MB, 157 files (`paperdolls/README.txt`, `index.html` guide 46 KB, `manifest.json`, `bench/` layers and refs, `type0..4/` dolls, masks, zones, Full Plate example) | same | no |
| PC tabs: `tools/pc_art/{workshop.html,workshop.js,workshop.css,archive.js,build.py,frames.txt,test_site.py,README.md}` | repo | yes |
| PC tab output `pc/`: 135 MB (330 portrait and layer PNGs 14 MB, `gear/` 121 MB, `data.js`) | written by `tools/pc_art/build.py` | no (must stay generated) |
| Old reviewer `tools/paperdoll_review/` | code tracked; `catalog.js`, `native/`, `data/` ignored (`.gitignore:61-63`) | needs the private HUD authoring bank |
| Generator of the bench base (`bench.js` data, `layers/`, the ZIP) | **not found**: not in the repo, not under `level_generation/` or `output/`, no deploy script (`packaging/server/README.md` and `deploy_hosted.sh` cover Map Studio only) | no |

`tools/pc_art/build.py` runs from the public repository once a base site exists: it reads `assets_dev` tables and
`icons_x2`, `assets_source/engine/icons_x2/<diamond>.png` (tracked in the submodule), imports `slot_usage()` from
`level_generation/ui/hud_inventory/mm9_pc_portraits/portraits.py` and `extract_transparent_portraits.py` (both
tracked; `slot_usage` reads only tracked files) and `render_paperdoll_equipment_preview.py`. It asserts that the
ZIP's published `mask_body_*` equal the assembled alpha of the first body of each type, so those masks are derivable.

Licences and privacy: every image in `layers/`, the ZIP and `pc/` is derived from art already distributed in the
repository (`assets_dev/engine/icons_x2`, MM9 item art in `assets_dev/worlds/mm9/icons`), so committing it adds no
new class of content; it falls under the README's "original Might and Magic assets ... not covered by the code
licence" note like `assets_dev`. The code and the authored guides (zones, mask guides, the ZIP's `index.html` and
README) are ours under GPL-3.0-or-later. No private paths or names in `bench.js`, `bench.css`, `index.html`; the ZIP's
`index.html` loads Google Fonts (works offline with fallback fonts). Nothing secret.

### Recommendation

Commit the code and the authored parts; generate the art from `assets_dev`, as `tools/pc_art/build.py` already does
for the PC tabs. Committing 37 MB of derived PNGs and a ZIP that go stale whenever `character_data.txt` or an armour
changes would duplicate `assets_dev`.

Files to add, under a new `tools/paperdoll_bench/`:

| File | Source | Size |
|---|---|---|
| `index.html` | `output/pc_bench/original/index.html` (the base without the PC section; `pc_art/build.py` inserts it) | 10 KB |
| `bench.js` | `output/pc_bench/site/bench.js` with line 2 (the data) moved to a generated `bench_data.js` loaded before it | 28 KB |
| `bench.css` | as is | 7 KB |
| `guide/index.html`, `guide/README.txt` | from the ZIP (`paperdolls/index.html`, `README.txt`) | 47 KB |
| `guide/*_zones_*.png`, `*_mask_guide.png`, `mask_foot_exclusion.png` per type | from the ZIP, if the generator cannot derive them | about 60 KB |
| `build_site.py` (new) | writes `bench_data.js`, `layers/`, `openyamm_paperdolls.zip` from `assets_dev` (character, doll type and complex picture tables, `icons_x2`), then calls `tools/pc_art/build.py` | - |
| `README.md` (new) | how to build, serve, test, deploy | - |
| `deploy.sh` (new, maintainers) | `rsync` of a built site to the server, so the hosted copy always equals a repository build | - |

Before writing `build_site.py`, the implementer asks the user whether the original generator survives somewhere (an
older session's scratch, the server). If not, rebuild it by reading the committed `bench.js` data and the ZIP's
`manifest.json` and `bench/data.json`, and prove it with a byte or pixel comparison against `output/pc_bench/original/`
(and the server copy, fetched once with the user's approval: this review made no network call, so whether the server is
newer than the 2026-11-26 local copy is unknown).

Fallback if the generator cannot be rebuilt in this hand-off: commit `layers/` and the ZIP as they are (37 MB) under
`tools/paperdoll_bench/site/` with a README saying they are a snapshot of 2026-11-26 and which table changes make them
stale. Never commit `pc/` (135 MB, generated).

How to run it locally (the README and PCS_AND_PAPERDOLLS.md give exactly this):

```sh
python3 -B tools/paperdoll_bench/build_site.py --out output/paperdoll_bench/site    # base, layers, ZIP, PC tabs
uv run --with playwright python tools/pc_art/test_site.py output/paperdoll_bench/site --captures output/paperdoll_bench/shots
python3 -m http.server 8899 --bind 127.0.0.1 --directory output/paperdoll_bench/site
# open http://127.0.0.1:8899/ (#portraits, #paperdolls)
```

Also: `tools/pc_art/README.md` lines 15-28 replace the `rsync -a server:...` start with the command above;
`level_generation/ui/hesper_paperdoll/scripts/paperdoll.py:38-40` and its README:86-87 and
`mm6_heather_pc_20261217/bench_check.py:3` point at `output/hesper_hive/KP/bench` and `output/pc_bench/site`; switch them
to `output/paperdoll_bench/site` built by `build_site.py`.

### PCS_AND_PAPERDOLLS.md after the change

- "The bench" section: local build first (the four commands above), hosted URL second ("the same page, built from this
  repository by `tools/paperdoll_bench/deploy.sh`").
- "Automating it": `test_site.py` and `bench_check.py` on the local folder; keep the https form as an option.
- "Local copy" paragraph: delete. `tools/paperdoll_review/`: one line, "maintainers only (needs the private HUD
  authoring bank)".
- Fix lines 77, 86-90, 93 as in section 1.
- When step 8's "PCs and dolls" lands: replace "What ships today" with the mod tables for portraits, roster rows,
  doll layers and item art, and a worked example in the example mod (section 4).

## 4. What the docs must gain as the remaining steps land

| Step lands | Docs to write or change |
|---|---|
| 5, open parts (PO catalogues, quest markers, shop stock, `item_effects`, ground models) | TRANSLATIONS.md (below); index "Works today" list; example README (markers on Vela, a merchant if added); `tables` reference regenerated. |
| 6, Lua subset | `devdocs/modding/SCRIPTS.md`: `scripts:` in `mod.yml`, the public names from the one source the plan requires (`MOD_LUA_API.md`), contexts, limits, errors with locations, how hand-ins and scripts share one operation, a worked script in the example (e.g. a kill-credit or a choice on the isle) and its scenario; the generated reference (Studio's declarations) linked, not copied. |
| 7, packing, check, ZIP, Mods page | `devdocs/modding/PACKING.md` (or fold into the index's "Packaging"): `oymap mod pack --format 2` with everything it writes, `oymap mod check` and its report, the headless game check, ZIP layout and limits, install from ZIP, release-pack testing. `packaging/MODDING.md` "Content mods" for players (install, Mods page, enable order, restart, saves, recovery). The example's ZIP and how it was made. |
| 7, `tools/l10n.py` mod target | `devdocs/modding/TRANSLATIONS.md`: marked fields, `languages/<lang>/text/mod.po`, the translation add-on (`translation_for`), `l10n.py` extract/update/check for a mod, `qps`; a Czech (or `qps`) catalogue in the example and a scenario that shows it. |
| 8, monsters, art, sounds | MONSTERS.md "What ships today" becomes the mod route: monster rows, descriptor rows, `actors.yml` binding and models in the mod's `assets/`, sounds; the example's own species with its scenario steps (placed, encounter, attack, death, drops). TEXTURES_AND_PROPS.md: textures and decoration rows and bindings in a mod (cooked or source files, the cook command for a mod). PCS_AND_PAPERDOLLS.md: portraits, roster and doll rows in a mod. MAPS.md: additions to indoor maps, chests and spawns as additions, the sky theme. |
| Every step | `devdocs/modding/TABLES.md` regenerated; the index's "What a content mod can do" and "Planned" lists; NAMED_MODS.md "as built"; plan boxes and "As built" blocks. |

### Proposed final shape of the index

```
devdocs/modding/
  README.md                 entry: what a mod is, rules for outside agents, prerequisites, a 10-line quick start
                            (copy the example, renumber, pack, check, play), page map, API version and date
  FORMAT.md                 mod.yml fields, idRanges domains, key forms, operations, refusals and what they mean
  TABLES.md                 generated from ContentModTableCatalog (fields, types, ranges, operations, groups)
  MAPS.md                   new maps, additions to shipped maps, lighting, sky
  SCRIPTS.md                the Lua subset (step 6)
  TRANSLATIONS.md           PO catalogues, translation add-ons, l10n.py mod target
  PACKING.md                pack, check, ZIP, install, release packs, sharing
  TESTING.md                scenarios with mods (all keys), run_game with --mods, logs, console
  TEXTURES_AND_PROPS.md     art in a mod
  MONSTERS.md               species in a mod, both routes, donors
  PCS_AND_PAPERDOLLS.md     PCs and dolls in a mod, the local bench
examples/mods/bloodmoon_isle/README.md   the example: every feature, where each lives, rebuild, check, copy
```

The README keeps everything an agent needs on its first read; the rest is reference. Testing and packaging move out
of the README once they grow past a screen each.

## 5. Hand-off checklist (what "complete" means)

Committed:

- [ ] `devdocs/modding/*` (section 4 shape), `devdocs/plans/{CONTENT_MODS,MODDING_IMPLEMENTATION,MOD_TABLES,
  MOD_LUA_API}.md`, `devdocs/NAMED_MODS.md`, `packaging/MODDING.md` "Content mods", `tests/scenarios/README.md` mods
  keys, the AGENTS.md pointer and index line.
- [ ] `examples/mods/bloodmoon_isle/`: `README.md`, `pack.sh` (fixed), `mods/enabled.yml`, `mods/bloodmoon_isle/**`
  (manifest, tables, maps with `.lighting`, terrain materials), `studio/isle/` and `studio/house/` project files
  (`project.yml`, `plan.yml`, `sketch.yml`, `atmosphere.yml`, `rooms.yml`, `objects.yml`, `wiring.yml`,
  `ids.lock.yml`, `lighting.json`, `playtest.yml`, `tour.yml`, `make_heights.py`, `terrain_materials.py`, READMEs).
- [ ] `tools/paperdoll_bench/` (section 3).
- [ ] The engine, Studio and test files of the feature (the other reviews list them).

Generated, and whether to commit it:

| Path | What writes it | Commit? |
|---|---|---|
| `mods/bloodmoon_isle/maps/*.blv,*.odm,*.scene.yml,*.lua` | `pack.sh` from the mount | **Yes**: the mod is the deliverable and a test fixture; a player must not need Studio. `pack.sh` reproduces them. |
| `mods/bloodmoon_isle/maps/bloodmoon.lighting` (6.5 MB) | a Blender bake | **Yes**: a bake needs Blender and Cycles; record the BLV hash it belongs to (the bake's own record, or a line in the README). |
| `mods/bloodmoon_isle/tables/maps.yml`, `bolster_maps.yml` | `oymap mod pack` | Yes (they are mod content). |
| `mods/bloodmoon_isle/assets/terrain_materials/*` | `terrain_materials.py` | Yes. |
| `studio/*/build/` (2.9 MB, house `build/bloodmoon.lua` wrong) | `oymap build` / `mod pack --build` | **No**: add `/examples/mods/*/studio/*/build/` to `.gitignore`. (Studio's own `openyamm-studio/examples/s6_*/build/` are tracked; that precedent does not fit here because the mod already holds the built maps.) |
| `studio/*/.oymap/` | oymap | No (the isle's has its own `.gitignore`; add one to the house or a root rule). |
| `output/bloodmoon_isle/**` | `pack.sh` | No (ignored). |
| The example ZIP | step 7 packer | Attach to the release; keep the first released ZIP as a regression fixture (plan release criteria), not in git unless a test reads it. |

Also: add `/examples/mods/** -text` (or per-extension `-text`) to `.gitattributes`, so line-ending conversion cannot
change the bytes a save fingerprints and the released ZIP's regression fixture.

Green before hand-off:

- [ ] `openyamm_unit_tests` focused cases (`*content mod*`, `NamedModsTests`, `ContentModSelectionTests`,
  `AssetFileSystemTests`) and the full shard run; `openyamm-studio` tests (`ContentModTests.cpp`).
- [ ] Scenarios: `tests/scenarios/mods/*.yml` (named on/off, `content_map_additions`, `content_mod_maw_failure`,
  `bloodmoon_isle`), both Studio playtests of the example, and the co-op `run.sh` with and without `COOP_LINE` (the
  format 2 refusal).
- [ ] `bash examples/mods/bloodmoon_isle/pack.sh` from a clean clone (no `output/`, no `heavy.sh`) leaves
  `git status examples/` clean.
- [ ] The same mod installed from the step 7 ZIP and played through the scenario; release-pack check, which needs the
  release workflow's sparse checkout (`.github/workflows/packages.yml:689`, `/tests/scenarios/` only) to include
  `/examples/mods/` if the example joins `tests/scenarios/release/scenarios.txt` **(overlap: engine)**.
- [ ] A docs check: a script (P5) that extracts every path in `devdocs/modding/*.md` and the example READMEs and fails
  on untracked, ignored or missing targets and on `/home/` paths (the method of this review, kept).
- [ ] The local paperdoll bench builds and `test_site.py` passes on it.

Plan and notes:

- [ ] Plan step 9 boxes ticked only when true (box 1 needs the monster; box 3 the local bench); "As built" blocks
  updated; NAMED_MODS.md "as built" matches; AGENTS.md line present; the auto-memory note updated.

## 6. Ordered work packages

Each package is independent unless it says otherwise. File lists are what each package touches.

**P1. Make the example rebuildable from a clean clone** (first; blocks P3).
- `examples/mods/bloodmoon_isle/pack.sh`: no `heavy.sh` by default (`HEAVY` opt-in); lighting kept when the built BLV
  equals the mod's, else removed with the bake command printed; no `mod pack --build` into the studio folders
  (needs the engine reviewer's `mod pack` option, or packs into `output/` and copies only the two tables).
- `examples/mods/bloodmoon_isle/studio/house/README.md`: self-contained (design notes moved in, lighting from the mod's
  committed bake, no `output/bloodmoon/`, no `level_generation/projects/bloodmoon/`).
- `examples/mods/bloodmoon_isle/studio/isle/README.md`, `README.md` (Rebuild it, Play it with the command).
- `.gitignore` (`/examples/mods/*/studio/*/build/`, `.oymap/`), `.gitattributes` (`/examples/mods/** -text`).
- Delete `examples/mods/bloodmoon_isle/studio/*/build/` (absolute literal paths, after `ls`).
- Check: clean-clone `pack.sh`, then `git status` clean, then the scenario.

**P2. Remove private paths from what the pages link.**
- `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md:86`.
- `level_generation/ui/mm6_heather_pc_20261217/{girle_dolls.py,run_codex.sh,girle/run_A.sh,girle/run_B.sh,
  girle/repair_*/run.sh}`.
- `level_generation/creatures/{mm6_bar1_claude,mm6_gob2_claude,mm6_natm_claude}/scripts/libpath.sh` (repo-relative
  root; `anim_library` resolved from the root and its absence reported), `mm6_natm_claude/scripts/run_fit.py`,
  `mm6_gua_rebuild_claude/scripts/{codex_run,final_sheets,head_sheets,textures_all}.sh`.
- `.agents/skills/creature-to-3d/SKILL.md`: an outside-modder line (donors instead of `anim_library`).
- Then drop README.md:89-90 and PCS_AND_PAPERDOLLS.md:93.

**P3. Finish the example's coverage** (after P1; **overlap: content** for the creature, engine for sky).
- `mods/bloodmoon_isle/`: a `placed_monster_names` row for the shrine guards (their numbers from
  `studio/isle/ids.lock.yml`), a `map_stats` patch of a shipped map or a second `out09.yml` `add: actor`, and a stable
  route if any mod-reachable stable exists; or state in both READMEs which fixture shows each.
- Outdoor bake of the isle once `outdoor_materials.py` works; the sky theme when a mod can carry `sky.yml`; the
  creature when step 8 lands.
- `tests/scenarios/mods/bloodmoon_isle.yml` steps for each added feature.

**P4. Testing docs and tools.**
- `tests/scenarios/README.md`: a "Content mods" paragraph with the `mods:` root key (`fixture`, `enabled`,
  `user_data`) and the assert and step keys listed in blocker 5.
- `tools/run_game.py` and `tools/RUN_GAME.md`: `--mods <folder>` copies a mods folder into the isolated user data.
- `devdocs/modding/README.md` "Testing" (or the new TESTING.md).

**P5. Reference pages that cannot go stale.**
- `devdocs/modding/TABLES.md` generated from `ContentModTableCatalog.cpp` descriptions (a small tool, or
  `oymap mod tables` / a game `--print-content-mod-tables`), with a unit test that fails when the page differs
  (**overlap: engine** for where the command lives).
- `devdocs/modding/FORMAT.md` (mod.yml, ids, idRanges domains, key forms, operations).
- `tools/check_modding_docs.py`: the path checker of section 5.

**P6. Paperdoll bench in the repository** (section 3).
- New `tools/paperdoll_bench/{index.html,bench.js,bench.css,guide/...,build_site.py,README.md,deploy.sh}`.
- `tools/pc_art/README.md`, `tools/pc_art/build.py` (default site path, read the data from `bench_data.js`),
  `level_generation/ui/hesper_paperdoll/scripts/paperdoll.py` and README, `mm6_heather_pc_20261217/bench_check.py`.
- `devdocs/modding/PCS_AND_PAPERDOLLS.md` as in section 3.
- Asks the user once whether the original generator exists and before any `rsync` from the server.

**P7. Page fixes from section 1** (after P1, P2, P4, P6 so the text describes what exists).
- `devdocs/modding/{README,MAPS,TEXTURES_AND_PROPS,MONSTERS,PCS_AND_PAPERDOLLS}.md`,
  `examples/mods/bloodmoon_isle/README.md`, `devdocs/NAMED_MODS.md:165`, `devdocs/plans/MODDING_IMPLEMENTATION.md`
  (step 9 box texts, Kore, box 3), `AGENTS.md` (top pointer and "Rules for outside agents" in the index).

**P8. Pages for the remaining steps** (as each step lands; section 4).
- `devdocs/modding/{SCRIPTS,TRANSLATIONS,PACKING}.md`, `packaging/MODDING.md` "Content mods", updates to MONSTERS,
  TEXTURES_AND_PROPS, PCS_AND_PAPERDOLLS, MAPS; the example gains each feature with its scenario steps.

**P9. Final hand-off pass** (last).
- Run the section 5 checklist; `tools/check_modding_docs.py`; remove "not yet committed" and dated caveats; tick the
  plan; update NAMED_MODS.md "as built" and the auto-memory note.

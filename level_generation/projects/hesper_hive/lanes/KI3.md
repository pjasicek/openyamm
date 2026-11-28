# KI3

Lane KI3 of the Hesper program: DECISIONS H-99, the nine missing implants and the Pyre Crown guard (2026-11-27).
Backups of every file before the change: `lanes/KI3/orig/` (the Vharakesh project's generated files in
`orig/vharakesh_project/`, the installed map Lua as `orig/hh_vharakesh.installed.lua`).

## What changed

- `world/source/directives.yml`: QBits `pyre_crown: 120080` and `archive_vault: 120081` in `qbits`; items on Crack the
  Clutch (chitin_graft), Cut out the Gullet (reflex_mesh), The Ossuary Tyrant (hunters_eye), Bank the Forge
  (+ember_lattice), Marked: Huntmaster Vreth (+hunters_eye); kill entries conductor (+converter), mraal
  (+adrenaline_gland), xith (+kinetic_coil), hierarch (+siphoner); high_pyre `sets: [120080]`. The kills comment says
  every entry needs `sets`.
- **`world/tools/build_world.py` changed** (for lane KP and anyone else running it): `resolve_reward_items()` now
  resolves Directive and kill items alike (items.yml key or engine id; an unknown key is a BuildError, before it went
  into the kill's Lua as a string); a kill entry without `sets` is a BuildError and its bits are range-checked;
  `build_items` records implant names (`ctx.shared['implant_names']`) and `hesper_data.lua` gets
  `HesperData.implants = {[id] = name}` (13 rows). Kill entries already accepted item keys; no generated Lua edited.
- `world/events/common/hesper_common.lua`: `pay()` gives implants identified (`evt.GiveItem(id, {identified = true})`,
  as the Archive lectern) and returns their names; `withImplants()` appends `(Implant: <name>.)` to the Lantern line
  through `tr("{line} (Implant: {item}.)", ...)`, so the line names the implant (one status line, the Lantern's text
  and the implant together). Used by `Hesper.complete` and the kill entries.
- `world/events/common/hesper_crown.lua`: `Hesper.archiveVault()`: false while `hh_archive_vault` is 0; the first
  opening sets QBit 120081, gives the Mirror Carapace identified and says "An Ancient graft rests in the vault's
  cradle. (Implant: Mirror Carapace.)"; returns true (the chest opens).
- `maps/vharakesh/gen.py` (`thing:archive_vault`): condition `{'lua': 'Hesper.archiveVault()'}`. Only the map Lua was
  regenerated: gen.py + `oymap fmt` (sketch.yml differs from before only in that condition and its note), `oymap build`
  into `output/hesper_hive/KI3/vbuild` (7 s): the odm and scene.yml are byte-identical to the installed ones, so the
  installed bake still matches; the Lua differs only in event 140's condition. Installed: `hh_vharakesh.lua` and
  `hh_vharakesh.studio.yml` (new project revision) only. No map rebuild, no bake.
- Test: `tests/ki3_implant_sources.yml` (in the suite's `tests/*.yml`).
- Tools: `lanes/KI3/run.sh` (scenarios on a root, cap 6 slot), `lanes/KI3/hesper_suite.sh` (V-Q's suite with
  `KI3_ROOT` and `KI3_SUITE`).
- V-LS: `tools/build_lua_inventory.py` (implant sources, kill/Directive items, the Pyre guard, line cites re-mapped),
  `tools/loot_stats.py` (KILL_ITEMS, DIRECTIVES, VAULT_IMPLANTS), `tools/write_report.py` (texts); rerun:
  `lua_inventory.json`, `loot_stats.json` count 14 implants in every setup; README updated. Pre-KI3 copies `*.pre_ki3*`.

## Log

- 12:5x private root `output/hesper_hive/KI3/proot` (campaigns/languages symlinks, `engine` a hard-linked copy of
  `W/engine_package`, `worlds` a hard-linked copy; the changed files written by copy and rename, the map's files
  unlinked before `oymap install`, the cinematics file put back after it).
- ki3_implant_sources on the private root: passes (89 steps). Kills on hh_d05 (evt.KillMapActor is indoor-only), two
  of each boss (three Brood Mothers with D05's placed one): each implant once,
  status lines e.g. "The Brood Mother is dead. Her clutch will not hatch again. (Implant: Chitin Graft.)"; Hunter's
  Eye 2 after Tyrant and Vreth; Pyre Crown 1 after two High Pyres and still 1 after two more; vault on Vharakesh:
  sealed before Purge the Ruins, then the Mirror Carapace once; identified checked on the Directive and vault paths.
- Kreegfall load on the private root: passes.
- 13:00-13:27 the full Hesper suite on the private root (`lanes/KI3/hesper_suite.sh`, two halves in two slots;
  `output/hesper_hive/KI3/proot_A/summary.txt`, `proot_B/summary.txt`): **66/66 pass** (44 tests/*.yml with the new
  ki3_implant_sources and ki2_effects, the known Kinetic Coil flake, passing this time; D01-D14 playtests, jump,
  finale, queen and D13 exit tests, Kreegfall walk and encounter, Vharakesh route). Kreegfall has no route.yml; its
  walk.yml and encounter.yml are its route tests. Baseline was 64/65 (V-Q).
- 13:28:42 **shared-root install** (`output/hesper_hive/KI3/install.sh` under `world_install.lock` and the
  hh_vharakesh map lock): the five files only (three common Lua, hh_vharakesh.lua, hh_vharakesh.studio.yml), copy and
  rename. Not through build.py: lane KP's `complex_item_pictures.txt` was pending in world/ (`build.py --check`), and
  a package install would have carried it. After the install the shared root equals the private root
  (`diff -rq` clean) and `build.py --check` lists only KP's table, so KP's next build.py run copies nothing of mine.
- After the install, shared root: Kreegfall load passes, ki3_implant_sources passes; windowed minimized loads of
  Vharakesh (Gap mouth) and D04, 40 s each: exit 0, 0 "load failed", 0 Lua errors
  (`output/hesper_hive/KI3/logs/ki3_win_*.game.log`).
- V-LS rerun (400 campaigns, 70 s): implants 14 in every setup (Hunter's Eye 2, every other type 1); items +10
  (Standard 942, MAW 1,408, Nightmare 1,324).

## Left open

- `tools/l10n.py extract` not run: the Hesper Lua is outside assets_dev, so its new `tr()` texts ("{line} (Implant:
  {item}.)", "Implant: {item}.", the vault line) reach the templates only when Hesper's Lua is extracted.
- The QBit table in `lanes/V-W.md` ("QBits") does not list 120080/120081; directives.yml declares them.
- The kill hook still runs twice per kill by design; every pay path is now QBit-guarded (build_world.py enforces it
  for kill entries).

## Common rules for the K7b creature agents (lane K7b, Hesper map 1; repository /home/pjasicek/github/OpenYAMM)

You are a production sub-agent of lane K7b (Creepmire creatures). The lead keeps `lanes/K7b.md`; you keep your own
project's `README.md` and `creature_3d_progress.json` current at every step so a fresh session can resume.

### Read first (fully)
- `level_generation/projects/hesper_hive/MAP1_PLAN.md` (rules), `DECISIONS.md` (H-3 palette, H-4 rework route, H-5/H-11
  pods as actors, H-7 sizes/tiers, H-47 stand-ins, H-52 egg clusters, H-54), your dungeon plans in `maps/d04|d06|d07/PLAN.md`
  ("Monsters" and boss sections), `world/source/monsters.yml` (KD's placeholder rows for brood 10080, crawlers 10090,
  eggs 10100), `lanes/W.md` "Binding fragments".
- AGENTS.md and CLAUDE.md creature rules; `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md` (step 0: five Codex
  HD masters before any Meshy job), `CLAUDE_QUADRUPED_PLAYBOOK.md` (fully: the non-humanoid route, spider/segmented,
  flyer, floating-head and hard-surface sections), `CLAUDE_CREATURE_TEXTURES.md` (region masks + ramps, emission),
  `claude_shared/TEXTURE_QUALITY_PASS.md` (uv_atlas.py defaults, 4K paint downsampled once, gentle grade,
  gutter_fill.py last, measured targets), `LOD_PLAYBOOK.md` (far LODs via `lod_repair_claude/`),
  `level_generation/GAME_ASSET_MODELLING_GUIDELINES.md`, `tools/CREATURE_REVIEW.md`, `claude_shared/floor/README.md`,
  `devdocs/ENERGY_SHIELDS_AND_RELATIONS.md` and `devdocs/ACTOR_SCRIPTING_INVESTIGATION.md` (Script API) where relevant.
- Slice-1 Hesper creature projects for conventions and reusable scripts: `level_generation/creatures/hh_cinderling_claude/`
  and `hh_pyregog_claude/` (new bodies; `lanes/C1.md` "Rebuilding from the retained paint and rig" lists the final
  paint/material/LOD/install chain), `hh_hound_claude/` and `hh_kreegan_claude/` (H-4 rework of old bodies: re-UV, one new
  4K paint, compose, ramps; `lanes/C2.md`), the Hesper pipeline tools in `level_generation/projects/hesper_hive/tools/`
  (`creature_paint.py`, `creature_material.py`, `creature_export.py`, `creature_viewer.py`, `creature_motion_check.py`,
  `creature_ember_skin.py`, `model_texture_density.py`; read their docstrings), and the spawn-pod actor of lane M
  (`level_generation/props/hh_kit_claude/`, `hh_spawn_pod_actor`: stationary actor whose death swaps the intact cluster
  for a burst husk). MM references: `mm6_rat_claude/` (quadruped), `mm6_spi1_claude/` (segmented legs),
  `mm6_bat_claude/`, `mm6_bh_claude/` (floating), `mm6_hyd_claude/` (many necks/tentacles), `mm6_rob1_claude/`
  (explosion death, part shrink).

### Look (H-3)
Kreegan materials: chitin and armour near-black with a purple cast (MM6 Hive girders, `concept/art/raw/s01_creatures.png`),
horns/spikes/claws/teeth bone, skin dark red-maroon flesh, glow ember orange (reactor green only for elite tech). The
Creepmire adds sickly green bioluminescence near brood sites (egg clusters, acid) and yellow-green bile/acid. Look
targets: `concept/art/raw/s01_creatures.png`, `concept/art/raw/d04_spawning_pits.png`, `d06_gullet.png`,
`d07_ossuary.png`, `concept/kreegfall_art/d04|d06|d07_v2/*.png`, `concept/art/STYLE.md`. Tiers differ only by
region ramps (+ scale, + attachments); bosses get their own ramp. No per-tier baked base colours.

### Route and quality bars
- Codex HD masters first (five views, gated), through `level_generation/creatures/claude_shared/codex_slot.sh codex exec ...`
  as CLAUDE_HD_MASTER_REFERENCES.md shows. Never send Meshy a crop of the concept painting directly; the masters are the
  input.
- New bodies: Meshy Smart Topology (`meshy-t2`, `smart-topology`, no `pose_mode`, untextured) from `00_three_quarter`;
  own rig and procedural clips (quadruped playbook); no paid animation.
- Reworks (H-4): copy the old project's needed files into the new `hh_*` project (old `hes_*` projects stay untouched),
  keep mesh, rig and clips, new UV layout from `claude_shared/uv_atlas.py` defaults, one new 4K Meshy paint per texture
  set from new hellworld HD masters, compose, ramps.
- Textures: UVs from `uv_atlas.py`, layout gated before paint (`texture_quality.py`: atlas >= 65 % (aim 70), density
  spread <= 1.3, fragments <= 3 %, stretch p90 <= 1.5); retexture `meshy-7`, `enable_original_uv: true`, `enable_pbr: true`,
  `texture_resolution: "4k"`, multiview = masters 01_front, 03_left, 02_back, 04_right; downsample once to 2K; region
  mask + ramps (`claude_shared/region_variants.py`, KHR_materials_variants skins A/B/C/boss); emission mask + per-skin
  factor (`claude_shared/emission.py`); gentle grade; `gutter_fill.py` last.
- Clips the engine binds: `standing, walking, attack_melee, attack_ranged, hit, dying, dead, fidget` + `animation.run`,
  `stride_length`, `run_stride_length`, `sockets: {}` (even empty), events (impact/release); casters need a `cast` clip
  distinct from Attack. Stationary actors: standing, hit, dying, dead, fidget (walking may alias standing). Extra named
  clips are allowed for behaviour `perform{clip=}` (say which in the binding notes).
- Gates on every clip: floor audit (`claude_shared/floor/`, lowest living point on the floor, corpse on the floor),
  no detached parts, stretch, winding (`level_generation/decorations/mm8_3d/animated/scripts/check_winding.py` 0
  inverted closed parts), viewer check (`node level_generation/creatures/claude_shared/check_viewer.mjs ...`).
- LODs: LOD0/1 then LOD2/3 via `lod_repair_claude/scripts/repair.py --world hesper` (C1.md step 4), about 50 % per step.
- Budget triangles by silhouette (GAME_ASSET_MODELLING_GUIDELINES.md): small creature ~6-9k, boss ~12-15k, stationary
  props 2-5k.

### Install and data
- Install every accepted GLB with `python3 tools/install_model.py <export>.glb --world hesper --root output/hesper_hive/root`
  (never without `--root`, never into `assets_dev`); names `hh_<name>*.glb`.
- Bindings: `binding.yml` in your project (`actors:` rows as in `hh_cinderling_claude/binding.yml`: descriptor, model
  `worlds/hesper/models/hh_<x>.glb`, skin, scale (100 = model metres x 100 units), yaw_offset, animation block,
  clips, attachments). `world/tools/build_world.py` merges `level_generation/creatures/hh_*/binding.yml` and fails on a
  descriptor bound twice: when your binding for a KD stand-in family (`HH Brood *`, `HH Brood Mother`, `HH Crawler *`,
  `HH Egg Cluster A`) lands, remove exactly that family from `level_generation/creatures/hh_standins_kd/make_binding.py`
  and re-run it (that file says K7 does this), then run `python3 level_generation/projects/hesper_hive/build.py`
  (tables and bindings only, no `--maps`) and read its warnings. For KD's placeholder rows you may edit only your family's
  `model:` note and `height`/`radius` (to match the real body) in `world/source/monsters.yml`. For descriptors that have no
  row yet (`HH Gloamer *`, `HH Bile Bloat *`, `HH Ganglion`, `HH Gullet Maw`), write `proposal_monsters.yml` in your
  project (rows in monsters.yml's family shape, from the dungeon plans' level tables) for lane K10; descriptors without a
  row are left out by build_world.py with a warning, which is expected.
- Behaviour/effect needs (a burst cloud, a hatch perform, a shield link) go in your README "Requests" with exact proposed
  data/Lua for K10; do not edit `world/` beyond the narrow monsters.yml edit above.

### Process rules
- Never git add/commit/stash/reset/restore. Shared tree: other sessions edit the same checkout; targeted edits only.
- Heavy jobs (Blender 16, game run 6) only through `level_generation/projects/hesper_hive/tools/slot.sh <cap> <cmd...>`;
  Blender through `tools/run_creature_blender.sh` (or `/snap/bin/blender --background`) inside a slot. At most one heavy
  job of yours at a time. Wait on your own PIDs, never `pgrep -f`.
- Meshy: claim your project's workspace first (`python3 tools/creature_workspace.py claim --project <P> --identity
  hesper:<name> --owner K7b-<you> --state creature_3d_progress.json --budget <your budget>`), then only
  `./tools/run_creature_meshy.sh --project <P> --state creature_3d_progress.json --token <T> ...` (poll with
  `--wait-seconds` <= 45). One Meshy submission in flight at a time (lane K7a shares the account). Log EVERY Meshy job in
  `level_generation/projects/hesper_hive/SPENDING.md`: append `| 2026-11-25 | K7b | <project> <job>: <what> | <credits> |  |
  <new running Meshy total of the whole table> | <ElevenLabs total unchanged> |` under
  `flock output/hesper_hive/locks/spending.lock` (read the last row's totals inside the lock). Release the lease when done.
- Game checks: `SDL_AUDIODRIVER=dummy level_generation/projects/hesper_hive/tools/slot.sh 6 tools/run_game.sh --isolated
  k7b-<name>-<n> --binary build-hesper/game/openyamm --assets output/hesper_hive/root ...`; slice 1 photographed its
  families with `level_generation/projects/hesper_hive/tools/capture_monsters.py` (`actor spawn <id>` in New Sorpigal
  `oute3.odm` and Agar's `6d19.blv` through the root; copy its invocation or add your family to a copy of it). Descriptors without rows: `model spawn <glb> x y z
  scale yaw` + `model play` in a tour, and the creature viewer (`python3 tools/run_creature_review.py`). LOOK at every
  capture you call done. Engine screenshots via `debug.screenshot_path` / tours (AGENTS.md).
- Scratch under `output/hesper_hive/K7b/<name>/`. Design questions: concept first, else the cheaper-to-undo option;
  list it under DECIDE in your final report (the lead records DECISIONS rows; do not edit DECISIONS.md).
- Work until your creatures are installed, bound and captured, or until about 300k tokens of context; then stop with
  README current. Final message (under 400 words): DONE / STATE / CREDITS / GATES (numbers) / SHEETS (paths) /
  INSTALLED (paths) / REQUESTS / DECIDE / STUBBED / NEXT.

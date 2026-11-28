# Hesper: The Burning Hive · slice 1 plan

The user's direction (2026-11-23) and the concept: [concept/README.md](concept/README.md), published page
https://claude.ai/artifact/JZHobMmpC6trc4GH6YLdvS (source `concept/site/index.html`: regions, dungeons, bosses,
directives, the Web of Worlds mockup). Read the concept page source before anything else; it is the design.

This project is **new**. It reuses nothing of `level_generation/projects/hesper*/` or `design/kreegan_world/` except as
reference and as source material for reworked models (see "Reuse"). Every map is built in OpenYAMM Studio (`oymap`).

## 1. Slice 1: what "done" means

From a finished MM6 save: Town Portal → the Web of Worlds tab → the star chart → Travel to Hesper → land on the Gate
Mesa in Cinder Reach → clear the mesa, the three small dungeons and the Hall of Sins → Ward I breaks → Town Portal home.
Everything on that route is real: no stand-in models, textures, sounds or text.

| Piece | Content |
| --- | --- |
| Outdoor | **Cinder Reach** `hh_cinder.odm` (concept "Regions": landmarks, encounters, 10 spawn pods, the Gate Mesa) |
| Dungeons | **D01 Imp Crucible** `hh_d01.blv` (small), **D02 The Kennels** `hh_d02.blv` (small), **D03 The Derelict** `hh_d03.blv` (small), **D05 Hall of Sins** `hh_d05.blv` (medium, Ward I) |
| Bosses | Crucible Mother, Kennelmaster Vharg + Three-Jaws, the Grafted Custodian, the High Pyre |
| Directives | 1–6 of the concept (Beachhead … Burn the Pods: Cinder Reach) and the optional Marked: Ashjaw |
| Monsters | Drudge, Trooper, Overseer (Vharg), Hounds A/B/C + Cerberus, Cinderling (+ Crucible Mother), Pyre-Gog (+ High Pyre), Custodian + corrupted drones/sentinel (Derelict), Ashkites (optional) |
| Art | 4 sky presets (cinder, creep, brim, crown) + a cleansed Cinder sky, ash fall, the Cinder terrain set, Kreegan surface textures, about 15 kit props, the caste colour ramps |
| Engine | Web of Worlds tab and star chart screen, unlock rule, beacons; the Lantern follower and its topics; ash fall; Hesper shaders where they make it better (lava/ember glow on terrain and props, wet flesh, heat haze, …) |
| Audio | Cinder Reach and dungeon ambience, monster sounds of new creatures, the Lantern's voice, 2–3 music tracks |

## 2. Where things live

- Project: `level_generation/projects/hesper_hive/` (this folder). `maps/<key>/` Studio projects (`cinder`, `d01`,
  `d02`, `d03`, `d05`), `world/` the world package source, `lanes/<lane>.md` lane records, `concept/` the design.
- World id **`hesper`**, map stems `hh_*`, every new model, texture, sound and decoration file named `hh_*`.
- **Runtime root**: `output/hesper_hive/root/` (never `assets_dev`: the user keeps Hesper out of it while it is built).
  It holds links to `assets_dev` for the engine and the other worlds, and `worlds/hesper/` built by
  `level_generation/projects/hesper_hive/build.py` (lane W). Game runs use `--assets output/hesper_hive/root`.
- Model sources: `assets_source/worlds/hesper/models/hh_*.glb`. Runtime copies go to the root, never `assets_dev`
  (lane W gives `tools/install_model.py` a `--root` option first; until then keep accepted GLBs in your project export).
- Creature projects `level_generation/creatures/hh_<name>_claude/`; prop projects `level_generation/props/hh_<name>_claude/`
  (or one `hh_kit_claude/`); textures `level_generation/projects/hesper_hive/art/textures/`; terrain, sky, UI art under
  `art/`.
- Shared records here: `STATUS.md` (orchestrator), `DECISIONS.md`, `SPENDING.md` (every Meshy job, ElevenLabs call).

## 3. Lanes

| Lane | Owns | Delivers (in this order) |
| --- | --- | --- |
| **W** world and data | `world/`, `build.py`, `tools/` here, `world/events/*.lua`, the root, `tools/install_model.py --root` | root + build.py first (empty maps OK); world.yml and id ranges; `world/source/monsters.yml` ids for every slice monster (publish early: maps place by these ids); items, treasure, map rows; the Directive Lua (auto-complete, XP, Lantern lines); merging the lanes' binding fragments into actors.yml/decorations.yml; the finished-MM6-save test and the slice scenario |
| **E** engine | C++ and shaders, `build-hesper/` | Web of Worlds: Town Portal tab, star chart screen (as the mockup), unlock rule (data: any of the MM6/MM7/MM8 ending QBits), planet beacons as destinations; the Lantern follower talk + topics; ash fall weather; cleansed-sky swap by QBit; Hesper shaders. No regression of MM6–MM9/Xeen |
| **T** textures, terrain, sky | `art/` (textures, terrain, sky, UI art) | Kreegan surface texture family for BLVs/BModels (flesh wall, chitin panels, basalt, obsidian, bone, horn, lava crust, grate, Ancient alloy for the Derelict) through Codex; the Cinder Reach terrain materials (ash, basalt, glass, crust, lava edges); 4+1 sky presets; loading screens; star chart art (planet icons, frame) for lane E |
| **M** props | `level_generation/props/hh_*` | about 15 kit props (concept kit sheet + regions' landmarks): horn spire, bone-cage kennel, spawning pod cluster (destructible pod for the purge), crucible chimney, rib-arch gate, membrane banner, horn fire bowl, crashed hive pod, glass spire, imp vent, Ward Heart, Ancient gate ring, … Codex HD master → Meshy → texture quality pass. Binding fragments for W |
| **C1** new creatures | `level_generation/creatures/hh_cinderling_claude`, `hh_pyregog_claude` | Cinderling (+ Crucible Mother variant), Pyre-Gog (+ High Pyre variant), full production per the playbooks |
| **C2** reworked creatures | `level_generation/creatures/hh_<caste>_claude` | Kreegan castes (Drudge, Trooper, Overseer), Hounds A/B/C + Cerberus heads, Custodian + corrupted drone/sentinel: old meshes and rigs kept where good, **new UVs and new textures** by the current pipeline, new hellworld palette and tier ramps |
| **O** Cinder Reach | `maps/cinder/` | the outdoor map in Studio: Gate Mesa, landmarks, roads, 4 dungeon doors, encounters, pods, placement, its Lua events through W's helpers, playtests, captures |
| **D** dungeons | `maps/d01`, `d02`, `d03`, `d05` | the four BLVs in Studio, one at a time, with their bosses' set pieces, playtests, captures |
| **AU** audio | `level_generation/sounds/hh_*` | ElevenLabs ambience, creature sounds, the Lantern's lines, music; install through W |

## 4. Quality bars (the user's)

- **UV density.** The old Hesper models have terrible UV use (about 5 % of the atlas). Every model we ship uses the
  current pipeline: `level_generation/creatures/claude_shared/uv_atlas.py` (PartUV charts, seam pass, sparrow packing,
  about 70 % atlas), Meshy paint at 4K downsampled once, gentle grade, `gutter_fill.py` last, and the measured targets of
  [TEXTURE_QUALITY_PASS.md](../../creatures/claude_shared/TEXTURE_QUALITY_PASS.md) met before install. Plus the
  [game asset modelling guidelines](../../GAME_ASSET_MODELLING_GUIDELINES.md). Creature far LODs from
  `level_generation/creatures/lod_repair_claude/`.
- **The look** is the concept's: dark skies, light from lava below, MM6 Hive flesh and purple chitin, one key colour
  per region (Cinder Reach: ash grey with ember). Never blue skies, ivory porcelain shells, human/colony props.
- **Shaders** are welcome where they make it better (user, 2026-11-23), with no cost for MM6–MM9 when Hesper is not
  mounted.
- **No story, no friendlies.** Short practical text only. MM6–MM8 conventions: rooms with a job at MM sizes, simple
  but fun, keys and mechanisms the game explains.
- **Everything makes sense** (user): ambience, props and effects each have a reason to be where they are.

## 5. Budgets (user, 2026-11-23)

- Meshy: up to **5000 credits** in all. C1 1500, C2 1500, M 1500, reserve 500 (ask the orchestrator).
- ElevenLabs: up to **50 000 credits** (AU). Key and tool as before: `tools/audio/elevenlabs_gen.py`.
- Codex image generation: any amount; use `level_generation/creatures/claude_shared/codex_slot.sh` to share slots.
- Log every Meshy job and ElevenLabs call in `SPENDING.md` (lane, job, credits, running total).

## 6. Rules for every lane

- Read AGENTS.md, CLAUDE.md and this file; then your lane section; keep `lanes/<LANE>.md` (Owns, State, Next, Log)
  and update it before you stop. A new session of your lane reads it first.
- **Own files only.** Anything in another lane's files goes as a request in your report (and in your lane file's
  "Requests"). Cross-lane contracts: W publishes ids (`world/source/*.yml`); M and C lanes write binding fragments
  `binding.yml` in their projects; T publishes `art/textures/INDEX.md`, `art/sky/INDEX.md`; E publishes
  `lanes/E.md` "Interfaces" (Lua functions, data files). Read those files; do not wait for a message.
- Never `git add/commit/stash/reset/restore --staged`. Other sessions share the checkout: targeted edits only, read
  `git diff <file>` before editing a tracked file, never whole-file restores.
- **Heavy jobs** through `tools/heavy.sh <cap> …` **and** a slot: `level_generation/projects/hesper_hive/tools/slot.sh
  <cap> <command…>` takes one of three shared slots (the PC allows three heavy jobs from our lanes at once). Caps: C++
  build 24 (`-j16`), Blender 16, oymap build 8, game run or scenario 6.
- Only lane **E** builds the game, into `build-hesper/` (`flock output/hesper_hive/locks/build.lock`). Others run
  `build-hesper/game/openyamm` (or `build/game/openyamm` until E's first build exists). Studio binary:
  `openyamm-studio/build/oymap`; if E changes the studio, it builds `openyamm-studio/build-hesper/`.
- Game runs: `SDL_AUDIODRIVER=dummy`, `--isolated <unique>`, wait on the exact PID, never `pgrep -f`. Scratch under
  `output/hesper_hive/<lane>/`. Never Vulkan.
- One agent per map: `flock output/hesper_hive/locks/<stem>.lock` around edit, build, install, bake, test.
- Generated files are never edited by hand: change the generator or source.
- Design questions: decide by the concept page; if it does not answer, take the cheaper-to-undo option, note it in
  `DECISIONS.md` (next H-n row) and report it. Spending beyond your budget, irreversible steps, commits: report, do not do.
- Look at your own captures of everything you call done.
- Report shape at the end: **DONE / STATE / REQUESTS / DECIDE / USER / NEXT**. Stop at about 250k tokens of context
  with your lane file current, so a fresh session can continue.

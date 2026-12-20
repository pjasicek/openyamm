# Lane C: Creatures (Kore production, 2026-12-04)

Paths are from the repository root; `kore/` stands for `level_generation/projects/web_world2/kore/`. Inside
`kore/baseline/`, "lane C", "lane W" and "lane S" are the three finished design lanes (combat, world, systems), not
the production lanes of this plan.

## 1. Mission

You give every monster row of Kore a body: 46 model files of Kore's own (`kr_*.glb`) behind the 174 rows of
`kore/baseline/combat/monsters.yml`, each with rig, clips, levels of detail, colour tiers, install and binding.
Sixteen files are new models, three are new meshes on rigs that exist, twenty-seven are copies of other worlds'
bodies with a new skin, rigid parts or a clip. No map waits for you: until a body exists its row wears a stand-in
that you also supply, and slice 0's five proof rows are your first delivery.

Words used below. A **row** is one monster (ids 12000 to 12999); its **descriptor** ("KR Pruner A") is the name a
binding answers to. A **body** is a model file; several rows share one. A **binding** is the `actors.yml` entry
tying a descriptor to a model, skin, scale, clips, sockets and attachments. A **skin** is the same textures
through other colour ramps. `borrow` is the MM6 to MM8 row a Kore row takes movement and sounds from. A
**prop-actor** stands still but is a monster row (a bank, a hive).

## 2. Read first

1. `AGENTS.md`, `CLAUDE.md` (HD masters, colour tiers, sharp textures), then `kore/PLAN.md` sections 5 (the rules
   for every lane, not repeated here), 7, 8 and 10.
2. `kore/DECISIONS.md` (K-15, K-23, K-24, K-31), `kore/baseline/systems/BUILD_ORDER.md`.
3. `kore/baseline/combat/`: `monsters.yml` (the header's keys and every `body`), `abilities.md` sections 2, 3, 4
   and 7, `BODIES.md`, `bosses.md`, `ENGINE_WORK.md`, `TOTALS.md` ("Stand-in rows"), `placement.yml` `slice0`.
4. [C_WORKLIST.md](C_WORKLIST.md): every body in its wave. It is your work list.
5. The paintings `kore/site/art/b01_gardeners.webp` to `b05_husbandman.webp` (full size in `kore/art/raw/`),
   `p04_decanting_bank.webp`, and `kore/art/STYLE.md`. The intended views (`kore/views/README.md`, K-34) show
   every boss in its arena and every ambush as a `moment`: the boss's scale against its room and the way a group
   comes out of a wall, a ceiling or a tube are yours to match; the creature's look stays the bestiary painting's.
6. In `level_generation/creatures/`: `CLAUDE_HD_MASTER_REFERENCES.md`, `CLAUDE_QUADRUPED_PLAYBOOK.md`,
   `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (all of it, with the arm and hand gate), `CLAUDE_CREATURE_TEXTURES.md`,
   `claude_shared/TEXTURE_QUALITY_PASS.md`, `LOD_PLAYBOOK.md`, `claude_shared/MM9_ANIMAL_BRIEF.md`,
   `xeen_tiers_claude/README.md`, `MODEL_BATCH_ORCHESTRATION.md` section 5.
7. `level_generation/GAME_ASSET_MODELLING_GUIDELINES.md`, `.agents/skills/creature-to-3d/SKILL.md`,
   `level_generation/creatures/ANIM_LIBRARY.md`, `engine/render/MODEL_RENDERING.md`, `tools/CREATURE_REVIEW.md`,
   `docs/agents/ASSET_GENERATION.md` ("Installing 3D models"), `docs/agents/GAME_RUNS.md`.
8. Hesper's creature lanes in `level_generation/projects/hesper_hive/lanes/`: `C1.md`, `C2.md`, `K7a.md`, `K7b.md`
   with `K7b_brief.md`, `V-C1.md`, `V-C2.md`, `KC.md` (colours), `KS.md` (death lengths).

## 3. What you own, and what you never touch

You own, and create:

- One project per body, `level_generation/creatures/kr_<body>_claude/`, with `README.md`,
  `creature_3d_progress.json`, `export/kr_<body>.glb` and `binding.yml`. A body's rigid parts live in its project.
- `level_generation/creatures/kr_standins/` (stand-in bindings) and `level_generation/creatures/kr_shared/`
  (the palette, shared scripts, the line-up capture).
- `assets_source/worlds/kore/models/kr_*.glb` for creatures and their parts, and the runtime copies, written only
  by `tools/install_model.py`.
- `kore/lanes/C_STATE.md`, your rows of `kore/SPENDING.md`, work files under `output/kore/C/`, review sheets
  under `output/kore/review/C/`.

You never touch: another world's models, bindings or creature projects (read and copy from them only); monster
rows and the baseline (lane W is their one writer: a row that must change is a request); actor scripts, maps,
props, decorations, sounds; the missile, strike and burst effects (lane W's, PLAN.md section 10, item 4).

## 4. What you get from other lanes, and what they wait for from you

| From | You get | Until it lands |
| --- | --- | --- |
| W | The package `assets_dev/worlds/kore` with the monster rows, and `kore/build.py`, which merges `level_generation/creatures/kr_*/binding.yml` into Kore's `actors.yml`. **Neither exists before lane W's wave 0.** The merge is Hesper's, shared: it leaves out a binding whose model is not installed, lets a `kr_standins` binding give way, multiplies scale by the row's `size`, refuses a caster without `animation.cast` | Check bodies in the review viewer, and with the console's `model spawn <path> <x> <y> <z> [scale] [yaw]` on the playbooks' two MM6 test places |
| T, P | The style lock for Ancient machines (bone-white ceramic, verdigris bronze, one cyan eye); each map's sky; lane P's fault tag, which banks, posts, hives and pods wear on `Socket_Tag` | Paint from `kore/art/STYLE.md` and b01; ramps make a later recolour free. A plain tag of your own |
| D | Rail heights for the Hatch Warden and the Archivist, the Husbandman's trunk | The figures in `baseline/world/dungeons.yml` |
| E | Results of tests E-4 (flier loop), E-6 (attach and detach), E-7 (swimmer), E-8 (unseen box) | Build for the pass; each has a fallback in `ENGINE_WORK.md` |

| To | They wait for |
| --- | --- |
| O, D | Nothing: they place rows. Rooms and doors are built to `BODIES.md`, so **build each body to its row's radius and height**; a body that cannot fit is a request to lane W before its map is generated |
| W | Binding fragments, the stand-in fragment among them; for the missiles, strikes and bursts, the sockets and release times only (W owns the effects); the names of clips its scripts perform (`dock`, `Decant`, `Hatch`, `Sleep`, `Wake`); a body's true height when it differs |
| L | For each body the clip lengths and event times (impact, release), from its binding, for the sounds |
| P | The Hung Hive's mesh (C-03) for D05's hive decorations; the Tiller's mesh (C-28) for the hulks |
| T | Accepted boss bodies, which the relic icons follow |
| Orchestrator | Per wave, side-by-side sheets (the painting's crop left, the game right) and the stand-ins still in use, for the gate |

## 5. Work, wave by wave

Lines C-01 to C-46 are in [C_WORKLIST.md](C_WORKLIST.md). A body is done when it passes section 7.

| Wave | Lines | What | Closed when |
| --- | --- | --- | --- |
| 0 | C-01 to C-03 | First the lane's tools: `kr_standins/make_binding.py` (6.4), `kr_shared/palette.yml` (6.2), the copy script (6.3). Then slice 0's five rows bound (`placement.yml` `slice0`), the unseen box, the Pruner as the pilot of the rigid route, the Hung Hive as the first prop-actor. Start ahead: the Gardeners' masters, the Arborist's clip choice | Lanes D and O can run proofs P4, P5, P6, P12 and P13 with bodies in place; actor validation refuses nothing |
| 1 | C-04 to C-20 | Seventeen files: the Rind's stock, the Arborist, Sower and Mister, the Hatch Warden, the Archivist, the First Griffin, the Thawed, the Pale Lady, the first bank. In route order. Start ahead: the Warden | G1's route shows no stand-in that the state file does not name; the Hatch Warden's clips hold in turn-based mode (K-24) |
| 2 | C-21 to C-27 | The Warden with its Winter and Spring dressings, the Comb Queen, the Islandback, four copies; the White Hart and griffin tiers. Start ahead: Tiller, Heliostat, the Husbandman's masters | No stand-in on Firstleaf, D03, D05, D06. Once engine item W-9 lands, C-01's bindings go with their rows |
| 3 | C-28 to C-42 | Fifteen files: Tiller with Old Share, Heliostat, the Miller, hydras with the Seven-Crowned, the Sire, Lastleaf's stock and fixtures; the Harvest dressing | No stand-in on Lastleaf, D08, D09, D10, D12 |
| 4 | C-43, C-44 | The Husbandman and its Seed Pod; the Lamplighter's dressing | The finale plays with final bodies |
| 5 | C-45, C-46 | The First Bull's and Sunbird's families (they ship only with D11 and D07); a death-length pass over every body; one in-game sheet with every boss side by side; reductions that balance or frame rate ask for | `C_STATE.md` lists no stand-in; the release check loads every Kore model |

Lane C holds no heavy slot by right: Blender takes one when it is free (PLAN.md section 8). While you wait:
masters, clip choice and palette for the next line. With its wave done, a worker takes the next wave's longest.

## 6. How

Script paths without a folder are under `level_generation/creatures/`. Hesper's creature tools in
`level_generation/projects/hesper_hive/tools/` carry Hesper's paths: copy what you use into `kr_shared/`.

### 6.1 The route for each kind of body

| Kind | Bodies | Route | Copy scripts from |
| --- | --- | --- | --- |
| Rigid machine, built in Blender | Pruner, Sower, Tiller, Heliostat; Archivist, Miller; the prop-actors | Quadruped playbook, "Rigid hard-surface creatures" and "Hand-built machines": parts modelled to the modelling guidelines, one bone per part, clips from parameters per frame. Meshy only paints | `mm6_rob1_claude/`, `mm6_rea_claude/`, `hh_derelict_claude/`, `hh_machines2_claude/`; prop-actors: `hh_brood_claude/` (egg cluster), `level_generation/props/hh_kit_claude/` (spawn pod) |
| Humanoid | Arborist, Warden | Humanoid playbook, default route: clips chosen first (gate G1) from `anim_library/` (the 2Hand Spear, Axe and Staff sets), Smart Topology body, source-frame rig, gates G1 to G7, the arm and hand gate on every clip | `mm6_natm_claude/` (spear), `mm6_bar1_claude/`, `mm6_gob2_claude/` (skirt strips), `hh_kreegan_lords_claude/` (scythe on a tall body) |
| The Husbandman | | A static root, an animated upper body, six arm chains | `hh_hive_queen_claude/`, `hh_kreegan_lords_claude/` (four arms) |
| New mesh on a rig that exists | Bloomstag, Mister, rail turret | The rig-reuse route of `claude_shared/MM9_ANIMAL_BRIEF.md`: the mesh posed to the bind pose and weighted to the original skeleton, its clips kept | `mm9_dfly_claude/`, `mm9_wolf_claude/`, `mm9_goat_claude/` |
| Copy: reskin, attach, clip | 27 files | Section 6.3 | `xeen_tiers_claude/`, Hesper `C2.md`, `K7a.md` |

### 6.2 One body, start to finish

1. **Claim** (6.5), then read the line's sources.
2. **Look.** Kore has no native sprites: the painting is the authority. Crop the creature into
   `source/concept_crop.png`; make five HD masters with Codex (`claude_shared/codex_slot.sh codex exec ...`) and
   gate them. For a copy or a Blender-built body the masters are paint-overs of clay renders of the real mesh.
   Never send Meshy the painting.
3. **Palette.** Before the first paint, `kr_shared/palette.yml` holds the family's hue, a clear value step per
   tier and each boss's own ramp. Tiers are skins: one texture set, a region mask, ramps
   (`claude_shared/region_variants.py`); glow through `claude_shared/emission.py`. The palette is an input of the
   project's export, never a second tool run after it.
4. **Mesh, rig, clips** by 6.1. Meshy through `./tools/run_creature_meshy.sh --project <P> --state
   creature_3d_progress.json --token <T> ...`, each job's ledger row first (section 8); Blender through
   `tools/run_creature_blender.sh` inside `tools/heavy.sh 16`. Before any paid animation:
   `claude_shared/meshy_anim_library.py check`.
5. **Texture.** `claude_shared/uv_atlas.py`, the layout gated by `claude_shared/texture_quality.py` before the
   paint, a 4K retexture on the original UVs, downsampled once, a gentle grade, `claude_shared/gutter_fill.py`
   last. A paid layout is frozen: write "paid, never re-run" beside it.
6. **Levels of detail** by `LOD_PLAYBOOK.md`. A copy keeps its source's.
7. **Install and bind.** `python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py <glb>`,
   then `python3 tools/install_model.py <P>/export/kr_<body>.glb --world kore`. Write `binding.yml` in the shape
   of `hh_cinderling_claude/binding.yml`: scale for size 1, every clip the engine reads, `animation.cast` for a
   caster, `sockets`, event times, `script_clips`, `attachments`. Re-run the stand-in script, then `python3
   kore/build.py` (never with `--maps`), then `output/kore/bin/openyamm --world kore --headless-validate-actor-models`.

### 6.3 A copy: another world's body as Kore's own file

Kore's package may need only the engine and MM6 to MM8 mounted, so nothing is referenced: the file is copied.

1. The copy is one script, `scripts/build.sh`, from `assets_source/worlds/<from>/models/<glb>` to the export. It
   can be run again and names its source version (the file's sha256 and date, in the README and the binding's
   note): MM6 to MM8 bodies are being rebuilt (`level_generation/creatures/rework_20261202/LEDGER.md`), so bone
   and clip names in the baseline's audit may be older than the file (PLAN.md section 10, item 16).
2. `xeen_tiers_claude/preview_tiers.py <glb> <png> --mask` shows what the source's mask can recolour. If that
   gives the look: a spec and `xeen_tiers.py <source.glb> export/kr_<body>.glb <spec.json>` (with `add_region.py`,
   `new_mask.py` or `texture_skin.py` where the mask misses a surface). No credits.
3. If the identity changes (koi, pheasant griffin, peacock hydra, orchid mantis): Hesper's reuse route. Mesh, rig
   and clips stay; new UVs only where the old layout is under target; one 4K paint per texture set.
4. Rigid parts (crest, tail fan, crown, mane, antlers, meadow): a Codex master, Meshy Smart Topology, a paint,
   fitted to a socket on a bone that exists and bound as `attachments`. Never merged into the body.

### 6.4 What a row wears until its body exists

`kr_standins/make_binding.py` (you write it from `hh_standins_map2/make_binding.py`) reads `monsters.yml` and, for
every descriptor without an installed body, writes a binding into `kr_standins/binding.yml`:

- `body.from` is `mm6`, `mm7` or `mm8`: the binding of `body.descriptor` (a boss uses its family's), model path
  unchanged, scale times `scale_x`.
- Anything else (new bodies, new meshes, copies from MM9, Xeen or Hesper): the binding of "`<borrow>` A", scaled
  to the row's `height`. Never a model of MM9, Xeen or Hesper.
- A missing rigid part: the body without it.

It skips a descriptor whose own binding names an installed model. Run it after every install. Every stand-in in
use is named in `C_STATE.md` "Stand-ins" (descriptor and what it wears); the orchestrator lists them at each gate.

### 6.5 Two workers

The orchestrator may run a second worker when a heavy slot is free; it counts as a heavy lane (PLAN.md section
6). The unit of a claim is one line of the work list, never a monster row or a tier. To claim, before any work:
add the line to "In flight" in `C_STATE.md` with your name (C1 or C2), then take the project's lease, which
refuses a second owner: `python3 tools/creature_workspace.py claim --project
level_generation/creatures/kr_<body>_claude --identity kore:kr_<body> --owner C1 --state
creature_3d_progress.json --budget <credits>`. By default C1 takes new bodies, new meshes and `kr_shared/`; C2
takes copies, parts and `kr_standins/`; either takes an unclaimed line when its own are done. Each edits only its
own lines of the state file, keeps one Meshy job and one heavy job in flight, and releases the lease at install.

### 6.6 What went wrong on Hesper

- The user saw "99% red" and every installed family was recoloured (`KC.md`). Fix one hue per family and a value
  step per tier first; judge in game, under the map's own sky, at fighting distance. Kore's trap is bone-white
  and leaf-green everywhere.
- That recolour lived in a tool run before each install; a plain install undid it (`K7b.md`). Hence 6.2 step 3.
- Death clips ran 3 to 4.6 s and the user asked for half (`KS.md`). Aim at 1.3 s; `death_rate` in the binding.
- A screenshot tour pauses the world, so killed actors stayed standing (`K7b.md`). Check deaths in a headless
  scenario or a desktop input tour.
- A two-handed slam took three agents to keep both hands on the haft (`V-C2.md`). Choose polearm clips at G1 by
  the weapon's geometry.
- A clip gate read zero while its self-test caught 70 % (`C2.md`). Run a gate's self-test first.
- Bosses must read apart on one sheet (H-73). The four Wardens share a body: dressing and weapon must do it.

## 7. Checks before you say done

A body is done when all of these hold; the numbers go into its README.

- Masters gated; layout at the texture pass's targets; triangles by complexity (about 5,000 for a simple rigid
  shape, 15,000 the ceiling).
- Motion: G1 to G7 and the arm and hand gate for a humanoid; for the rest the floor audit
  (`claude_shared/floor/README.md`) and `claude_shared/detached_parts_audit.py` at 0 in every clip.
- `check_winding.py` reports 0; the actor validation refuses nothing.
- The viewer loads every skin and clip (`python3 tools/run_creature_review.py --project <P> --token <T> check`),
  and you have read its shots at full size.
- In game, on a map that places it (its `kore/maps/<key>/built.json` says where; `kr_shared/lineup.py`, yours,
  from Hesper's `kc_capture.py`): every tier side by side, standing, walking, attacking, dead on the floor, on a
  sheet beside the painting's crop. Bosses of twice the size or more: the paint holds.
- The body fits its row in `BODIES.md`; its stand-in is gone from `kr_standins/binding.yml` and the state file.

## 8. Budget and logging

The lane's Meshy split is 2,300 credits; the work list plans about 1,300. Before each job starts, append its row
to `kore/SPENDING.md` under `flock output/kore/locks/spending.lock` (PLAN.md section 4). The project's progress
file keeps the receipt. At 1,840 (four fifths) tell the orchestrator before the next job.

## 9. Your state file

`kore/lanes/C_STATE.md`, with the sections of PLAN.md rule 20:

- **State**: the wave, one paragraph.
- **Done**: line, file, links to README and sheet, credits.
- **In flight**: line, owner (C1 or C2), since, step. This table is the claim list.
- **Next**: the next lines in order.
- **Requests**: to a lane or the orchestrator, dated, appended and never rewritten.
- **Stand-ins**: descriptor and what it wears.

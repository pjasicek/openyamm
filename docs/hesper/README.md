# Hesper: The Burning Hive

The entry point for anyone (person or agent) working on Hesper as it is now: a post-campaign Kreegan hive world,
reached through a "Web of Worlds" button on Town Portal, built from scratch in OpenYAMM Studio. Started 2026-11-23.

The first playable slice includes Cinder Reach, four dungeons and the First Ward. The handoff has the launch
command, a finished MM6 starting party and the verified route home. [Play Hesper slice 1](HANDOFF.md)

The [calibration review](../../output/hesper_hive/viewer.html#calibration) pairs the Cinder Reach paintings with
native captures at 10:00. It also includes the fixed-camera tour, the Crown eclipse and the indoor baselines.
The [round brief](../../level_generation/projects/hesper_hive/CALIBRATION.md) sets the review gates.

## What Hesper is (the user's direction, 2026-11-23)

- **A planet, not a campaign.** Hesper is the first planet of the Web of Worlds. Town Portal gains a Web of Worlds
  button on the page's top-right corner (a seventh tab until 2026-11-27), shown once the party has finished any of
  the MM6, MM7 or MM8 campaigns; it opens a star chart.
  One planet is one destination, as one continent is now.
- **Go in, kill, loot, get stronger.** No story, no friendly NPCs, no towns, houses or shops. The goal is to wipe out
  the Kreegan on the planet; the last dungeon ends them for good.
- **One guide.** The Lantern, an Ancient seeker AI, joins as a follower and issues Directives: simple objectives that
  complete themselves where they happen and pay at once (experience, items).
- **No new skills.** Kreegan arms use the Blaster, Sword and Spear skills. Rewards: artifacts, rare consumables with
  large permanent gains, gold, experience.
- **The look reads as Kreegan.** Dark oxblood or eclipsed skies, light from lava below, the MM6 Hive's veined flesh
  and purple-black chitin, Heroes III Inferno motifs (crucibles, kennels, the demon gate). Never blue skies, ivory
  "porcelain" shells, colony or Earth props. One key colour per region.
- **Size.** Four outdoor regions (Cinder Reach, the Creepmire, the Brimstone Shelf, the Crown) and fourteen dungeons
  (four small, eight medium, two big). Three Ward Hearts in three regions shield the Crown; its four dungeons end in
  the Brood Throne and the Hive Queen. When she dies, every region's sky clears.

The design in full, with concept paintings, the Web of Worlds mockup (six states), every region, dungeon, boss,
Directive and the audit of the old Hesper: the published page https://claude.ai/artifact/JZHobMmpC6trc4GH6YLdvS,
source `level_generation/projects/hesper_hive/concept/site/index.html` (its JS data arrays are the design tables).

## What was dropped

Everything of the earlier Hesper except reusable assets: the Python-built Landfall campaign
(`design/kreegan_world/`, `level_generation/projects/hesper_*`, `output/hesper_stage`), and Codex's Starport Reach and
Starport Terminal Studio maps with the "porcelain parasite" studies (`level_generation/projects/hesper/`). They stay as
archives. The Kreegan creature models survive in part, but only through the current UV and texture pipeline
(the old ones use about 5 % to 39 % of their texture atlas; the bar is about 70 %).

## Where things live

| What | Where |
| --- | --- |
| Project (plan, lanes, records) | `level_generation/projects/hesper_hive/`: `PLAN.md`, `STATUS.md`, `DECISIONS.md` (H-n rows), `SPENDING.md`, `lanes/<lane>.md` |
| Design | `level_generation/projects/hesper_hive/concept/` (page, image briefs, paintings) |
| World package source | `level_generation/projects/hesper_hive/world/` (`world.yml`, `source/*.yml`, `tools/build_world.py`, `events/common/hesper_common.lua`) |
| Map projects (Studio) | `level_generation/projects/hesper_hive/maps/<key>/`. Each of `cinder`, `d01`, `d02`, `d03` and `d05` has a `gen.py` that writes its Studio files. |
| World package | `assets_dev/worlds/hesper` (since 2026-11-27, DECISIONS H-104), written by `level_generation/projects/hesper_hive/build.py` with Hesper's engine rows; `output/hesper_hive/root` links every entry to `assets_dev` |
| Textures, terrain, sky, UI art | `level_generation/projects/hesper_hive/art/` (each part has an `INDEX.md`) |
| Props | `level_generation/props/hh_kit_claude/` |
| Creatures | `level_generation/creatures/hh_cinderling_claude/`, `hh_pyregog_claude/`, `hh_kreegan_claude/`, `hh_overseer_claude/`, `hh_hound_claude/`, `hh_derelict_claude/`, `hh_ashkite_claude/` |
| Model sources | `assets_source/worlds/hesper/models/hh_*.glb`; runtime copies via `tools/install_model.py --world hesper` |
| Engine code | Web of Worlds: `game/tables/WebOfWorldsTable.*`, `game/ui/GameplayWebOfWorlds.*` and hooks in Town Portal code; ash fall in `WeatherModel.*`; terrain glow pulse in `terrain_material_layers.sh`; tests `tests/WebOfWorldsTests.cpp`, `level_generation/projects/hesper_hive/tests/` |
| Implants and Lava Walk | [Implants spec](IMPLANTS_SPEC.md) (skill 48, six sockets, the world `implants` table, the overlay beside the jewelry one) and the `LavaWalk` party buff (DECISIONS H-59); tests `tests/ImplantTests.cpp`, `level_generation/projects/hesper_hive/tests/ki_*.yml`; lane `lanes/KI.md` |
| Game build for this work | `build-hesper/` (Release, no editor, no asset cooking) |

## Names and ids

World id `hesper`; every new map, model, texture, sound and decoration file is named `hh_*`. Id ranges (H-9): maps
9201–9299, continent 8, QBits 120000–120999, monsters 10000–10999, items 11000–11999, objects 23000–23999,
decorations 3001–3999, sounds 60000–61999. The Lantern is NPC 6001. Unlock QBits of the Web button: 784 (MM6), 783 (MM7,
either ending), 228 (MM8).

## Rules that are particular to Hesper

- Runtime output goes to `assets_dev/worlds/hesper` (decision H-104, which replaced H-1's private root). Full
  production model cooks include Hesper; `build.py --models` cooks only the Hesper sources.
- Every model meets the texture quality pass (`uv_atlas.py` PartUV, Meshy paint at 4K, `gutter_fill.py`, measured
  targets) and the game asset modelling guidelines.
- Budgets granted by the user for this work: Meshy up to 5000 credits, ElevenLabs up to 50 000 credits, Codex image
  generation freely. Log every Meshy job and ElevenLabs call in `SPENDING.md`.
- Shaders that make Hesper better are welcome, opt-in by world or material data, with no cost when Hesper is not
  mounted and no change to MM6–MM9 or Xeen.
- Heavy jobs through `tools/heavy.sh` and the project's slot helper `level_generation/projects/hesper_hive/tools/slot.sh`.

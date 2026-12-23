# Opus wave: triangle reduction of the 14 installed characters (23 Dec 2026)

User: "check the triangle counts and for every model, check if it can be "losslessly" reduced to some point. imo farther lods are
most important, but check all I guess."

**Goal.** For every distance level (LOD) of your characters and their held weapons, find the lowest triangle count at which nobody can
see a difference **at the size the game shows that level**. The far levels matter most. A level that cannot go lower without a visible
loss stays as it is: report "kept" with the reason. The looks were approved by the user in several rounds, so looks win over numbers.

## What the game does (`engine/render/ModelLod.h`)

| Level | Living creature, height in pixels | Frozen corpse | Installed today |
|---|---|---|---|
| LOD0 | over 500 (stays down to 450) | over 750 | 11,600-12,000 |
| LOD1 | 500 to 200 (seen up to 550) | up to 825 | 5,900-7,000 |
| LOD2 | 200 to 80 (seen up to 220) | up to 330 | 2,400-4,200 |
| LOD3 | under 80 (seen up to 88) | up to 132 | 1,300-2,000 |

The size is the bounding-box diameter on the screen. Shadow copies (`_Shadow` meshes, `openyamm_shadow_lods`) switch at 256 / 192 / 64
shadow-map texels and need only the silhouette; they may go lower than the colour mesh, but must not stick out of it.

Older accepted models end at about 2,400-4,400 / 850-1,700 / 300-600 (`../REDUCTION_LEDGER.md`). That is a direction, not a target:
these characters have linings, belts, straps and thin parts whose loss was seen and repaired once already.

## Read first

1. `AGENTS.md` (heavy jobs, stopping processes, leftover helpers, game runs) and `CLAUDE.md` in the repository root.
2. `BRIEF.md` and `ASTRA_TIPS.md` in this folder: everything about LODs, linings, far heads, belts and normals.
3. The `HANDOFF.md` and `README.md` of each character (`../<name>_opus/`): how its LODs are built, its gates, the flaws accepted.
4. `../claude_shared/reduction_uv_audit.py` (header) and `/home/pjasicek/.claude-pjasicek/projects/-home-pjasicek-github-OpenYAMM/memory/reduction-uv-audit.md`.

## Method

- Work in `../<name>_opus/work/reduce/`. Copy the installed source (`assets_source/.../<name>.glb`), the installed runtime copy
  (`assets_dev/.../<name>.glb`) and the project export to `work/reduce/before/` first and note their sha256.
- The export of the project holds all LODs. Reduce through the project's own builders where it has them (`build_far.py`, `lods.sh`,
  `repair_run.py`) with smaller budgets per part; do not run one collapse over a finished far LOD, it reopens linings, belts and hands.
- Go down in steps, for example LOD3 1,300 / 1,000 / 800 / 600 / 450; LOD2 2,200 / 1,800 / 1,400; LOD1 5,000 / 4,200 / 3,500;
  LOD0 10,500 / 9,500 / 8,500. Take the last step with no visible change. Order: LOD3, LOD2, LOD1, shadows, then LOD0.
- LOD0: face, eyes, ears, neck seam, hair outline and fingers stay exact. Take triangles from flat cloth, boots, the inside of shells
  and surface nobody sees. If less than about 10 % can go, keep it.
- Held weapons: the same check. Give a weapon without LODs its LODs.
- UVs, textures, colour tiers (material variants on **every** LOD), clips, sockets, bone names, bounds and floor contact stay as they
  are. No Meshy, no Codex, no repainting. Far LODs that have their own texture may be unwrapped and baked again from LOD0, as their
  project does.

## The test for "nobody can see it"

1. Film old and new **in the game** with the level forced (`debug.model_lod`; `../mm7_m170_opus/scripts/ingame.py` shows how), from
   the same camera, in the same frozen frames: Standing front, side and back; one frame of Walking and Running; the widest frame of
   Attack (and Cast); the middle of Death; Dead. Set the distance so that the creature has the **largest** size at which the level is
   shown (table above, the corpse at its own size). Compare at that size, then the same pictures enlarged three times.
2. Number: mean and 99th-percentile pixel difference old against new inside the outline, and the outline's overlap (IoU). The new level
   may differ from the level above it no more than the old one did (within 10 %), or the switch between levels pops more than today.
3. The gates of the project on the changed levels: holes and see-through in every clip, winding, skin weights (sum to one), NaN or zero
   normals, `reduction_uv_audit.py` against `before/` (0 escaping faces at LOD0), `check_glb.py`.
   LOD0 has no upper size (the player can stand in front of the creature): film it in close-up as well, about 1,400 px body height and
   closer: face, shoulders, both hands, belt, boots, back, hair, widest Attack frame (lead, 23 Dec, 14:55).
   Lighter shadow meshes: check once at `model_shadow_quality` 3 with the creature close, for spots, leaks and ground outline.
   Hair contact: count cloth or scalp that shows through the hair, seen from behind, over all clips, old against new
   (`mm8_m428_opus/scripts/reduce/hairdots.py`; repair by moving single hair corners outward, `hairvert.py`; lead, 23 Dec).
4. Look at your own sheets at full size: every colour tier once at every changed level, from behind too.

## Rules

- No install without the lead's word. No `git add`, `commit`, `stash`, `reset`, `restore`. No edits in `game/`, `engine/`, no builds.
- **Never run a project's old `install.sh`, `bind_live.py` or `rows.py`:** they write `actors.yml`, which now holds newer changes of
  others. You change no `actors.yml` at all. An allowed install is a backup plus `tools/install_model.py` for the GLB only.
- `assets_dev` files have hard links: never edit them in place.
- Heavy jobs (Blender, bakes, game runs) only through `heavy3.sh <cap GB> <command>` in this folder; Blender and Python may also go to
  the bench server with `on_server.sh` (exit 75 = busy). One heavy job per agent at a time, `--threads 6` at most. Other sessions work
  on this PC. Keep each check short (about a minute) by splitting it by level or clip, not by leaving frames out.
- Game runs: `tools/run_game.sh --isolated <unique name>`, minimized, VSync on, HUD off. No Vulkan builds. Use the current binary.
- Files stay in the project, not in `/tmp`. Delete only what you made yourself, with absolute paths without wildcards.
- Kill only PIDs you started and have just checked. Do not start other agents.

## Stops

- **STOP 1, after your first character:** report and wait for the lead.
- **STOP 2, after the others:** the same report for each.

Report per character, short: a table with old and new triangles per level (colour and shadow) and the numbers of test 2; what stopped
each level from going lower; gate results; the absolute paths of the candidate GLB and of **one sheet per level** (old left, new
right, at the shown size and enlarged); what you did not check.

After an allowed install: `cooked_check.py` in this folder, a note in the project's `README.md` and `HANDOFF.md` (rebuilding without this
step brings the heavier mesh back; where the backup is), and the text of the ledger row for the lead, who writes the ledger.

## Disk space (user, 23 Dec: "delete what can go then")

The disk was 99 % full. Once the lead has approved a character and it is installed, delete the numbered game frames of your own reduction films of that character (`work/reduce/film`, `bench` and the like), and
your own copies of models in test mounts. Keep: every sheet you named in a report, notes, scripts, configs, triangle choices, the installed candidate, all backups, and one set of old frames only while a
comparison still needs it. While working, film into the same run folder again instead of a new one per attempt. Look at a folder before deleting, use full literal paths, never wildcards or shell variables,
nothing outside your own project, nothing that existed before the reduction. Report the freed space.

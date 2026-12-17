# Rise of Baa, lane L8 batch 3: worker brief (T candidates)

Lane L8 (the coordinator of these workers) hands each worker a few wave 2 T families. Each worker builds the
candidate of its families on the T route, passes the gates, writes the family's README and pending row, and reports.
Lane L8 reviews, installs and binds: a worker installs nothing.

Repo `/home/pjasicek/github/OpenYAMM`. Read first: `AGENTS.md`, `CLAUDE.md`, `level_generation/creatures/rise_of_baa/lanes/L8.md`
("Per family"), `level_generation/creatures/xeen_tiers_claude/README.md` (the T route) and
`level_generation/creatures/CLAUDE_CREATURE_TEXTURES.md` (region mask, ramps, emission). Worked examples, read their
READMEs and `scripts/build.sh` before starting: `level_generation/creatures/rob_monk_claude/` (graded regions),
`rob_ghoul_claude/` (several new regions, per-tier contrast), `rob_bat_claude/` (wings), `rob_rat_claude/`
(colour sampling with `--darkest`, `scripts/maestro_colours.py`, `scripts/mesh_axes.py`).

## Rules

- Never run git commands. Spend no Meshy credits. Never use the Blender MCP; Blender only headless through
  `tools/run_creature_blender.sh`, and only if a T tool cannot do the job.
- Never change a base (`assets_source/...`, `assets_dev/...` or the base's own project). Work in your family's project
  `level_generation/creatures/rob_<family>_claude/` (already made: `work/base_sha256.txt`, `work/base_summary.txt`,
  `work/base_preview.png`, `review/silhouette_vs_maestro.png`, the lease in `work/lease.txt`). Every file stays in
  the repo, never /tmp.
- Do not edit `rise_of_baa/viewer/families.json`, `rise_of_baa/viewer/index.html`, `rise_of_baa/bindings_draft.yml` or
  any shared script in `rise_of_baa/scripts/` (ask lane L8 in your report if a shared script needs a change; a copy
  in your project's `scripts/` is fine). Your family's row is `work/row.json` (pending, read by the viewer tools).
- Heavy jobs (preview or build of a model over about 15 MB, viewer builds, anything over 4 GB of memory) through
  `level_generation/creatures/rise_of_baa/scripts/heavyslot.sh <cap GB> <command...>`.
- Shell: simple commands with absolute paths, no `cd X && ...`; multi-step work and Python in script files you write
  first (in your project's `scripts/`); no `rm` on relative paths or globs; kill only PIDs you started and checked
  with `ps -o pid,ppid,cmd -p <pid>`.
- Viewer server: `http://127.0.0.1:8912/` serves the repo root (already running; do not start another).

## Per family

1. Read `review/silhouette_vs_maestro.png` and Maestro's sets (`rise_of_baa/native/<set>/standing_views.png`, stand
   frames `native/<set>/stand/<set>sa0.png` = view 0 front, `sa1` three-quarter, `sa2` side). Lane L8 passed the
   silhouette; the notes below say what to watch.
2. Regions: `xeen_tiers_claude/preview_tiers.py <base> <png> --mask` shows the base's mask; `mesh_axes.py` gives
   model-space boxes. Add regions with `add_region.py` where Maestro's tier colours differ from the base's mask
   coverage. D-10: if the tier colours cover under about 25 % of the front silhouette
   (`rise_of_baa/scripts/front_coverage.py`), tier the whole body.
3. Colours: per Maestro set, region means from stand frame a, view 0 (and 1 or 2 where the region shows better)
   with `rob_rat_claude/scripts/maestro_colours.py`, × about 1.3 for the baked light. **Sample the parts the eye
   reads: the dominant or darkest region (`--darkest=0.5` or so), never the whole-body mean** (batch 1 rats came out
   too light). Hue filters keep stray pixels out.
4. Build: `scripts/build.sh` in the project (`xeen_tiers.py` spec `spec_<family>.json`, then `add_region.py` steps,
   `gradient_channel.py` for soft edges) → `export/rob_<family>.glb`. Skins `rob_<family>_a/_b/_c` (dragon a-f),
   each `"from"` the base skin nearest in look. List every skin in each `add_region` spec (skins not listed get an
   identity ramp).
5. Gates, all required:
   - `python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py export/rob_<family>.glb`: 0 inverted.
   - `python3 level_generation/creatures/rise_of_baa/scripts/clips_unchanged.py <base glb> export/rob_<family>.glb`:
     exit 0 (clips, skin, meshes unchanged).
   - Viewer: `python3 level_generation/creatures/rise_of_baa/scripts/rob_review_viewer.py <family>` (reads
     `work/row.json`; through heavyslot for big models), then
     `node level_generation/creatures/claude_shared/check_viewer.mjs http://127.0.0.1:8912/level_generation/creatures/rob_<family>_claude/review/viewer/index.html 120`: exit 0.
   - Shots: `CREATURE_3D_TOKEN=<lease token> level_generation/creatures/rise_of_baa/scripts/family_shots.sh <family> abc
     standing_front:Standing:0:front:body standing_quarter:Standing:0:quarter:body standing_right:Standing:0:right:body
     walk_quarter:<walk clip>:0.5:quarter:body attack_quarter:Attack:0.6:quarter:body hit_quarter:Hit:0.3:quarter:body
     die_quarter:Death:1.0:quarter:body head_quarter:Standing:0:quarter:head head_front:Standing:0:front:head`
     (use the base's own clip names from `work/base_summary.txt`; a shot time must not exceed the clip's length).
     Read every sheet `review/shots_sheet_<letter>.png` and the head shots yourself.
   - `python3 level_generation/creatures/rise_of_baa/scripts/tiers_vs_maestro.py <family> 0=standing_front
     1=standing_quarter 2=standing_right` → `review/tiers_vs_maestro.png`; read it and iterate the colours until each
     tier reads as Maestro's (hue, darkness, which parts carry which colour). Two or three rounds at most.
6. Stop rule: a tier Maestro draws with a pattern or a part the base lacks is tiered as close as ramps get and the
   gap goes in `look`. If a whole family cannot be reached by ramps (its look needs parts or patterns throughout), stop
   on it, write why in the README, and report it instead of tiering.
7. Write `README.md` (as `rob_monk_claude/README.md`: base with both sha256 from `work/base_sha256.txt`, silhouette
   check, colour table with the measured and used hex, build, gates with numbers, open items) and fill
   `work/row.json`: `numbers` (LOD0 triangles, regions, front coverage), each tier's `colours` (short words + hex),
   `summary` (plain English, two or three sentences: what each tier looks like), `look` (gaps against Maestro, one
   line each), `default_clip` (the base's standing clip), `pics` (keep the silhouette entry, add
   `review/tiers_vs_maestro.png` first and `review/shots_sheet_<letter>.png` per tier). Write it with a temp file and
   rename.

## Report (to lane L8, your final message)

Per family under 150 words: colours used per tier, coverage, gate results (winding, clips, check_viewer switches),
what you read in the shots, gaps, files. Say plainly if a family was stopped and why. Note any shared-script change
you need.

# Brief for the agents of the Xeen model remake (2026-12-01)

You are one of eight agents carrying out [MODEL_REMAKE_PLAN.md](../../../docs/xeen/MODEL_REMAKE_PLAN.md). The user
asked for it on 2026-12-01 and approved the Meshy spend for N1–N7. Your own task is in your prompt. This file holds
what all eight share.

## Read first

- The plan: §1–§4 and §8 (the run's rules and the other agents).
- `docs/xeen/AGENT_GUIDE.md` §4 (memory, builds and runs, git and shared files).
- `docs/xeen/lanes/S.md`: Owns, Read first, and the State entries that relate to your families. It explains how
  bindings, Xeen copies and colour tiers were done for 80+ models before you.
- Rebinds and skins: `level_generation/creatures/xeen_tiers_claude/README.md` (`xeen_tiers.py`, `add_region.py`,
  `rebind.py`, `bind.py`, `metal_skin.py`, the spec JSON files).
- New models: every creature rule in `docs/agents/ASSET_GENERATION.md` (Claude's CLAUDE.md has the same),
  `.agents/skills/creature-to-3d/SKILL.md`, the playbook for
  your body (`CLAUDE_HUMANOID_NPC_PLAYBOOK.md` with its arm and hand gate, or `CLAUDE_QUADRUPED_PLAYBOOK.md`),
  `CLAUDE_CREATURE_TEXTURES.md`, `claude_shared/TEXTURE_QUALITY_PASS.md`, `CLAUDE_HD_MASTER_REFERENCES.md`, and
  `level_generation/creatures/ANIM_LIBRARY.md` before buying any animation. Read the README of the nearest finished Xeen project
  (listed in your prompt) and reuse its scripts.

## Sources

- Original Xeen sprites: `reference/mm4_5_world_of_xeen/unpacked/sprites/`. Image numbers (X = Clouds, D = Darkside)
  are in `docs/xeen/research/XEEN_SYSTEMS.md`. They are references only and are never shipped.
- Side-by-side sheets of the originals and our current bodies:
  `level_generation/creatures/xeen_model_audit_20261130/sheets/` (`compare_sheets.py` rebuilds them).
- Per-descriptor encounter counts: `tiercounts.json` in the same folder (`encounter_counts.py` rebuilds it).
- Rows: `assets_dev/worlds/xeen/source/monsters.yml`. Bindings: `assets_dev/worlds/xeen/models/actors.yml`.

## Rules for this run

- **Git.** Never `git add`, `commit`, `stash`, `reset` or `restore --staged`. Other sessions edit the same checkout:
  before editing a tracked file, read `git diff <file>` and keep their changes. Make targeted edits only.
- **Heavy jobs.** Run every Blender bake, game run, scenario and bestiary capture through
  `output/xeen_model_remake/heavyslot.sh <cap GB> <command...>`. Caps: Blender 16, game run or capture 6, Python
  tool 4. At most two game runs of your own at once. Wait on the exact PID; never `pgrep -f`. Never kill a PID you
  have not just checked with `ps -o pid,ppid,cmd -p <pid>`, and only your own workers.
- **Shared binding files.** Edit `actors.yml` and `source/monsters.yml` only inside
  `flock output/xeen_locks/bindings.lock <script>`. Inside the lock:
  1. Re-read the file.
  2. Make targeted edits (a small Python or sed script is safest).
  3. If `monsters.yml` changed, run `python3 tools/xeen/build_world.py`.
  4. Run `build-xeen/game/openyamm --world xeen --headless-validate-actor-models` and require 0 refused.

  Release the lock straight after. Never hold it during a bake or a Meshy wait.
- **Installs.** Install models only with `tools/install_model.py --world xeen` from a source GLB under
  `assets_source/`. Never copy into `assets_dev`, and never edit or re-export an installed model: `assets_dev` files
  are hard-linked into many snapshot roots. D-44: no binding points into `worlds/mm9/` or another world when it needs
  Xeen tiers. Make a Xeen copy (`xeen_<name>.glb`).
- **Scratch.** Put scratch in `output/<your agent name>/`, never `/tmp`. The disk is nearly full, so use `cp -al`
  hard-link copies and delete your scratch when done.
- **No sub-agents.** Do not start sub-agents of your own: the run already has eight.
- **Decisions.** Make design calls yourself, following the plan and the original sprite, and write them in your
  README. Stop and report instead only for something that is the user's call. Examples: spending more than about 45
  Meshy credits on one model, or dropping a family from the plan.
- **No stand-ins** in anything you call done.
- **Docs.** Write a README in your own folder: what was built, scripts, measurements, credits, open points. Do not
  edit `MODEL_REMAKE_PLAN.md`, `lanes/S.md` or `MONSTERS_AND_ITEMS.md`. The orchestrating session updates those from
  your report.

## Checks before you report

1. Every clip passes the playbook gates. For humanoids that is the arm and hand gate, run on every clip.
2. `python3 level_generation/creatures/claude_shared/floor/floor_audit.py` passes on new models; follow the
   playbook for its arguments.
3. The actor-model validation shows 0 refused, and `python3 tools/xeen/check_actor_heights.py` is clean for your
   rows.
4. In game: see each changed descriptor on a map where it is placed, or in an XD-21 tour as in
   `xeen_tiers_claude/make_tour.py` and `check_tour_*.yml`. Look at your screenshots and fix what looks wrong.
5. Recapture the bestiary for your monster ids:
   `heavyslot.sh 6 python3 tools/xeen_site/capture_monsters.py --ids <ids> --jobs 1`. Then build a before/after
   sheet: the original sprite, the old capture and the new capture.
6. `python3 tools/xeen/build_world.py --check` shows 0 differ.

## Report

Reply in the shape DONE / STATE / REQUESTS / DECIDE / USER / NEXT. Include:
- descriptors and skins changed;
- Meshy credits spent;
- paths to the before/after sheets;
- the gates you ran, with their numbers;
- anything you left open or were unsure about.

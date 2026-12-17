# Orchestrating a 3D model batch (new, remade, reduced or retextured models)

The entry page for an agent, Codex or Claude, that runs many creature or NPC model jobs at once: choosing targets,
running workers, spending, acceptance and installing. Written on 2026-12-02 from the runs that worked:
- the MM6 Codex batch (`MM6_CODEX_BATCH_GOAL.md`, 2026-10-12);
- the MM9 overnight runs (`devdocs/mm9_rework/overnight/`);
- the Xeen model remake and reduction (`devdocs/xeen/MODEL_REMAKE_PLAN.md`, 2026-12-01).

The per-model procedure lives in the playbooks below; this page does not repeat it. Read `AGENTS.md` first, then
[Asset generation](../../devdocs/agents/ASSET_GENERATION.md).

## 1. Choosing targets

Pick from the existing audits and plans. Do not invent a target list from scratch. **The current job is
[rework_20261202/ORCHESTRATOR.md](rework_20261202/ORCHESTRATOR.md)**: the MM6–MM8 rework on MM9 and LoMM donor rigs,
a second reduction pass, clip fixes, and the Xeen leftovers, laid out for an orchestrator. The Rise of Baa layer's
monsters have their own brief, [rise_of_baa/ORCHESTRATOR.md](rise_of_baa/ORCHESTRATOR.md). Its evidence is
[the 2026-12-02 re-audit](audit_mm678_20261111/now_20261202/QUEUE.md). The sources these came from:

| World | Where the list is |
| --- | --- |
| Xeen | [MODEL_REMAKE_PLAN.md](../../devdocs/xeen/MODEL_REMAKE_PLAN.md): §2 new models, §8 the run and its open points (N9, sprite villagers, the "Open" notes per model); [lanes/S.md](../../devdocs/xeen/lanes/S.md) State; the side-by-side sheets of originals against our bodies in `xeen_model_audit_20261130/sheets/` |
| MM6–MM8 | [audit_mm678_20261111/README.md](audit_mm678_20261111/README.md): every installed monster ranked for textures, attack energy, cloth tearing and hands (`scores.csv` is git-ignored; rebuild it with the README's Method). Texture queue: [texpass_mm678/HANDOFF.md](claude_shared/texpass_mm678/HANDOFF.md) |
| MM9 | [MM9 rework STATUS](../../devdocs/mm9_rework/STATUS.md) and the overnight ledgers |
| Triangle counts | [REDUCTION_LEDGER.md](REDUCTION_LEDGER.md): what is already reduced; anything over about 10k triangles that is not there is a candidate |

Then classify each target by the cheapest job that fixes it. Each job type has its route:

| Job | Route |
| --- | --- |
| New creature or a full remake | `.agents/skills/creature-to-3d/SKILL.md` (complete production), the [HD masters](CLAUDE_HD_MASTER_REFERENCES.md), the [humanoid](CLAUDE_HUMANOID_NPC_PLAYBOOK.md) or [non-humanoid](CLAUDE_QUADRUPED_PLAYBOOK.md) playbook, [creature textures](CLAUDE_CREATURE_TEXTURES.md) |
| Bad textures, model otherwise fine | [Texture quality pass](claude_shared/TEXTURE_QUALITY_PASS.md) and the texpass handoff |
| Too many triangles | §4 below (no Meshy, no repaint) |
| Wrong colours or a tier missing | Region mask and ramps per [creature textures](CLAUDE_CREATURE_TEXTURES.md); for Xeen `xeen_tiers_claude/README.md` (`xeen_tiers.py`, `add_region.py`) |
| Wrong body, a better installed body exists | Rebind and reskin (Xeen: `xeen_tiers_claude/rebind.py`, a `xeen_<name>.glb` copy; D-44: no binding into another world) |
| Stiff or slow motion, bad hands, torn cloth | The audit's findings, the playbook gates, [timing_review](timing_review/README.md), [creature post-process](CREATURE_POSTPROCESS.md) |
| MM9 creature | [MM9 monster brief](../../devdocs/mm9_rework/overnight/MONSTER_AGENT_BRIEF.md): MM9 non-humanoids keep the MM9 skeleton and clips; humanoids keep MM9 clips with grafted five-finger hands and the head set, never Mixamo |
| Elementals and effect bodies | The non-humanoid playbook's effect-bodied section: Blender shells, no Meshy |

Reference projects with working scripts:
- `mm6_bar1_claude/`: the default humanoid route (source-frame rig, numeric gates);
- `mm6_gob2_claude/`: rig-first on a non-human body, held weapon;
- `mm6_pfem_claude/`: cloth skirt and braid;
- `mm6_pman_claude/`: the cheapest run;
- `mm6_rat_claude/`: a quadruped;
- the nearest finished Xeen project: `xeen_*_claude/`, each with its README.

**Before the first paid job,** write the target list to the user. For each target give the job type, the route and the
Meshy estimate, and wait for a go. Free work that changes nothing installed may start at once: audits, sheets and
candidates. In the Xeen program, design calls go to deciders, not the user (§6).

## 2. Running workers

- **One worker per model project:** `level_generation/creatures/<world>_<name>_<agent>/`. Every script, work file and
  review sheet goes in that project, never in `/tmp` or a scratchpad, which do not survive a reboot. Take a lease with
  `tools/creature_workspace.py` and check that no other lease is active on the creature project.
- **Codex workers** run through `claude_shared/codex_slot.sh codex exec ...`, at most 16 at once. Give each worker a
  written brief file in the repo. The [Xeen remake brief](xeen_model_audit_20261130/REMAKE_BRIEF.md) and the
  [Xeen reduction brief](xeen_reduce_20261201/BRIEF.md) are templates: what to read, rules, checks and the report
  shape.
- **Heavy jobs:** each goes through `tools/heavy.sh <cap>` (AGENTS.md caps). At most three agents run heavy jobs at
  once. The Xeen runs used `output/xeen_model_remake/heavyslot.sh <cap> <command>`, which holds one of three slots.
  - Caps: Blender and MeshLab 8–16, a game run 6.
  - One Blender at a time per worker, with `--threads 4`.
- **Process kill rules:** AGENTS.md "Stopping processes". Kill only PIDs you started and have just checked.
- **No git commands** in workers. The orchestrator commits only when the user asks.
- **Shared docs:** workers write only their own project README. The orchestrator writes results back into plans, lane
  files and ledgers.

Cost controls (user, 2026-10-12): the MM6 batch spent about two Pro-200 budgets for 5 accepted families.
- Fix the brief before launch. New rules apply only to workers not yet started.
- A worker gets at most two review rounds; after that, the orchestrator takes it to the user.
- Triangle reduction is one pass with a stop rule (§4), not an open search.
- Use the shared gate runner `claude_shared/gates/run_gates.sh` with a `gates.json` per project. Do not write
  per-creature gate code.
- Use reasoning xhigh for first production and high for review rounds.
- Measure the first wave's time and usage before widening the batch.

## 3. Spending

- **Meshy** runs only through `tools/run_creature_meshy.sh`; `balance` first. It falls back to the backup account by
  itself.
  - From a sandbox without network, ask once for approval of that command prefix (skill reference
    `full-production.md`, "Reusable execution approval").
  - Default budget: 100 credits per project, about 45 on one model before asking. The Xeen remake spent 15–30 per new
    model.
  - Never resubmit a job whose outcome is uncertain; reconcile it first.
- **Animations:** check `anim_library/` (`build_anim_index.py find`, `meshy_anim_library.py check`) before paying, and
  `ingest` every paid result.
  - Use library clips for attack, cast and death, not procedural keys.
  - Running is a real run (Mixamo "Standard Run"), never RelaxRunForward or Jogging.
- **ElevenLabs** (voices for new bodies): through `tools/run_elevenlabs.sh`. Xeen example:
  `devdocs/xeen/briefs/AU_REMAKE_VOICES_20261202.md`.
- **Near a cap:** before a paid batch that would spend most of what is left under a cap the user set, run `plan` or
  `--dry-run`, report the total and wait. Fitting under the cap is not enough.

## 4. Triangle reduction (the default route for existing models)

Reduce until visuals or the rig suffer, not further. 15k is a ceiling, not a target:
- clothed humanoids land around 6–9k;
- simple rigid shapes land around 5k;
- if no step saves about 15 % of LOD0, record "kept (no useful gain)".

User policy:
- Monsters come first, because many are on screen at once; uniques may stay heavier.
- A reduction that shows no visible change in your own side-by-side sheets is installed without asking. Anything
  visible goes to the user first.

Route:
- [RETOPOLOGY_PLAYBOOK.md](RETOPOLOGY_PLAYBOOK.md), "Default route". The retopology and retexture steps there are on
  demand only; the **no-retexture branch** (geometry only; UVs, textures, skins and clips byte-identical) is the batch
  default.
- [REDUCTION_BRIEF_20261104.md](../../devdocs/mm9_rework/overnight/REDUCTION_BRIEF_20261104.md): the most complete
  statement of the route. It covers the keep sets, `mpqem.py` for cloth, the chart guard, LOD protection, the stop rule
  and the gates.
- [LOD_PLAYBOOK.md](LOD_PLAYBOOK.md): the LOD ladder, shadow LODs and its traps.
- The latest runs: Hesper lane MR (`level_generation/projects/hesper_hive/lanes/MR/SUBAGENT_BRIEF.md`) and Xeen
  (`xeen_reduce_20261201/BRIEF.md`, projects `xeen_*_reduce_claude/`).

Rules:
- Faces stay exact. So does everything a gate depends on: fingers, grip bands, soles, linings and split seams.
- The base is what the game runs. Compare `assets_source`, the project `export/` and `assets_dev` before starting:
  once, a hand-copied runtime had left `assets_source` stale. Keep the inputs in `work/before/` for rollback.
- `claude_shared/reduction_uv_audit.py <reduced> <before> --json out.json` must show 0 LOD0 faces leaving the painted
  charts. Then read the close-up sheets yourself. On 2026-11-04, 12 MM9 installs whose full-body sheets "looked the
  same" had to be rolled back for texture wedges.
- Record each install or rollback in [REDUCTION_LEDGER.md](REDUCTION_LEDGER.md). Add a line to the creature README:
  "LOD0 reduced post-install by `<project>`; a rebuild must re-run it".

## 5. Acceptance and install

- **Judge from the game's material path, not Blender.** Blender and EEVEE renders drop or alter the ORM, normal and
  region-ramp maps; a pale neck collar on the MM9 crow passed a Blender sheet.
  - Capture review-viewer shots with `tools/run_creature_review.py ... shots` ([CREATURE_REVIEW.md](../../tools/CREATURE_REVIEW.md)):
    the user's angles, every skin, several clip times.
  - Read them yourself before calling anything ready. Read close-ups and every tier's head at full size, not only a
    contact sheet.
- Before giving anyone a viewer link, `node claude_shared/check_viewer.mjs <url>` must exit 0.
- **MM9:** new creatures go on the `claude_shared/mm9_overview/index.html` composite viewer; never link a per-creature viewer.
- **Install** only with `tools/install_model.py` from a source under `assets_source/`, after
  `level_generation/decorations/mm8_3d/animated/scripts/check_winding.py` (0 inverted).
  - Never copy into `assets_dev`. Its files are hard-linked into snapshot roots: edit tables there by temp file and
    rename, never in place.
  - Run the world's actor-model validation afterwards (`--headless-validate-actor-models`, 0 refused).
- **In game:** see each changed monster on a map that places it, or in a tour. Xeen example:
  `xeen_tiers_claude/make_tour.py`. Look at the screenshots.

## 6. Xeen specifics

Read `devdocs/xeen/AGENT_GUIDE.md` §4 and [lanes/S.md](../../devdocs/xeen/lanes/S.md) ("Owns", "Read first").

- **Bindings:** `assets_dev/worlds/xeen/models/actors.yml` and `source/monsters.yml` are edited only inside
  `flock output/xeen_locks/bindings.lock`, in this order:
  1. re-read the file;
  2. make targeted edits;
  3. `python3 tools/xeen/build_world.py` if `monsters.yml` changed;
  4. the actor-model validation, 0 refused;
  5. release the lock.

  Never hold the lock during a bake or a Meshy wait. Finish with `build_world.py --check` at 0 differ.
- **Sizes:** check `python3 tools/xeen/check_actor_heights.py` (0 errors) and
  `xeen_tiers_claude/remake_viewer/collision_fit.py` (the drawn body against the row's height and radius).
  - A placed actor keeps the height and radius its map was built with, and is drawn at binding scale × stored height ÷
    row height.
  - So a row change for a placed monster is **held** until that map's scheduled rebuild, as a ready edit in
    `xeen_tiers_claude/remake_d/bindings/held/`. No forced map rebuilds (D-243, D-244 in `devdocs/xeen/DECISIONS.md`).
  - Prefer fixing a binding's scale over changing a placed row.
- **Design calls** (which body, which tier colours, rebind or new model, collision values) go to three decider agents
  with one brief. Examples: `devdocs/xeen/reviews/DECIDER_BRIEF_20261201b.md`, recorded as D-n in `DECISIONS.md`.
  Nothing a decider settled waits on the user; only spending, commits and gate play go to the user.
- **References:** the original sprites are in `reference/mm4_5_world_of_xeen/unpacked/sprites/`. Look up image
  numbers in `xeen_tiers_claude/xeen_monster_images.json`: about 60 monsters draw a picture other than their index.
  They are references only and are never shipped.
- **Viewer:** `xeen_tiers_claude/remake_viewer/`, with triangle counts per LOD. Add new models to `build_manifest.py`
  and run `check.mjs`.
- **Bestiary:** after a change, recapture it with
  `heavyslot.sh 6 python3 tools/xeen_site/capture_monsters.py --ids <ids> --jobs 1`, plus a sheet of the original,
  the old capture and the new.
- **Sources:** new or re-exported Xeen GLBs are force-added to the `assets_source` submodule at release time, by name.
  That is the committing session's job, on the user's request.

## 7. Lessons kept elsewhere

When a job touches these, read the linked notes:
- **Retexture:** build the region masks from the new Meshy colours; never paste the old mask or eyes back. The
  quadruped playbook and the LOD playbook have details.
- **Effect geometry:** look at the restored action frames before modelling a maw, flare or crumble (HD masters page,
  quadruped playbook).
- **Helmets and hoods:** project the head textures per layer with occlusion (MM9 monster brief).
- **Bad Meshy hands:** replace them with posed MPFB hands. See `mm6_cle_claude/` and the MM9 guard README.
- **Two-sided Meshy cloth:** replace the lining with an offset inner copy that has the same weights (LOD playbook).
- **Burn maps:** `merge_head_material.compact` drops burn-map textures (quadruped and retopology playbooks).
- **Clip fixes:** solve them on keys, low-pass them, and gate them for jitter against the source clip (retopology
  playbook).

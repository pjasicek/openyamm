# Xeen triangle reduction, 2026-12-01: agent brief

The user, after seeing the triangle counts of the 2026-12-01 model remake
(`level_generation/creatures/xeen_tiers_claude/remake_viewer/`): "for the >10k ones please try to do the tris
reduction with the texture aware stuff". That is the **no-retexture branch** of the reduction route: geometry only, on
the installed source. UVs, textures, skins (`KHR_materials_variants`, region masks, ramps, head sets) and clips stay
byte-identical. No Meshy, no repaint, no spending.

Repo `/home/pjasicek/github/OpenYAMM`. Read `AGENTS.md` first (heavy jobs, killing processes, models installed only by
`tools/install_model.py` from sources). Never run git commands.

## Read before starting (follow them; no new route)

- `level_generation/creatures/RETOPOLOGY_PLAYBOOK.md`, "Default route" in full. That includes "No part to rebuild: skip
  the retexture", the weld-only-identical-weights rule, the coincident-seam rule and every later section that applies.
- `devdocs/mm9_rework/overnight/REDUCTION_BRIEF_20261104.md`. This is the most complete statement of the route:
  - the relaxed keep set for monsters;
  - `mpqem.py` for cloth that curves in motion;
  - the Highwayman's texture guard for clothed humanoids;
  - the chart guard, texture weight 3-8 for thin painted details;
  - LOD protection snapping;
  - the stop rule;
  - the gates.

  Its MM9 paths and its install and review section do not apply; this brief replaces them.
- `level_generation/creatures/LOD_PLAYBOOK.md`: the LOD ladder, shadow LODs, the gates, §7 rerun rules, §9 traps.
- `level_generation/projects/hesper_hive/lanes/MR/SUBAGENT_BRIEF.md`, the latest run of this route (2026-11-27). Take
  its gate list 1-7 as yours. Reference projects: `hh_cerberus_reduce_mr/`, `hh_tyrant_armour_reduce_mr/` (rigid add-ons).
- `level_generation/creatures/REDUCTION_LEDGER.md`: read a few rows. You write your row text in your report; the
  orchestrator adds it.
- Your models' own creature project README and scripts (listed in your task). They tell you the gates that project
  ran, its LOD route, its floor and clip checks, and how it installs.

## Rules

- **How far:** reduce until visuals or the rig suffer, not further. 15k is a ceiling, not a target. Typical results are
  about 6-9k for a clothed humanoid and less for simple shapes. If no step saves at least about 15 % of LOD0, record
  **kept (no useful gain)** with the ladder numbers and stop.
- **Faces stay exact:** eyes, lids, brows, nose, mouth, lips, teeth and tusks, ears, jaw, chin and the neck seam.
  Also keep exactly what gates depend on: fingers and grips, held-prop sockets and grip bands, soles, linings and rim
  caps, and coincident split seams.
- **Source** is the installed `assets_source/worlds/xeen/models/<stem>.glb`. Compare it with the creature project's
  `export/<stem>.glb` and with `assets_dev` before you start. Copy every input to `<your project>/work/before/`: these
  are the rollback sources.
- **Your project:** `level_generation/creatures/xeen_<name>_reduce_claude/`, one per model, holding scripts, work,
  export and review. Keep every helper and temp file there, never in `/tmp` or the scratchpad: they are shared and do
  not survive a reboot. Copy scripts from the reference projects. Never edit another project's files.
- **Leases:** take a lease `xeenreduce:<name>` on your project with `tools/creature_workspace.py`, and check the creature
  project's own lease is not active before you start. Release it at the end.
- **Heavy jobs:** every Blender run, MeshLab ladder, bake, game run and bestiary capture goes through
  `output/xeen_model_remake/heavyslot.sh <cap GB> <command...>`. It allows three heavy jobs at once across all agents.
  - Caps: 8 for Blender and MeshLab jobs, 6 for a game run.
  - About 79 GB is held by the user's desktop Chrome, so a larger cap would wait forever. If a job really needs more,
    say so in your report.
  - One Blender at a time per agent, `--threads 4`.
- **Processes:** kill only PIDs you started and just checked with `ps -o pid,ppid,cmd -p <pid>`. Prefer `timeout`.

## Gates (must be no worse than the installed model)

The MR brief's gates 1-7, plus:
- whatever the creature project's README lists (arm/hand gate, clip gates, floor audit, cloth clearance, grip and
  contact checks);
- `reduction_uv_audit.py`: 0 LOD0 faces leaving the charts. Read the close-ups yourself.
- `check_winding.py`;
- the LOD heights against LOD0;
- variants carried to every LOD and shadow LOD (`carry_variants.py`).

Sheets: before/after side by side, same view, textured, every skin. Show full body front, 3/4 and back in Standing and
two motion clips, plus the face close-up and the spots the playbook names. Put them in `<your project>/review/`.

## Stop at the candidate, then install on the orchestrator's go

1. Report the candidate (format below). Do not install yet.
2. The orchestrator reads your sheets. If they show no visible change, it messages you "install <stem>". Anything with a
   visible change comes back with notes.
3. Install, holding `flock /home/pjasicek/github/OpenYAMM/output/xeen_locks/bindings.lock`:
   - Copy the installed source to `work/before/` (already done in step 1), and the candidate to
     `assets_source/worlds/xeen/models/<stem>.glb` (temp file + rename).
   - Run `tools/check_winding.py`, then `tools/install_model.py --world xeen` the way the creature README does.
   - Run the actor-model check the remake READMEs use (0 refused).
   - File names, nodes, skins, clips, materials and sockets stay the same, so `actors.yml` does not change.
4. Add a line to the creature project README: "LOD0 reduced post-install on 2026-12-01 by `<your project>`; a rebuild
   from this project must re-run that reduction."
5. Write your project README: scripts, replay, measurements.

## Report (under 300 words)

Per model:
- LOD0-3 and shadow counts before and after;
- the ladder step or ratios you used, and what you kept exactly and why;
- gate results before and after;
- sheet paths, absolute: list the ones to look at first;
- the finished export path and the rollback path;
- the ledger row text;
- anything skipped, or left for the user.

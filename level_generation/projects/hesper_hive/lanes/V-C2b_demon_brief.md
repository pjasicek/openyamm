# V-C2b-demon: the demon arm-and-hand fix (sub-agent of lane V-C2b, 2026-11-26)

You finish the demon gate fix that V-C2-demonfix / V-C2-demonfix2 left mid-work when their account hit a usage limit
at 2026-11-26 03:20 (the agents are gone; nothing of theirs is running). Repository `/home/pjasicek/github/OpenYAMM`.
The lead (V-C2b) keeps `lanes/V-C2.md`; you keep the two project READMEs current at every step (they are the resume
point if you stop).

## Read first, fully

- `AGENTS.md`, `CLAUDE.md` (creature rules), `level_generation/creatures/CLAUDE_HUMANOID_NPC_PLAYBOOK.md` in full
  (quick start, the **Arm and hand gate**, G1-G7 rig-first gates, solved fists).
- `level_generation/projects/hesper_hive/lanes/V-C2_brief.md` and `K7b_brief.md` (process, install, data rules),
  `MAP2_PLAN.md` rules.
- `level_generation/creatures/hh_lancer_claude/README.md` and `hh_harrower_claude/README.md` in full: sections
  "Gates (V-C2 demonfix2)", "Gates (V-C2 demonfix)", "Shared gates". The tools are documented there
  (`scripts/motion_fix.py`, `fistkit.py`, `grip_polish.py`, `support_arm.py`, `armkin.py`, `gatesdf.py`,
  `head_fix.py`, `bl_contacts.py`; all numpy, no Blender). Read their docstrings before changing them.
- Solved-grip references: `level_generation/creatures/mm6_bar1_claude/` (sword fist), `mm6_gob2_claude/` (finger
  weights, curved blade gates).
- Gate runner of round 2: `output/hesper_hive/V-C2/demonfix2/tools/gate_all.sh <run> lancer|forge|harrower|vreth`
  (bound-clip copy -> `claude_shared/gates/run_gates.sh` through `tools/vc2_heavy.sh` -> `gsum2.py` LOD0 summary with
  the accepted exceptions). Reports in `output/hesper_hive/V-C2/demonfix2/gates/`.

## State found on disk by the lead (2026-11-26 ~07:30)

- Installed in `output/hesper_hive/root` (01:00): round-1 motion fix for hh_lancer, hh_forgemaster, hh_harrower.
- `hh_lancer_claude/export/hh_lancer.glb` (02:56) = demonfix2 run r2: **4/8** (Standing, Fidget, Running, Dead pass).
  Fails: Carbine_Attack/Hit/Walking L support hand (gap 23-38, pen 7.6-17, wrist 74-93, palm 61-69), Carbine_Death
  lance through the opening R fist 8.17 mm at 0.104 s. Not installed.
- `hh_lancer_claude/work/grip_polish_hh_forgemaster.json` (03:29) written by grip_polish (R pen 12.3 -> 0.3,
  L 0.97 -> 0.21) but **not yet applied**: `export/hh_forgemaster.glb` is still round 1 (00:59, 0/9).
- `hh_harrower_claude/export/hh_harrower.glb` (02:31) used grip polish v1; its gate run r1 is **0/12** and shows a
  regression: L grip gap 24.7 mm in every clip (polish v1 lost the fingers' contact), R pen 3.28. Polish v2
  (`work/grip_polish_hh_harrower_v2.json`, 03:21: L pen 18.65 -> 0.29 with a 17 mm push, R 13.85 -> 1.84) is named in
  `motion_fix_harrower.json` but **not yet solved/applied**. Other open Harrower faults: Attack head 10 mm, Attack2
  blade into body 4.33, L pen 8.6-10 in Attack/ChargeStrike, and round 1's regressions (Attack L elbow hyperextension
  20.9, Attack2 L wrist roll 45.7).
- Vreth: `motion_fix_vreth.json` and `grip_polish_vreth.json` (02:13) exist; the planned route (lead decision,
  cheaper than a body copy) is **Vreth's own clip copies** (`Vreth_*`, motion_fix `rename`) in `hh_harrower.glb` with
  fists solved on his blades; the export has no `Vreth_*` clips yet (30 animations, none Vreth). Vreth was never
  re-gated after round 1. Vreth's binding (`hh_harrower_claude/binding.yml`) must then point at the `Vreth_*` clips.

## Goal

Every bound clip of the Lancer A-C (one model), the Forgemaster, the Harrower A-C (one model) and Huntmaster Vreth
passes the shared gate on LOD0, or fails only on a listed, justified exception of an **allowed kind**: stance, gait
style, the sharp library attack motion (angular acceleration, rotation step, the library attack's own shoulder/wrist
rolls), the deliberately sunk smoke stacks. gsum2.py also waives blow-timing semantics, LOD ratios, the death sprawl
and the Forge's arm stretch p99 ("weights kept"): keep those only with a written reason per row in the README, and
name them to the lead in your report as outside the four allowed kinds; prefer fixing them (the arm stretch p99 is a
weight question: fix it if a weight smoothing or a bone-length fix on the hand/forearm does it without visual cost).
Every grip (gap, penetration, palm), arm-into-body, prop-into-body, head-into-shoulders and floor fault is real and
must be fixed, not waived. Re-gate after each fix and keep a before/after pass table per model in its README.

Cheaper-to-undo design calls you may take without asking (record each under "Open questions" in your README and in
your report): moving a gate grip region to where the weapon is actually held when the mesh shows the hand belongs
there (document it as a config fix with a picture), a second support station, clip copies, small authored-pose edits
that keep the gesture's intent (smooth corrections per `clip-corrections-smooth`: solved on keys, low-passed, jitter
gate against the source clip).

## Before calling it done

1. Viewer check yourself at 48 fps (`tools/run_creature_review.py` / `claude_shared/check_viewer.mjs`, see the
   playbook's viewer section): trace both hands and every weapon through every bound clip of each model, frame by
   frame where the gate was close; look at close-ups of every fist (fingers wrapped, thumb across, no palm through
   the haft) and of the Forgemaster's attack/cast and the Harrower's head in its attacks. Put the trace sheets in each
   project's `review/`.
2. Install: `scripts/assemble.py` (it ends with `motion_fix.py apply`) -> `python3
   level_generation/projects/hesper_hive/tools/kc_apply.py build <glbs>` -> `kc_apply.py install <glbs>` (a plain
   install_model.py turns tiers red). Then `python3 level_generation/creatures/hh_standins_map2/make_binding.py` and
   `python3 level_generation/projects/hesper_hive/build.py` (tables and bindings only, no `--maps`); read warnings.
3. Keep KS's death_rate: deaths land about 1.3 s for tiers (bosses about 1.6 s); if a clip edit changes a death clip,
   re-measure and adjust `death_rate` in the binding. Winding check (0 inverted closed parts) on every new export.
4. One headless load check: a short isolated game run on the shared root that spawns the models (see
   `tools/kc_capture.py` or `hh_kreegan_lords_claude/scripts/capture_ingame.py`), LOOK at the capture.

## Rules

- Heavy jobs only through `level_generation/projects/hesper_hive/tools/vc2_heavy.sh <cap> ...` (gate runs and Blender
  16, game run 6). **At most one heavy job of yours running or queued at a time** (the lead holds the lane's other
  slot). Batch small Blender steps into one run.
- Stopping processes: never kill a parent or grandparent PID, never a PID you have not just checked with
  `ps -o pid,ppid,cmd -p <pid>`; kill only your own saved worker PIDs, or use `timeout`. A previous agent killed
  systemd --user and logged the user out.
- No Meshy spending (this is animation work); if you think a paid job is needed, stop and tell the lead.
- Never install into `output/hesper_hive/root` data the current `build-hesper/game/openyamm` cannot read; nothing into
  `assets_dev`; models only via kc_apply (above). No C++ builds (report engine needs). No git add/commit/stash/reset/
  restore. No Vulkan. Game runs via `./tools/run_game.sh --isolated <unique name>` waiting on the exact PID.
- Other sessions edit the same checkout: targeted edits only. Do not edit `lanes/V-C2.md` (the lead does); do not
  touch `hh_nobles_claude` / `hh_noble_bosses_claude` (the lead is working there). Edit `tools/kc_apply.py` only in
  your models' lines, by targeted Edit.
- Work until done or about 300k tokens of context; then stop with both READMEs current ("Next (resume here)").

## Final message (under 400 words)

DONE / STATE / per model: pass counts before -> after (LOD0, with the exceptions applied, and which exceptions) /
INSTALLED (paths, times) / death clip times / viewer trace sheets (paths) / OPEN QUESTIONS (options taken) / NEXT.

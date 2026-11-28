# Deciders Q3: three open questions (2026-11-28)

The user: "ask 3 deciders per question". Three independent deciders take each question; their answers are compared
afterwards. Repo /home/pjasicek/github/OpenYAMM. Read AGENTS.md first.

This is read-only: no edits, builds, game runs or git writes. `git log`, `git status` and `git diff --stat` are fine.

Background on today's state:
- Hesper was moved into `assets_dev` for a release (lanes/HR.md, which has the report and a proposed commit split).
- Several fix lanes are finishing, and their logs are in `level_generation/projects/hesper_hive/lanes/`.
- The user plays with `build/game/openyamm`.

## Q1: engine stair step-up

Lane ST (lanes/ST.md, "Engine step") found:
- The party climbs reliably only on slopes. Even 32-high risers stopped it on some flights and not others.
- A riser's top edge counts as a wall or as a step depending on rounding: in `collideSphereWithFace`, the riser's top
  edge wins the tie against the step's front edge.
- Hesper worked around it with invisible ramps over its stairs.

Lane PF (lanes/PF.md, `tests/body_fit.py`) found:
- D12's pit beasts and dais lords can't climb 32-deep stair treads.
- Fire bowls block the D12 Nobles' stair doors.
- D09's Hellwyrms are wider than the Roost's doorways.

Lane TY fixed the path planner refusing steep flights (`PathMap::traceWalkBody`).

Decide:
- whether to fix the engine step-up now, after the release, or not;
- the approach: what to change, and how to prove MM6-MM8, MM9 and Xeen movement isn't broken (parity tours, release
  scenarios, stair walking tests on classic maps);
- what to do about the D12 fire bowls and the D09 Hellwyrms (data or map fixes), and when.

Verify the code facts yourself.

## Q2: CPU use and pathfinding

The user saw all 32 threads near 100 % while their game ran at Kreegfall's default spot (-23552, -20480) with only
2 monsters targeting them. They suggested that rooted and non-combat monsters skip pathfinding completely, "+ idk
what else".

The orchestrator found that the screenshot's 74-thread process was a lane's capture run (`build/game/openyamm --world
hesper`, a loading tour at 2400x1080 fullscreen). It held about 30 threads at about 80 % each for over a minute. The
user's own game was at about 63 % of one core then. That looks like worker threads spin-waiting.

Read:
- the engine's job and worker thread system;
- the pathfinding (`PathMap`, actor AI update);
- how idle, rooted (Stationary) and out-of-combat actors are updated.

Decide:
- whether to profile and fix now or after the release;
- what to measure (perf, the worker spin, per-system timings) and on what quiet-machine setup (memory note "Shared
  build measurements", `tools/PERF_PROFILING.md`, `devdocs/agents/GAME_RUNS.md`);
- which optimizations to make: skipping pathfinding for Stationary, idle or far actors; a worker idle policy
  (sleep, not spin); others you find;
- how to verify no AI behaviour changes, MM6-MM8 included.

## Q3: commits

The user's standing rule: never stage or commit without their explicit ask. Last time they asked "yes commit all
the stuff besides the hesper world itself", and I made commits as the sole author with no Co-Authored-By trailer
(memory note "Commit authorship").

Now Hesper itself goes into the release (H-104), and the working tree also holds other sessions' uncommitted work:
- MM6 MMMerge Lua edits;
- Studio work in the same files as ours;
- Xeen texts in the language templates;
- `packages.yml` edits;
- and more.

Read `lanes/HR.md`'s proposed split and `git status`.

Decide:
- whether the orchestrator should commit now, or prepare the split for the user to review and stage;
- the exact commit order and grouping;
- how to separate other sessions' hunks (`git apply --cached` with patches, as last time);
- what must not be committed: other sessions' work, `output/`, temporary files;
- the `assets_source` submodule and Git LFS or large-file concerns for the 2.1 GB world package (check how Xeen's
  package was committed);
- whether to push or leave pushing to openyamm-81 / the user;
- which checks must pass first.

## Answer (under 500 words)

Answer only your one question:
- the ruling;
- the concrete plan;
- the risks;
- your confidence.

Mark anything you couldn't verify.

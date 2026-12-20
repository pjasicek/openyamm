# Brief for every agent that implements a package of the content mod finish

You implement one package of [FINISH_PLAN.md](FINISH_PLAN.md). Several agents work in this one working tree at the
same time, on other packages. Read before you start:

1. `AGENTS.md` (project rules: coding style, no hack fallbacks, heavy jobs, game runs, stopping processes).
2. [FINISH_PLAN.md](FINISH_PLAN.md): the decisions, your package's row, which files you own.
3. Your package's section in the review it comes from ([REVIEW_ENGINE.md](REVIEW_ENGINE.md),
   [REVIEW_CONTENT.md](REVIEW_CONTENT.md), [REVIEW_DOCS.md](REVIEW_DOCS.md)). Its file and line numbers were right on
   2026-12-20; check them again before you rely on them.
4. [The implementation plan](../MODDING_IMPLEMENTATION.md) and `devdocs/NAMED_MODS.md` section "Content mods
   (format 2), as built so far".

## Shared tree rules

- Edit only the files your package owns, plus new files of your own. When you need a change in a file another
  package owns, do not make it: say so in your final report.
- Everything is uncommitted on `main`. Never run `git add`, `commit`, `stash`, `reset`, `restore`, `checkout` of a
  file, or a worktree. Do not revert or reformat changes you did not make.
- A build error in a file you did not touch is another agent's edit in progress. Wait a few minutes and build again;
  do not fix it. If it persists past 20 minutes, say so in your report.
- Builds are shared and serialized. Build only through the lock and the memory cap:

  ```sh
  flock -x /home/pjasicek/github/OpenYAMM/level_generation/projects/mm9r_common/locks/cmake_build.lock \
      /home/pjasicek/github/OpenYAMM/tools/heavy.sh 24 cmake --build /home/pjasicek/github/OpenYAMM/build \
      --target openyamm_unit_tests openyamm -j16
  ```

  Studio: `openyamm-studio/build.sh` under the same lock and `tools/heavy.sh 24`. A game or scenario run:
  `tools/heavy.sh 6 timeout 600 ./build/game/openyamm --headless-run-scenario <file> --scenario-no-color`
  (never `--set` before `--headless-run-scenario`). Never run a Vulkan build.
- Shell commands: one tool or a short pipeline, absolute paths, no `cd X && ...`, no heredocs, no `rm` of a relative
  path or a glob. Multi-step work goes in a script you write with the Write tool under
  your session's scratchpad (a `<package letter>/` folder in it) and run with `bash <absolute path>`. Python
  goes in `.py` files.
- Never kill a process you did not start; check a PID with `ps -o pid,ppid,cmd -p <pid>` first.

## Done means

- Code meets `AGENTS.md`'s style: C++20, 120 columns, braces on new lines, `m_` members, explicit types, no
  `[[nodiscard]]`, player-visible text through `Engine::tr()`. No leftover diagnostics.
- Tests: the cases your package's review section names, in your own new test file where it says so (add one line
  to `tests/CMakeLists.txt`). Run your focused cases and
  `./build/tests/openyamm_unit_tests --test-case='*content mod*,*named mod*,*Named mod*'`, and the mod scenarios
  `tests/scenarios/mods/*.yml` (each through `tools/heavy.sh 6`). The orchestrator runs the full shard suite and
  co-op checks between waves.
- Notes: tick your boxes in `devdocs/plans/MODDING_IMPLEMENTATION.md` and add a short "As built" line under the step,
  and update `devdocs/NAMED_MODS.md` "Content mods" when behaviour a modder sees changes. Change no other plan text.
- Report (your final reply, under 400 words): what you built, with files; tests run and results (pass or fail
  counts, verbatim failures); what you could not do and why; any change you need in a file another package owns.

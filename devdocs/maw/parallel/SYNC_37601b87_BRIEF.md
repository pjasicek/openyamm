# MAW sync 37601b87: brief for the porting agents

The rows to port are in [UPSTREAM_SYNC_37601b87.md](../UPSTREAM_SYNC_37601b87.md) (row ids such as B1, F3, E1). Each
agent owns the rows its prompt names, and no others. The local MAW clone (`/home/pjasicek/github/Maw-Mod-MMMerge`) is
at `37601b87`, and the sync doc's MAW line numbers refer to it. MAW's code is the truth: the doc's rows are a
summary, so read the MAW source for each row before porting it. Specs: `devdocs/maw/COMBAT_SPEC.md`,
`CLASSES_SPELLS_SPEC.md`. Do not "fix" a row recorded in `devdocs/maw/DEVIATIONS.md` unless your rows say to retire
it.

## Rules

- Never copy MAW Lua. Reimplement it in C++ (or YAML/TXT data) in the repository's style (AGENTS.md: C++20, 120
  columns, braces on new lines, `m_` members, explicit types, no `[[nodiscard]]`). Comments cite the MAW source as the
  existing MAW code does.
- The Standard ruleset's behaviour must not change. Put MAW behaviour behind a rules hook whose Standard default does
  what the engine did today, with no extra random draws on Standard paths. Austerity-only rows check the challenge
  mode the way the existing Austerity code does (grep `austerity` in `game/rules/maw/`).
- Player-visible text goes through `Engine::tr()`, or into the ruleset's `data/texts.yml`, per
  `devdocs/LOCALIZATION.md`. Add English only; the coordinator runs the language pass afterwards.
- Git: never run `git add`, `commit`, `stash`, `restore`, `reset`, `checkout -- <file>` or `clean`. Other sessions
  (Kore, Hesper, Xeen) have uncommitted edits in this tree, some in `SaveGame.cpp`, `IndoorWorldRuntime.*`,
  `OutdoorWorldRuntime.*`, `PartySpellSystem.*`, `TurnBasedCombatRuntime.cpp` and `tests/CMakeLists.txt`. Leave every
  change you did not make exactly as it is.
- Three MAW agents edit at the same time. Edit shared files only with small Edit-tool replacements, never by
  rewriting a whole file, and re-read the region right before each edit. Shared: `MawCombatRules.*`,
  `MawSkillRules.*`, `MawSpellRules.*`, `CombatRules.*`, `SpellRules.*`, `ItemRules.*`, `tests/CMakeLists.txt`,
  `DEVIATIONS.md`, `data/texts.yml`, `GameplayProjectileService.cpp`, the world runtimes. Finish a header's edits
  before you build.
- No save-format change in this wave. If a row really needs one, stop and report it instead.
- No Vulkan builds. Do not edit generated Lua event files.

## Build and test

- Use your own build tree, never `build/`:
  `cmake -S /home/pjasicek/github/OpenYAMM -B /home/pjasicek/github/OpenYAMM/build-maw-<x> -DCMAKE_BUILD_TYPE=Release`.
- Build only the targets you need, always through the memory guard:
  `/home/pjasicek/github/OpenYAMM/tools/heavy.sh 24 cmake --build <tree> --target openyamm_unit_tests -j16`.
  The first build of a new tree is a full build, so expect a long wait.
- Crashes in code you did not touch, implicit destructors or `Party::operator=` usually come from another agent's
  header edit compiled half-way. Touch that header, rebuild and retry before debugging (memory: build race).
- Put unit tests (doctest) in **your own new file**, `tests/MawSync37601b87<Area>Tests.cpp`, registered in
  `tests/CMakeLists.txt` next to `MawUpstreamSyncTests.cpp`. When you change an expected number in an existing test,
  say why in your report.
- While iterating, run your test cases only: `<tree>/tests/openyamm_unit_tests --test-case='*pattern*'`.
- Before you report:
  - Run the whole unit suite in 12 parallel shards (doctest `--order-by=rand --rand-seed=7 --first=a --last=b`;
    count failures from the "TEST CASE:" lines). Known unrelated failures are asset-owner work (actor previews,
    model bindings, LOD).
  - Run all ruleset scenarios, 8 at a time: `ls tests/scenarios/rulesets/*.yml | xargs -P8 -I{} <tree>/game/openyamm
    --headless-run-scenario {}`. Build `openyamm` for this too.
  - If a failure might predate your work, check it on a `build/` binary built from the same tree before blaming
    your change, or report it as unverified.
- Shell rules: simple commands with absolute paths; `git -C`, not `cd`; multi-step work goes in a script in your
  scratchpad. Never kill a PID you did not start (AGENTS.md "Stopping processes").

## Report

Return per row: ported / partly / not ported (and why), the files and functions changed, any new deviation rows,
tests added or changed with their results (unit shards and scenarios), and open questions. Do not edit the sync doc's
status; the coordinator merges the reports into it.

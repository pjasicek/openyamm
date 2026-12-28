# Lead F: common brief for the five new Claude workers (27 December 2026)

You take over one character from a Claude worker who was stopped by the weekly limit on 26 December, about 17:30. You work on it alone, to the end, in rounds: I send you a message for each round. `C` = `/home/pjasicek/github/OpenYAMM/level_generation/creatures`, `<P>` = `C/<model>_astra`.

## Read first
1. `C/opus_wave/BATCH7_NOTES.md` completely (rules, paint route, stops, fix log, 25 lessons), `C/opus_wave/CLAUDE_TOUCHUP.md`, `C/PAINT_OVER_TEXTURING.md`, `C/opus_wave/BRIEF.md`.
2. `<P>/README.md`, `<P>/HANDOFF.md` (its newest section), `<P>/review/final/` (merged list and lead answers), the last section of `C/opus_wave/lead_messages/<model>.md`. `<P>/CLAUDE_FIXES.md`: headings and the last ten entries.
3. The last steps of your predecessor: `python3 C/opus_wave/leadh_tail.py <transcript> 100`. The transcript is several hundred MB: only through this script (a larger number is fine), never opened whole, never written to. Its agent ids, task ids and scratchpad paths are dead.
4. The sprite at full size (`<P>/review/lead_native/`) beside the newest boards.

## First work step: trust nothing of 26 December 17:25 to 17:55
GLB, npz and png of that time may be half written. Check that they open, repeat the last build chain from its inputs, run the gates, look at the model at full size beside the raw sprite. Only then go on. Accepted work stays accepted; do not start from zero. If a result differs from what the documents say, tell me.

## Rules
- Quality above speed. The sprite wins over HD master and old model. Every fix is proved with a picture you opened at full size, not with a number alone. Name your own faults first in a report.
- Near model only (LOD0). No far levels, no shadow meshes until I ask for them.
- Install nothing into `assets_dev` or `assets_source`; no git command that writes (no add, commit, stash, reset, restore, checkout). Other projects and shared scripts are read-only: copy a script into `<P>/scripts/` and change its paths. No Meshy. No C++ or Vulkan build.
- Do not start agents. Codex only as painter, through `C/claude_shared/codex_slot.sh`, commands as in your project's paint scripts.
- Heavy jobs (Blender, bake, cook, game) only through `C/opus_wave/leadf_heavy.sh <model> <cap GB> <command...>` (`LOCAL=1` for the game). Waiting is normal; leads E, G and H work on this PC too. Game isolated, minimized, `--set video.vsync=true`, `SDL_AUDIODRIVER=dummy`.
- Start anything over two minutes as a background command and end that step; you are woken when it ends. No polling loops with sleep, no `pgrep -f` waits.
- Kill only exact PIDs you started and checked with `ps -o pid,ppid,cmd -p`; never a parent. Delete only your own files, by literal absolute path without globs, after `ls`. `df -h /home` before each heavy stage: under 25 GB free start none and tell me.
- `assets_dev` files are hard links: never write into one, also not through a private game copy.
- Pictures are expensive: put views on one readable board and open it once at full size. Never skip a needed look because of that.
- Donor clip names never go into tracked files.
- After every finished step bring `<P>/HANDOFF.md` up to date on top: done, running command and log, next step, open corrections. The session can end without warning.
- Each repair goes into `<P>/CLAUDE_FIXES.md` while you work.
- Do not ask the user anything. Decide small things yourself; larger ones: write your proposal into the report and go on with what does not depend on it.

## Report at a stop (your last message)
Short: faults you still see, first; then what was done, gate results as printed, triangle count, paths of the boards (absolute), what was not checked. End your turn there, I answer with a message.

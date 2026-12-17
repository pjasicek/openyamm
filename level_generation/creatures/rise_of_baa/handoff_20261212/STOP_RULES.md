# Stop for the release (2026-12-12, orchestrator)

The user is scoping the Rise of Baa work down so it does not block a release. Only the four Summoner pets
(rob_bear, rob_imp, rob_devil, rob_archdevil) are finished and installed; every other lane stops now.

How to stop:
1. Start no new step. A step that is writing files right now may finish (a Blender build, a far-LOD run, a download
   of a Meshy job that was already paid for); cancel queued heavy jobs you started (kill only your own checked PIDs,
   after `ps -o pid,ppid,cmd -p <pid>`). Do not send new Meshy jobs.
2. Install nothing. Leave `assets_dev`, `assets_source` and `assets_cooked` as they are.
3. Release every lease you hold (`tools/creature_workspace.py release ...`).
4. Write `handoff_20261212/<lane>.md` (a few lines per family): what is built and where (export path and sha), what
   was accepted by the orchestrator and is waiting only for an install word, what is half done and the exact next
   command, credits spent, and anything that looked wrong. Keep the project README current as usual.
5. Reply to the orchestrator with one line, "stopped, handoff written", and end.

# Pause of the wave, 2026-12-22 evening (the user asked for it)

The user wants to stop now and resume later from the exact state. A **new agent without your memory** must be able to go on from your files alone.
Do this now, in this order, and then end your turn:

1. **No new work.** Start no new render, bake, Codex or game job. Let a job finish only if it ends within about 3 minutes; otherwise stop it. Stop only
   processes you started yourself: check each PID with `ps -o pid,ppid,cmd -p <pid>` first, never a parent. The same for your jobs on the server.
2. **Consistent files.** No half-written script or model: finish the edit you are in or take it back. If the last step made something worse, say which
   file is the last good one. Nothing you need may live only in `/tmp`, `/dev/shm` or a scratchpad: copy it into `work/` of your project (check the copy).
3. **Installing (only the goblin soldier).** If nothing in `assets_source`, `assets_dev` or `actors.yml` has changed yet, do not begin. If you have begun,
   finish the install and its validation, or restore the backup completely. Never leave it half done. Say clearly which of the two is true.
4. **Write `HANDOFF.md` in your project folder** (at most 120 lines, plain facts):
   - **State:** which stop was passed, what is being worked on, what is done, what is half done.
   - **Files:** the current source of truth for shape, game mesh, rig, clips, UVs, paint, export; which are frozen; the last good versions.
   - **How to run:** the exact commands to rebuild and check, in order, with rough times; environment needs (server, venv, Blender version, variables).
   - **Open list:** every point from the lead's last review and from the Astra tips with done / open / partly, with the numbers you measured last.
     Quote the lead's open points in full; the messages are not saved anywhere else.
   - **Next steps:** the first three things to do, concretely, then what remains to the next stop.
   - **Traps:** what you tried and dropped, and why; gates that give false alarms; anything a newcomer would do wrong.
   - **Binding:** the proposed `actors.yml` block or the path to it; Meshy credits used; Codex sheets used and whether some are missing.
   - **Pictures:** the paths that show the current state best.
5. Bring `README.md` in line where it is now wrong. No git add or commit.

Your last message: five lines at most. State, first next step, anything still running (there should be nothing), anything unsafe or half done.

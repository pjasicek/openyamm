# Rules for the audit fix lanes (F1-F5)

- Your list is your lane's section of `TRIAGE.md`; the evidence is each family's `REVIEW.md` (panel names, raw shots
  in `<family>/<tier>/raw/`). Blockers first, then visible. Read the family's project README before touching it: it
  records how the model was built, its scripts and its gates.
- Several lanes touch the same families. Work on a family only while you hold its lease:
  `tools/creature_workspace.py claim --project <abs project> --identity engine:<engine id> --owner rob_<lane>_audit`
  (release it when you finish that family, so the next lane can start). A held lease means another lane is working:
  do another family and come back. Always start from the project's current sources; never revert or overwrite another
  lane's change. Rebuild from the project's own scripts, not by editing exported GLBs.
- Heavy jobs (Blender, MeshLab, game runs) only through
  `level_generation/creatures/rise_of_baa/scripts/heavyslot.sh <cap GB> <command...>` (Blender cap 16).
- No Meshy credits without asking the orchestrator first (say what, why, how many credits).
- Keep every gate the project already runs (run_gates, grip_audit_gate, texture_quality, winding, neck seam...), add a
  check where the fault had none, rebuild the far LODs through `level_generation/creatures/lod_repair_claude` when
  LOD0 geometry or texture changes, and the cook sidecar.
- Proof for each fixed family: before/after shots of the same panels as the audit sheet (re-capture with the audit
  scripts in `scripts/`, `run_family.py <family>` after deleting that tier's `raw/`, or `tools/run_creature_review.py`
  shots), plus the gate numbers. Put them in `<family>/fix_<lane>/`.
- Mark each row of the family's REVIEW.md `fixed (<lane>, <version>)`, `accepted (<reason>)` or `left (<reason>)`.
  Report to the orchestrator per few families; do NOT install. `tools/install_model.py` only on the orchestrator's
  word, then the Android cook for the installed models.
- Never run git add/commit/stash/restore/reset. Absolute paths, no `cd` chains, scripts in files (no heredocs into
  interpreters), no rm on relative paths or globs. Kill only PIDs you started, after `ps -o pid,ppid,cmd -p`. Every
  helper process you start (Blender, headless Chrome) dies on every exit path. One line per family in
  `rise_of_baa/LEDGER.md` when it is ready for install.

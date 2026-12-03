# Paused at user request · 2026-12-03

Private candidate SHA-256 `0c75f7762c4801cb33daab772906766bcfffdd859430b46bf4f5bc4b4e016c99`. Original CLI session `01a23a83-d317-78e3-a8ce-33481bbf15db`, xhigh reasoning. The CLI and its child jobs have exited. The project lease is retained. The candidate is in progress. Resume only after a new instruction.

The second trial build, base and revised physical-contact evaluations and site trial exited successfully. The [signed surface comparison](review/gates/revised-surfaces.json), [trial rig](work/rig.glb), [build output](work/trial2.log), earlier [trial snapshot](work/trial1/) and [source study](review/source_study.jpg) are preserved. The contracts receipt currently points at the older source `ef9bdc18bc84`. Rebuild or update all checks/cook against the exact resumed model, assess sleeve/hand excess and other regional/contact witnesses, finish the paired media and verify both MM7 and Xeen (Princess and stock villagers). The FIFO dispatcher was shut down and can be recreated if needed.

From the repository root, after authorization, resume with the existing lease and same session.

```bash
p=level_generation/creatures/mm7_m372_rework_codex
export CREATURE_3D_TOKEN="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["token"])' "$p/work/lease.json")"
export TMPDIR="$PWD/$p/work/tmp"
level_generation/creatures/claude_shared/codex_slot.sh codex exec --sandbox danger-full-access -c 'model_reasoning_effort="xhigh"' resume -o "$p/work/worker-result.md" 01a23a83-d317-78e3-a8ce-33481bbf15db "Read $p/CHECKPOINT.md and $p/BRIEF.md. Resume this authorized private candidate from the saved checkpoint." >>"$p/work/worker.log" 2>&1
```

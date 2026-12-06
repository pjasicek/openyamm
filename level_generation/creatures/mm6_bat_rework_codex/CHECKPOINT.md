# December 3 worker checkpoint

This is the historical pause record. The resumed private candidate and its confirmed hashes are in [the final review](README.md) and [the worker result](work/worker-result.md).

The private build, before/after cook, mounts, tier footage and first global engine regression are present. The private MM6 actor validator resolved 173 descriptors on 59 models with zero refusals; the shared regression resolved all 647 descriptors on 185 models. The second review batch reached the end of `scripts/review.sh`, including indoor, outdoor and lower-light tier footage. Start by inspecting the round-two screenshots, attachment and clearance measurements and the completed switch report in `review/switches.json`. Review all gates in BRIEF.md before publishing a candidate.

Session history is in `work/worker.log`. The final worker sign-off has not been written.

## Checkpoint artifacts

- `export/mm6_bat.glb` SHA-256 `6b73d026ef70315792ced113ec333a49f397394685b8a1331b513032937a9ae8`
- `review/after/cook.json` SHA-256 `d8f742e7b18491d1b798ff77e6d94dc90012b9262f8fe76cf5e2a7867ff80552`
- `review/clearances.json` SHA-256 `02b1c35162f4f6ae42cea2b0be59f4fb62b2acb453a01ab610f853996c1821bb`
- `review/game/mm6_mm7_mm8_actor_models_build_every_binding.log` SHA-256 `df474443dbde2ecf91b7d31e3c8564fb165a92fea788483946b61d07403afeea`

## Resume

The original model lease is retained. The CLI and current heavy batch were stopped after their latest project-local outputs had closed. Resume only on the next explicit authorization from the user or orchestrator. Run from the repository root, using the existing session and existing lease.

~~~bash
p=level_generation/creatures/mm6_bat_rework_codex
level_generation/creatures/claude_shared/codex_slot.sh codex exec --sandbox danger-full-access resume -c 'model_reasoning_effort="xhigh"' -o "$p/work/worker-result.md" 01a23a84-670c-7e41-90a9-2e3d564f4dde "Read $p/CHECKPOINT.md and $p/BRIEF.md. Resume at the recorded checkpoint with the existing lease and finish the private candidate review." > "$p/work/checkpoint-resume.log" 2>&1
~~~

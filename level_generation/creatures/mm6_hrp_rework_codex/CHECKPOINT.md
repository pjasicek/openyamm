# December 3 worker checkpoint

The first correction is paused after the backface-culled renders completed. The unchanged signed v1 is in `work/review1-before`. The current transfer trial is `work/review1/param.glb`; its finished front/quarter/side switch report is `work/review1/map-audit/scores.tsv`. Worst-view consecutive outline errors at 450/180/72 px are 2.3%, 4.9%, and 11.5%. The LOD2 and LOD3 absolute switch measurements meet their 6% and 13% limits. The prior-model relative limits, final live-game comparisons and full tier/pose/colour/material checks still need review before promotion. Continue the first correction from REVIEW1.md, keeping the near mesh, double strike and palettes. Recheck all screen and skin/contact gates before presenting a revision.

Session history and outgoing tool calls are in `work/review1.log`.

## Checkpoint artifacts

- `export/mm6_hrp.glb` SHA-256 `cfcbdf2e2c13f52f12d407057390a7be9c6d0c1452f844a4a57bbb2e0d63033f`
- `work/review1/param.glb` SHA-256 `b41a3254d7bb0d2620ecd98630b47786290f70f317a0f73218bdbe1f497835c6`
- `work/review1/map-audit/scores.tsv` SHA-256 `eec97f29065ea99093ab26f5f3f718fd5c387c2baa8a985335dc1bb557f53ab2`

## Resume

The original model lease is retained. The CLI and current heavy batch were stopped after their latest project-local outputs had closed. Resume only on the next explicit authorization from the user or orchestrator. Run from the repository root, using the existing session and existing lease.

~~~bash
p=level_generation/creatures/mm6_hrp_rework_codex
level_generation/creatures/claude_shared/codex_slot.sh codex exec --sandbox danger-full-access resume -c 'model_reasoning_effort="high"' -o "$p/work/review1-result.md" 01a238cc-8fa2-7ff1-9fd9-26d79a0bd533 "Read $p/CHECKPOINT.md and $p/REVIEW1.md. Resume at the recorded checkpoint with the existing lease and finish the private candidate review." > "$p/work/checkpoint-resume.log" 2>&1
~~~

# Lead: install blocked by the house gait gate (2026-12-18)

The user said to install her. Before installing, the house gate failed:

    python3 level_generation/creatures/claude_shared/postprocess/gait_gate.py --world mm6 --model mm6_pfem.glb \
        --candidate level_generation/creatures/mm6_pfem_astra/export/mm6_pfem_astra.glb --set walking=Walking --set run=Running

- Walking: measured 1.200 m (feet 1.142), trusted; window x1.01. Fine.
- Running: measured 1.228 m (feet 1.193), not the 1.4072 m in your report. With the true stride the Standard chase
  (2.71 model units/s, every tier, MAW the same) plays Running at x1.69: FAIL (window 0.75-1.5x). No sprint needed.

Fix Running so the gate passes with margin (chase about x1.2-1.35; the run's authored speed target is 2.55 units/s,
stride / duration): a longer, still civilian, skirt-safe stride and/or a slightly quicker cycle (cadence should stay
believable, about 160-185 steps/min). Use stride_audit's planted-foot measurement (what gait_gate.py reports) as the
binding stride, not your own. Keep the skirt, hand and floor checks (contacts on Running, floor_audit), rebuild the
runtime GLB with `scripts/build_runtime.sh` (far LODs, variants, viewer) and rerun the gait gate command above until it
prints no FAIL. Update `work/scratch_bindings.json` and STAGE4_REPORT.md with the passing actors.yml values.
Do not install; the lead installs.

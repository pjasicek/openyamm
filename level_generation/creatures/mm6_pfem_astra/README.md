# MM6 New Sorpigal peasant woman (pfem) — Astra-built Blender model (started 2026-12-17)

User request (2026-12-17): HD renders of how the woman should look (Codex image generation), a researched guide to
current agent-usable Blender humanoid pipelines, then Astra (`codex exec -m gpt-6.3-astra`, reasoning xhigh) models,
rigs, animates, UV-packs and Meshy-textures her. Lead: Claude. Installed 2026-12-18 (replaces `mm6_pfem_rebuild_claude`).

| Step | State | Files |
|---|---|---|
| HD masters (Codex, two runs) | done, gated by the lead | `references_hd/00`–`09`, `05_hero_native_pose.png`, `selected_views_review.png`, `CODEX_BRIEF.md`, `generation_runs.json` |
| Pipeline research | done | `research/AGENT_BLENDER_HUMANOID_PIPELINES.md`; repos in `reference/agentic_blender_pipelines/` (gitignored, `SOURCES.md`) |
| Astra stage 1 (model) | done after two lead reviews (`review/LEAD_REVIEW_S1.md`, `LEAD_REVIEW_S1B.md`) | `review/STAGE1_REPORT.md`, `STAGE1B_REPORT.md`, `work/stage1b/pfem_astra.blend`; session 01a28551-0d03-7841-9d9e-4bc81c4969ef |
| Stage 1c fixes + stage 2 rig + clips | reviewed | `review/STAGE2_REPORT.md`, `work/stage2/pfem_astra.blend` |
| Swept hair and Death/Dead skirt | temple strands removed and checked | `review/nocurls_gate.json`, `review/gate_s2.json`, `review/hem.json`, `work/rig.blend` |
| Stage 3 UV + Meshy | Lead paint corrections complete. Frozen UVs retained. | `review/STAGE3_REPORT.md`, `work/uv.blend`, `work/pfem_astra.blend`. 20/60 credits used. |
| Stage 4 runtime GLB + viewer | Installed 2026-12-18 by the user's decision over `worlds/mm6/models/mm6_pfem.glb` (tools/install_model.py; actors.yml PeasantF1 A/B/C rebound: scale 106.6034, Ribs/Neck/Head, Walking 1.2003, Running 1.5961 after the gait gate fix). In-game checks: `review/ingame/` (`scripts/ingame.py`). | `export/mm6_pfem_astra.glb`, `review/viewer/`, `review/STAGE4_REPORT.md` |

The 2K body atlas uses 76.1% with stretch p90 1.28, density spread 1.18 and 0% fragments.
The separate 1K head uses 64.2% with stretch p90 1.21, spread 1.12 and 0% fragments. The removed strands’
charts remain vacant to preserve every other UV. Both have zero
collapsed UV triangles. `scripts/paint.py` writes `textures/pfem_material_classes.png` and
`textures/pfem_head_material_classes.png`. `scripts/tier_ramps.py` measures palettes 786–788.
See `NOTES.md` for replay from the saved downloads. The local paint remains in `work/local_fallback/`.

Resume Astra with `codex exec resume <session> "<prompt>" -m gpt-6.3-astra -c model_reasoning_effort=xhigh
-c approval_policy=never -s danger-full-access` through `claude_shared/codex_slot.sh`.

# Lead note: Meshy is enabled again (user, 2026-12-18) — finish stage 3 properly

The user upgraded the Meshy plan. Balance check: primary 6,102 credits (1,100 monthly + 5,002 permanent).
The temple curls are already removed (LEAD_REVIEW_S3_CURLS.md); paint the curl-free meshes.

Do:
1. Re-claim the workspace with `tools/creature_workspace.py claim ... --budget 60` (same as before) and make sure
   the static Meshy inputs `work/body.glb` and `work/head.glb` are the curl-free, UV-frozen meshes.
2. Submit the two frozen requests (`requests/body_retexture.json`, `requests/head_retexture.json`) through
   `tools/run_creature_meshy.sh`: meshy-7, enable_original_uv, 4K, PBR, HD views 01/03/02/04 (body) and
   06/07/08/09 (head). Poll, download, record task ids and credits in `creature_3d_progress.json`.
   If one draw is clearly bad (wrong face, smeared hair, garments painted across seams), one re-draw per set is
   allowed inside the 60-credit cap; say why.
3. Process per the house texture quality pass: 4K -> 2K body / 1K head downsample once, gentle grade, region mask +
   per-tier ramps from 786/787/788 (one shared set, no per-tier baked base colour), `gutter_fill.py` last, then the
   `texture_quality.py` targets. Keep the local paint as a fallback file, not as the material.
4. Review: lit renders of all three tiers (full body front/back/3-4, head close-ups front and 3/4, hands) next to the
   HD masters, at full size, and fix what is wrong (face, eyes, hairline, hands, hem bands).
5. Rewrite the Meshy part of `review/STAGE3_REPORT.md` with the real results, then release the claim and stop
   before stage 4.

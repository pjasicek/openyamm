# Lead review after stage 3: remove the temple curls (user request, 2026-12-18)

The user looked at the head and asked: "just remove those strands". These are the two loose tube curls on each
side of the face (from `curls()` in `scripts/locks.py`), hanging in front of the ears down to the jaw.

Do:
1. Remove all four temple curls: from the build scripts (so a rebuild no longer makes them) and from the current
   masters `work/pfem_astra.blend` and `work/uv.blend` (and any static `work/head.glb` / `work/body.glb` Meshy inputs
   and `requests/*.json` they feed). Delete the faces; do NOT re-unwrap or re-pack. Every other triangle keeps its
   frozen UVs, so the atlases stay valid (the curl islands just become empty space). Drop their vertex groups/weights
   and any bone that only served them.
2. Check the face side where the curls were: the hair shell edge in front of the ears and the cheek/temple skin must
   look finished (no hole, no open hair edge, no paint of a curl left on the skin or hair texture where it was
   projected). If the local paint baked a curl shadow/AO or curl colour onto the cheek, re-run the local paint for the
   head so that area is clean skin/hair.
3. Re-run the cheap gates: hair open edges = 0, head IoU for 06–09 (report the new values; a small drop is fine),
   triangle count, `texture_quality.py` numbers for the head set, and the contact checks on all 8 clips
   (624 samples).
4. Render the same head close-ups as before (front and three-quarter, clay and lit) as `review/nocurls_*.png`.
5. Append a short "Temple curls removed" section to `review/STAGE3_REPORT.md` with the numbers and file list.
Stop after that; stage 4 is still not started (Meshy is still blocked, the user decides on the plan).

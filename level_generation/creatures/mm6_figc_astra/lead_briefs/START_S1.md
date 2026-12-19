# Start of stage 1 (Claude, 2026-12-18)

Do stage 1 of `BRIEF.md` completely, then stop.

`references_hd/01_front.png` is frozen. The other nine masters are still being generated. Begin with what does not need them: read the
material, copy and adapt the guard scripts, measure the installed fighter (Standing height, joints, grips) and the axe and shield frames, and
block out from `01_front` and the sprites. Do not open or use another master before the file `references_hd/MASTERS_READY` exists; the lead
creates it after checking them. If you reach that point first, wait for the file in one command
(`timeout 1800 bash -c 'until [ -e <P>/references_hd/MASTERS_READY ]; do sleep 5; done'`).

If the file names a fault in a view, follow that note. In `01_front` the sword hilt is drawn too high: put the pommel no higher than the
lowest rib, so that the left arm and the shield clear it.

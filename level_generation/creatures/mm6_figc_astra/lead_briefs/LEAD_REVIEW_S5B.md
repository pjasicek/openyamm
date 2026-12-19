# Lead review, stage 5 → 5b: the shoulder plates are steel again

**Accepted:** both arms are joined to the body in every pose I opened. Keep the mail shirt, its topology, weights, UVs and paint. This version is installed for now (bc569dcd…).

**Rejected: the plates.** Run `python3 review/shoulder_fault/plate.py` in this folder (old = 4c, new = 5):

| | 4c | 5 |
|---|---|---|
| size in bind, width × height × depth | 26.8 × 16.3 × 31.2 cm | 18.2 × 16.2 × 24.7 cm |
| largest bend away from a rigid body | 0.0 mm | right 35.7 mm (Attack), left 32.1 mm (Hit) |
| edge length against bind | 1.00 | 0.71–1.45 |

See `review/s5/attack.png` and the crops Attack 0.45–0.85 front and Hit 0.17 three-quarter: the gold front edge folds into a zigzag like cloth, and a wide purple band shows below it.
The wide sloping plates of the master have become small round caps. My limits (15 mm at the neck, 25 mm underneath) forced this. **They are withdrawn.**

## What to build

1. **The 4c plates back:** their shape, size, paint, trim and thin cloth edge. Small changes to the hidden inside or the neck edge are fine; seen from outside in Standing they match 4c.
2. **Rigid:** each plate moves as one piece on one control (`B_R_Plate`, `B_L_Plate`), weight 1. Largest bend 1 mm in all 933 poses.
3. **Motion of that control:** the neck edge is the hinge and stays by the collar; the plate tips up and turns with the upper arm by a part of its angle, smooth in time, no jumps, at rest exactly as 4c.
   It may sink into the mail where that is not seen. If it still opens too far in Attack, raise the clavicle and lean the trunk more, upper arm a little lower. Impact 0.85 s and edge results stay.
4. **What you see underneath** is the joined mail shoulder, filled out up towards the plate if needed, and a dark lining, never a bright band or the empty hollow. Purple, red and dark red only as the thin
   edge 4c had.
5. **Two small things on the mail:** the inner outline of the hanging sleeve has a sharp tooth just below the armpit (Standing and Hit, front), and the mail ends in a pointed triangle lying on
   the tabard below the armpit (Attack 0.60, side and three-quarter). Round both off, or let them run under the tabard's edge.

## Gates

- `plate.py`: both plates within 5 mm of the 4c size, bend ≤ 1 mm.
- Seen from outside: no background between collar, plate and arm in the 3,620 silhouettes, as in stage 5. Distances are reported, not limited.
- The same 65 crop pairs, and `s5/attack.png` as **three** pictures: 4c, 5, 5b. Judge: is this a stiff steel plate lying on a living shoulder? Open each yourself.
- Everything else from stage 5 again: stretch, topology, LODs and shadows (≤ 12,000), gait, floor, winding, contacts, reimport, LOD means, viewer.

Export to `export/mm6_figc_astra.glb`. **No Meshy, no install, nothing written outside this folder.** Section "5b" at the top of `review/STAGE5_REPORT.md`, pictures in `review/s5b/`. Then stop.

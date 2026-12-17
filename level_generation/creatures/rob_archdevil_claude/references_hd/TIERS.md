# rob_archdevil tiers (lane L1, 2026-12-11)

- A: Archdevil (672, "Arch A", boss), Maestro `xm1430`, folder `references_hd/`

One tier, no B/C masters (L2's BRIEF.md). A V of the Baa devil: the devil's body, stance and open hands (not
Maestro's crossed arms), with ram horns, black swept-back hair and goatee, flame-marked yellow eyes, layered black
pauldrons, a black cuirass with red sigils, chain bracers, a long black tabard front and back, hip tassets, black
leggings and flame-filigree shin greaves over chained calves. No whip. The head turnaround follows after the body
masters pass review.

## Gate notes (lane L1, 2026-12-11)

- RUN 1 and RUN 2 by Codex, one corrective draft per view (raw/). Base: the devil masters (sha256 00 90c1fb02, 01
  ad56d941, 02 2dcecaa8, 03 fb4ec66a, 04 1e0b5693).
- L2's gate, hands, feet and head beside the devil (`rise_of_baa/scripts/l1_landmarks.py`, px master minus devil): hands
  within 5 px in 00-02, feet within 4 px in every view, soles within 2 px. The side views' "hands" band takes in the
  tabard (03 -15, 04 -21/+15); the hands themselves lie on the devil's.
- 04_right was drawn about 13 px left of the devil: a uniform fit on the legs (outline_fit --kind v --v-from 0.82,
  s 0.995; the original in raw/prefit/) put the feet within 2 px.
- Whole-outline IoU 0.81-0.86 against the devil: the horns, pauldrons, tabard and leggings, by design (gate_sheet.png
  row 4, blue). No body pixel of the devil is left uncovered beyond the loincloth's own shape.
- One see-through gap of 57 px inside the left horn's coil in 00 (alpha_holes.py): the coil's real opening.
- head/ (2026-12-11): five views at 1254 square from Claude's 3x crops of the body masters' heads
  (`l1_head_run.sh archdevil`, brief head/BRIEF.md); alpha-cleaned copies in head/clean/. The see-through openings
  inside the horn spirals are real (alpha_holes 00/01/02). The horns are at least the body masters' size against the
  brow-to-chin height. 01 and 02 run nearly to the canvas edges (horns at x 19-1235). 00 is turned less than 45
  degrees (about 20-25).

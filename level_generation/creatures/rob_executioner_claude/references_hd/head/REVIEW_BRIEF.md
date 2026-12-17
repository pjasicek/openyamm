# Reviewer brief: Archdevil Executioner head master set (rob_executioner_claude, Rise of Baa)

You are one of three independent reviewers (ORCHESTRATOR.md section 4.1, "Three reviewers per master set"). Judge the
head master set before a paid Meshy head retexture. Do not open `reviews/r*.md` or `reviews/work_r*` of the other
reviewers. Read-only on everything except your own `reviews/r<N>.md` and `reviews/work_r<N>/` (scratch files, crops,
overlays). Never write to /tmp; never run git; no image generation; no Meshy.

## What to review
`level_generation/creatures/rob_executioner_claude/references_hd/head/`: `01_front.png`, `00_three_quarter.png`,
`03_left.png`, `02_back.png`, `04_right.png` (1024x1024 RGBA), painted by lane L1 on lane L2's head renders
(`input_renders/`, same names), which are the head mesh Meshy will paint: the masters must keep that outline.
The request is in `BRIEF.md` (same folder).

## References
- Maestro's Executioner, identity: `level_generation/creatures/rise_of_baa/native/xm1024/stand/xm1024sa0.png` (front),
  `xm1024sa1.png` (three-quarter), `xm1024sa2.png` (profile); the head is about x 40-200, y 35-135 of the frame
  (enlarge with nearest neighbour). `../../review/maestro_head.png` sets the current model's head beside Maestro's.
- The accepted body masters `../01_front.png`, `../00_three_quarter.png` (skin red, horns).

## Gate (hard faults fail the set)
1. Identity against Maestro and the three notes of the request: burning ORANGE eyes (not pale yellow or white) with
   flames rising over the brows onto the forehead; long pointed ears painted as skin, no earring or ring; black hair
   with a short raised crest; a fuller black goatee running into a short beard along the jaw. Crimson skin as the
   body masters; ivory ridged horns with dark tips as in the input renders.
2. Counts: two horns, two ears, two eyes; nothing extra (spikes, jewellery, third eye, extra horn).
3. The five views show the same head (crest, beard length, flame shape, ear colour agree; left and right mirror).
4. Sides (as the input renders, which are the authority): `03_left` shows his LEFT side, face pointing to image
   left; `04_right` his RIGHT side, face pointing to image right; `00_three_quarter` matches its input render;
   `02_back` straight behind. Each master must show the same side as its input render.
5. Alpha and canvas: 1024x1024; alpha 0 outside the figure with RGB 0 under it, 255 inside, no haze or strays;
   nothing cropped. Outline kept: per view, measure the alpha against the matching `input_renders/` alpha (IoU and
   the largest boundary offset in px); a silhouette that moved (horns, ears, hair cap, jaw) more than a few px is a
   hard fault, because Meshy projects the views onto the fixed mesh.
6. Usable for a multiview retexture: orthographic, even neutral light, no cast shadows, no text or floor.

## Painter's notes (L1, 2026-12-11; judge them, do not take them as settled)
- Each view was warped onto the render's landmarks and its alpha conformed to the render (IoU 1.000 claimed).
- `03_left` is the mirror of the finished `04_right` (the renders mirror to 9 px).
- The head mesh ends just below the mouth, so the goatee shows only as dark tips on the chin in 01 and 00; in 03/04
  the chin under the lip is black beard. The crest reads as swept-back volume inside the hair-cap outline.
- In 04 a flame tongue covered the horn end over the brow; that patch (about x 620-715, y 490-600) was repainted from
  the master's own horn texture and is a little softer.
- The back view's small floating piece below the hair is the mouth interior seen through the culled head (in the
  render too).

## Output: `reviews/r<N>.md`
First line `# Reviewer <N>: Executioner head masters`; then `Verdict: PASS | PASS WITH NOTES | FAIL`;
`Hard faults:` (or none); per view a few lines; the alpha and outline numbers per view; differences from Maestro
that are acceptable; and, for a FAIL, the exact correction to request per failed view. End with the verdict line
again. Keep it under 400 words.

## Round 2 (2026-12-11; the last allowed round)
Round 1 failed three of three on one cause: the outer alpha was exact, but inner part boundaries had moved 10-45 px
(horns painted over the hair, the hairline over the hair cap, the ear backs over the hair in the back view). Its
verdicts are `reviews/r1.md`, `r2.md` and `r3.md`: read them, to check each fault they name. Do NOT read
`reviews/round2/` files other than your own.
- Write to `reviews/round2/r<N>.md`; scratch files to `reviews/round2/work_r<N>/`.
- The mesh's own part-ID masks, same cameras and pixel grid as `input_renders/`:
  `input_renders/parts/<view>_parts.npy` (uint8) and `.png` previews. Ids:
  0 outside, 1 hair, 2 face skin, 3 horn near the skull, 4 ear, 5 eyes and fire, 6 mouth, teeth and other,
  7 outer horn with its dark tips.
- Added to gate 5 (a hard fault): a part painted as another class over a band wider than about 8 px. Examples:
  ivory or ear red on hair; skin or flame on hair or on the horn roots. The input renders themselves score at most
  7 px against their masks.
- Allowed: black beard and brows on face skin; fire on face skin.
- You may use `scripts/head_parts_check.py <masters dir> <out dir>` (out dir in your work folder) or your own
  measure.
- The chin below the lower lip is body mesh, and L2 paints the beard there (`scripts/beard_ex.py`). So in 01/00
  a goatee that shows only as chin tips on the head masters is expected.

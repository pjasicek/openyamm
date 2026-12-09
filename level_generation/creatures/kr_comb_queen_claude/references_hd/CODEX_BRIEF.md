# The Comb Queen's crown and royal abdomen (Kore, lane C, kr_comb_queen_claude, line C-22): HD masters

Scope: image generation only. Write only into `level_generation/creatures/kr_comb_queen_claude/references_hd/crown/`,
`.../references_hd/abdomen/` and `generation_runs.json` in `references_hd/`. No builds, no Meshy, no other files.

These are modelling references for two RIGID PARTS that will be attached to an existing 3D wasp body (on its head and
on the top segment of its abdomen): each part's `00_three_quarter.png` goes to Meshy's Smart Topology to make the
part's mesh, the four others paint it. The arena painting is the authority. Draw ONLY the part, alone, never the wasp.

## Inputs (attached in this order)
1. `references_hd/concept_crop.png`: the Comb Queen in her royal cell (the authority: the tall golden spiked crown on
   her head, and the huge rounded banded abdomen hanging under her thorax).
2. `references_hd/body_ref.png`: the 3D wasp body the parts attach to (its colours and scale only; its own slender
   abdomen will be hidden inside the royal one).

## Part 1: the crown (`crown/`)
A wasp queen's crown: a ring of golden chitin and wax, open at the bottom where it sits on the head, with five upright
spikes, the middle one tallest (about twice the ring's height) and the two at each side shorter, as in input 1; a few
hexagonal honeycomb facets embossed on the ring. Polished deep gold with amber translucence at the spike tips and
darker brown-gold in the recesses. Compact and chunky (it must read at game distance), no thin filigree.

## Part 2: the royal abdomen (`abdomen/`)
The queen's abdomen alone: a big rounded egg shape, wider than it is tall in its upper half and tapering to a short
point, made of five overlapping chitin bands, warm honey gold alternating with dark brown-black bands, glossy, with a
short dark curved stinger at the tapered end. Its top end is a short narrow waist (the stalk where it joins the
thorax). Shown HANGING: the waist at the top of the image, the stinger pointing down, as in input 1.

## Views (per part, 1024x1024 square, transparent background, no floor, no shadow, no text, the whole part with margins)
| File | View |
|---|---|
| `00_three_quarter.png` | front three-quarter, slightly from above (generate first, freeze) |
| `01_front.png` | from the front (the side the queen's face looks toward) |
| `02_back.png` | from behind |
| `03_left.png` | the part's left side (its front toward the image's left) |
| `04_right.png` | the part's right side (its front toward the image's right) |
Generate each part's 00 first and freeze it; then 01 to 04 from it so all five show one part with the same shape.
Near-orthographic camera, even soft neutral studio light, no cast shadows (Meshy bakes light into the paint). At most
one corrective regeneration per view.

## Do NOT
Draw any part of the wasp (no head, thorax, wings, legs); add a stand, wire or base plate; add honey drips or effects;
change the colours; crop the part.

## Records
`generation_runs.json` in references_hd/ (prompt, input paths and sha256, outputs, selected flag, reason) and one
`selected_views_review.png` per part folder.

# cerberus close-up review

One tier was captured: `rob_cerberus_a_installed`. Tiers _b and _c are copies of _a, so these findings apply to all
three.

Accepted in `rob_cerberus_claude/README.md` "Open":
- the lean, hairless shape with three horns per head and a thin tail (Hesper's base body);
- Meshy's rope-like fur banding;
- fine bright strands on the heads in the viewer (three.js specular).

These are not reported. Crops in `review_work/`.

| # | Severity | Tier(s) | Sheet, panel | What | Likely cause | Fix |
|---|---|---|---|---|---|---|
| 1 | minor | a (b, c) | head: front, quarter, right | The mouths do not read as a row of teeth. The teeth and gums are mottled white and pink with dark fur strokes painted across them, and the centre head's lower jaw is mostly white flecks (`review_work/head_f.png`). The eye glow is a ragged red splatter on the brow instead of a round eye. At play distance it reads as red eyes and a pale maw. | paint | Mask the teeth, gum and tongue texels out of the fur pass and repaint them clean (pale teeth, dark gums). Tighten the eye emission mask to the socket. |
| 2 | minor | a (b, c) | hands: L hand front, L hand top, R hand front | A thin light seam line, with a stray bluish pixel, runs straight across both front wrists where the paw "bone" region starts. The silhouette has a small step there (`review_work/wrist_l_top.png`). | UV | Re-run the gutter fill on the wrist chart edge and feather the region-mask boundary across the wrist. |
| 3 | minor | a (b, c) | hands: R hand top | On the right forepaw the faces between the toes are pinched into a star-shaped fold. The dewclaw is stretched into a long, thin dark blade along the paw's side (`review_work/paw_r_top.png`). | mesh | Relax or fix the collapsed faces between the toes, and shorten the dewclaw to the left paw's shape. |
| 4 | minor | a (b, c) | motion_misc: Death 1.150 s and Dead, quarter | The heads pile up in the corpse pose: one head's jaw lies over another head's neck, and they appear to overlap. | clip | Spread the side heads a little in the Death end pose so the heads do not interpenetrate. |

Checked and clean:
- Paws on the floor in Standing, Walking and Bite, with none through the floor or floating.
- Bite: the jaws open and the red maws show at contact (0.72 s).
- The tail moves and stays attached.
- The horns are seated on every head, and the Death and Dead poses keep the mesh intact.

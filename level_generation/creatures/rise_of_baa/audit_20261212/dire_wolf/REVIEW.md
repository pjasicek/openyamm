# dire_wolf close-up review

One tier (`wolf_a_base`). This is the installed MM8 wolf (`mm8_wolf`, skin `wolf_a`), reused. Its mesh keeps the
native MM8 geometry (`mm8_wolf_rework_codex/README.md`: "preserve native detail", coarse native facets on the muzzle,
paws and fangs). By design all four paws are in the air at the Attack contact (0.875 s, about 135-270 mm above the
floor), which matches the native leap. Crops in `review_work/`.

| # | Severity | Tier(s) | Sheet, panel | What | Likely cause | Fix |
|---|---|---|---|---|---|---|
| 1 | minor | wolf_a_base | hands: right (both forearms), R hand outer, R hand top | A solid black triangle sits on top of the right forepaw near the inner toe (`review_work/paw_r_top.png`). It is either a hole into the paw or a dark claw root poking through. The left paw is clean. | mesh | Find the face on the right paw that renders black (flipped normal or claw vertex through the skin) and flip it, fill the hole or pull the claw back in. |
| 2 | minor | wolf_a_base | head: front, quarter, right | Inside the mouth the teeth are a jumble of faceted white chunks over pink gum blobs, with no clear tooth row, and the nostrils are painted as cartoon black outlines. This is native-level detail, but it reads as a mess at close range (`review_work/mouth_f.png`). | paint | Optional. Repaint the gums and teeth inside the mouth into a clean row on the same geometry, and soften the nostril outline. |
| 3 | minor | wolf_a_base | hands: right (both forearms) | A square, box-shaped block with bevelled edges and stretched fur sits behind the right foreleg, on the chest under the shoulder (`review_work/shoulder_block.png`). The foreleg mostly hides it. | mesh | Round off the block, which is probably an elbow fur shell, or tuck it into the chest. |

Checked and clean:
- Paws on the floor in Standing and Walk2, with nothing through the floor or floating.
- Attack leap and landing: the forepaws land first and stay above the floor.
- The tail stays attached and smooth at Standing and at contact.
- The Death and Dead poses keep the mesh intact.
- The green eyes sit in the sockets.

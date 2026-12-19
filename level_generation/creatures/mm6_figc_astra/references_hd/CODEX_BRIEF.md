# Codex brief: HD masters of the MM6 chain fighter (mm6_figc_astra)

Scope: **image generation only**, with your built-in image tool. Write only into
`level_generation/creatures/mm6_figc_astra/references_hd/`. No builds, no Meshy, no other file. These pictures are 3D modelling and
texturing references for an existing game character: a faithful high-definition reconstruction, not a new design.

`inputs/native_tier_a.png` is the ORIGINAL sprite of the game (five views: front, front three-quarter from his right, his right side,
back three-quarter, back). **It decides the design.** `inputs/01_front.png` and the others are earlier HD masters: their armour shapes,
body proportions, face, helmet, mail and cloth are accepted. The grey or black ground is not part of the character.

## What changes against the earlier masters (from the sprite)

1. **Sword.** A real longsword hangs at his LEFT hip: round steel pommel, dark leather grip, straight dark cross-guard with the grip and
   guard standing clear above the belt, then a long slim pale-grey scabbard with a brass tip. It slants: hilt at the left hip, tip lower
   and towards the back, ending at mid calf. (The old master had a short stick without guard or grip.)
2. **Sash.** Below the dark leather belt a separate narrow cloth sash in muted lilac-grey lies over the tabard, slung slightly lower on
   his left side, where the sword hangs from it. The belt itself is dark brown-black leather with a small iron buckle.
3. **Pauldrons.** Same big sloping steel shoulder plates, same size and place. Their border is a band of dark olive-brown leather round
   the whole plate, and below it only a THIN dark red cloth edge at the outer lower rim (the old master had a wide red felt border).
4. **Plate edges.** Bracers, thigh plates, knee cops, greaves, sabatons and the helmet's rims have a narrow dark olive-brown edge band.
5. **Chest emblem.** Flat embroidery on the cloth, about 11 cm wide, centred over the colour split: a grey coiled serpent with a dark
   outline and its tail raised to his left. No metal, no rivets, no button.
6. **Steel.** Dull mid-grey worn steel with fine scratches, not bright, not chrome, no blue.

Everything else stays: horned iron helmet with nasal bar and cheek plates, open face (calm, level brows and mouth, brown eyes, tanned
skin, clean-shaven with light stubble), mail collar, mail sleeves to the elbow, mail legs, split tabard (HIS right half ochre, HIS left
half dark red; on the back the same halves, so from behind ochre is on the image right), front and back panels to just above the knee,
steel bracers, bare hands, strapped leg armour.

## Pose and camera

A-pose: arms about 35 degrees from vertical, hands open and relaxed, five separate fingers, legs slightly apart, feet pointing nearly
forward, air between arms, hands, sword and body. Standing upright, symmetrical. Near-orthographic camera at chest height, soft even studio
light, transparent background, no floor, shadow or text. Nothing cropped. **No axe and no shield.**

## Files

Body 1024 x 1536 portrait, head 1254 x 1254:

| File | View |
|---|---|
| `01_front.png` | straight front (PRIMARY, generate first) |
| `00_three_quarter.png` | front three-quarter, his RIGHT side turned to the camera, as the old 00 |
| `02_back.png` | straight back; sword hilt on the image LEFT, ochre half on the image RIGHT |
| `03_left.png` | PURE side view of his LEFT side: **nose points to the image LEFT**; red half, sword in front |
| `04_right.png` | PURE side view of his RIGHT side: **nose points to the image RIGHT**; ochre half; no sword in front |
| `06_head_front.png` | bust, straight front |
| `07_head_three_quarter.png` | bust, 45 degrees, his right cheek to the camera, nose to the image right |
| `08_head_left.png` | bust, PURE profile, **nose points to the image LEFT**, only one eye and one horn base visible |
| `09_head_back.png` | bust, straight back |
| `10_head_right.png` | bust, PURE profile, **nose points to the image RIGHT** |

Pure side view means: the two feet and the two arms nearly overlap, the chest is seen edge-on, the emblem is not visible.
Busts: helmet, horns, face, mail collar and the shoulder plates, all five at the same scale and height in the frame.

Checks before you select a picture: same man, helmet and armour as `01_front.png`; nose direction as in the table; halves on the right
sides; five fingers; nothing cropped; true alpha; canvas size. At most one corrective regeneration per view, then stop.

Records: append each run to `generation_runs.json` (id, prompt, inputs, output, selected, reason).

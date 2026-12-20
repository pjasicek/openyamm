# Lead review after install: the eyes (2026-12-19)

The model is installed. The user found the eyes wrong in the game (`review/user/eyes_20261219.png`): they read as
pale flat bands with small pupils pushed to one side. Do this as **stage 4c, head maps only**: change only the eye
areas of the head base colour and ORM (and the far levels' head maps that derive from them). Change no geometry, UVs,
weights, clips, LOD cuts or body maps. Re-export, rerun the private candidate runs (close and look), then stop with
`review/STAGE4C_REPORT.md`. Do not install: the lead reinstalls.

## What is wrong

Compare `meshy/head/texture_urls_0_base_color.png` (raw) with `textures/s4b/m406_head_basecolor.png`
(head UV about x 720-880, y 60-330 at 1K):

1. **The sclera fills the whole eye opening as a flat, near-white almond** with a hard edge against the skin. There
   is no upper-lid shadow, no lash line and no darker corners. In the game it is the brightest part of the face.
2. **The iris is small and sits at one end of the opening**, so both eyes glance sideways. With the head turning to
   the party, he looks shifty.
3. **The eye area is mirror-glossy in the ORM** (roughness near 0), so the engine's highlight brightens the white
   further.

The raw Meshy eyes were the right kind (centred iris, soft off-white, pink inner corner, lash line); they were just
not in the openings.

## Repaint each eye inside its opening

- **Iris:** brown as in `references_hd/06_head_front.png` and `07_head_three_quarter.png`. Diameter 42-50 % of the
  opening's corner-to-corner length. **Centred**: the iris centre lies within ±6 % of the length from the middle of
  the opening, the same for both eyes (looking straight ahead, parallel). The upper lid covers the top 15-25 % of
  the iris; the lower edge just touches or clears the lower lid. Dark pupil about 40 % of the iris, a darker limbal
  ring, one small soft catchlight at most (a few texels, off-centre up, the same side in both eyes).
- **Sclera:** warm off-white, never pure white. Shade it: a soft shadow band under the upper lid, darker towards
  both corners, and a pink caruncle at the inner corner. No hard edge: 1-2 texels of dark lash line along the upper
  lid, a thinner, softer one along the lower lid.
- **ORM:** the eye area's roughness about the skin's (± 0.1), metallic 0, AO as the surrounding lid. No mirror gloss.
- Keep the lids, brows, skin, beard and the rest of the face byte for byte outside a 3-texel margin around each opening.

## Gates

- Base colour, 1K: the sclera's mean value is at most 1.45× the surrounding lid skin's mean; no sclera texel above
  sRGB 225 on any channel; the 2-texel ring around each opening is no brighter than the opening's middle.
- Iris placement measured per eye as above, both eyes, and printed.
- **In the game** (private candidate runs, the `look` camera and the close shot, 3× crops of each face beside the
  user's picture and your stage 4b): the eye's brightest 10 % of pixels are at most 1.35× the cheek's mean luma.
  The pupils read as dark dots looking at the camera in the straight-on frame. Show all three tiers.
- LOD1 still shows the pupils; LOD2/LOD3 area means change by at most 3 %.
- Reimport parity and the viewer check as before.

# Lead: stage 3a accepted, do stage 3b (Meshy, paint, tiers), then stop before stage 4 (Claude, 2026-12-18)

Accepted: collar, armholes, mouth, mantle shading, UVs, mask, bakes, request files. **UVs, topology, weights and clips are frozen.**

## A. One vertex-only fix first

`s3a/head_back.png` 180°: the middle nape lock ends in a sharp spike with hard facets. Shorten it by about 6–8 mm, round the tip, and soften
the notch facets beside it. Positions only; UVs, topology and weights stay. Re-run the closed-shell, look and neutral contact checks, re-bake
the head maps, re-export `requests/head.glb` and renew `freeze.json` **before** the head request is sent.

## B. Meshy

Claim (`--identity mm6:pmn2_astra --owner astra --budget 60`), then exactly one body and one head retexture from your request files
(20 credits). A second draw only if a set is unusable, and only after trying to repair it in paint; write down why. Never above 60.
Release the claim at the end. HTTP 402: stop and report. Log the credits before and after.

## C. Points that decide this stage

1. **Cloth colour.** The flat preview is neon beside the sprites (`review/inputs/native_tiers.png`): red must be a deep crimson, green a
   mid wool green, blue a greyed steel blue, with the sprite's wide range from dark folds to light edges. Gate: mean and 10th/90th
   luminance percentiles of the mantle and of the trousers per tier, in an even light at 3 m, against the native pixels of that tier
   (outline pixels left out); mean hue within 5°, saturation within 10 %. Report the table. Violet is judged by eye.
2. **Wool, not plastic:** fine felted weave on mantle, trousers and pouches that does not shimmer at 4–8 m, soft folds from the shoulder
   to the V and the back point, gathers at the knee and pouch necks, light wear at the hem. The tier colour is also on hem, lining
   and the collar's inside. No green left in red, blue or violet.
3. **One skin.** Face, ears, neck, upper arms, elbows, hands: the same warm tan as the masters, between the woman (lighter) and
   the native sprite. Muscle form painted softly on deltoid, biceps and forearm, slightly redder elbows and knuckles; no pink, no
   orange, no dirt, no baked highlights. Gates: both sides of the head/body border within 3 sRGB levels per channel, arms and hands
   against the cheeks within 8. No visible line at the throat.
4. **Face.** Calm, serious, dignified. Remove the masters' forehead lines, frown shadow and dark eye sockets. The mouth line reads level:
   no bright crescent under it, which looks like a smile in clay. Brown irises with a small highlight, partly under the lid. Brows dark,
   soft-edged, as long as in master 06, not raised or pulled together.
5. **Hair and beard.** Near-black brown as masters 06–10, not grey, not ginger, not chocolate as in the preview. Wavy strands following
   the five locks from forehead to nape, darker roots and gaps, soft highlights. Hairline, temples, sideburns, moustache, beard edge and
   nape fade into skin with short painted strands across the polygon edge; no helmet edge at 2 m. Gate: mean luma within 5 %, hue and
   saturation within 5 % of the master in all four head views.
6. **Leather.** Jerkin dark brown, worn, with soft broad folds at the waist, a seam and stitched hem; no tree-ring grain, no muscles
   painted on. Bracers and boots near-black with soft sheen, creases at ankle and toe, sole edge; not varnished. Rope golden with a
   visible twist; pouch ties too.
7. **Staff**, painted locally: old ash wood, grey-brown as the sprite (the preview is too orange), long grain along the shaft, knots,
   the club worn and darker at the crown, the grip slightly polished.
8. No thin black lines, no seams at UV borders (check collar, arms, boots, where your checker changes direction), no baked light.

Post as `BRIEF.md`: 4K to the final size once, gentle grade, `gutter_fill.py` last, `texture_quality.py` on every set.
**Brightness:** the game lost a third to a half of the guard's brightness and a sixth of the male peasant's face, and dulled his hair.
Use the factors recorded in `mm6_gua_astra` and `mm6_pman_astra` and the table in `LEAD_BRIEF_S3A.md`, and keep the levels of every region
as parameters in one file so that I can send numbers after the first game shot.

## Deliver

`review/s3b/`: all four tiers front, three-quarter, side, back; `head_pairs.png` (beside the colour masters, five views); head at 2 m and
4 m from the party's eye, also from 135°, 180°, 225°; both hands; elbow and bracer; belt and pouches; boots; mantle hem and lining from
below and behind; staff with a close-up of the club; `native.png` (tiers beside the native sprites at the same size); `company.png` beside
the woman, the guard and the male peasant with their final textures in the same light; Attack at release and Dead, textured.
`review/STAGE3B_REPORT.md` with the gates and the credits. Look at everything at full size and fix what is wrong first.
No runtime export, no install, nothing outside the project folder except the Meshy claim. Stop.

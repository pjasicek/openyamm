# Lead review of stage 4, and the one correction round (colour and cloth grain only)

The candidates are installed in the game and work: rig, clips, staff, sockets, gait, floor, LOD switches, LOD2 and LOD3 in
the game are **accepted**. Geometry, UVs, weights, clips, hair, face drawing, rope, staff, boots and cuffs stay exactly as
they are. No Meshy job. Write only inside this project folder; **I** reinstall.

Look first at `review/ingame/after/01-close.png`, `after/02-near.png`, `after_look/look_02.png` (new mage in the game) beside
`review/ingame/before/01-close.png` (old mage, same camera). `review/inputs/luma_after.py <run>` is my measurement;
`review/ingame/after/luma.txt` its result.

## 1. Cloth and jerkin have no grain: they read as plastic

Fine grain is the standard deviation of (pixel minus the mean of its four neighbours) over the crop, as % of the mean Y′,
measured in the game's close shot:

| | old mage | yours now | wanted |
|---|---:|---:|---:|
| blue mantle | 8.0 % | 1.3 % | 3.5–5 % |
| green mantle | 6.3 % | 0.7 % | 3–5 % |
| red mantle | 5.5 % | 2.6 % | 3.5–5 % |
| jerkin (blue tier) | 16.7 % | 2.9 % | 6–9 % |
| jerkin (red tier) | 14.6 % | 2.4 % | 6–9 % |

Give the wool (mantle, hem, collar, pouches, trousers) a felted, slightly mottled surface in the base colour **and** in the
normal map: irregular short fibres and small nubs about 3–8 mm across, plus a soft, larger mottling (3–6 cm) of about ±6 %.
Give the jerkin worn suede/leather grain with scuffs at the hem, the welt and over the belt, a little lighter on the raised
folds. Irregular, never a regular weave or stripes: it must not shimmer at 4–8 m (your distance check at 0° and 1°). Keep my
earlier fold limits (darkest fold ≥ 0.70, lightest ≤ 1.20 of the region median); grain sits on top of them. No soot clouds.
The grain must survive the region mask, ramp and texture compression, so check it on the exported, ramped texture. Let LOD1
keep it; LOD2 and LOD3 keep your area means.

## 2. Levels (game light, close shot, Y′ Rec.709)

| | now | wanted |
|---|---:|---:|
| A red mantle / trousers | 85 / 57 | 80–86 / 68–74 |
| B green mantle / trousers | 157 / – | 130–137 / 0.84 × mantle |
| C blue mantle / trousers | 151 / 82 | 106–113 / 80–90 |
| arm A / B / C | 98 / 99 / 81 | ×1.10–1.15 in Y′ |

In the sprite the trousers have 0.84 of the mantle's Y′ in all three palettes; yours have 0.54–0.67 in the game (they are also
more in shade, so aim at 0.80 there). So: raise the trousers' neutral value against the mantle for all tiers, then set the tier
gains. Remember Y′ is not linear: as a starting point the linear gain changes by (wanted / now)^2.2, which is about 0.72 for the
B mantle and 0.49 for the C mantle. Pouches follow the mantle. Set violet D between A and C by eye. Keep hue within 5° of the
sprite and HSV saturation at or a little above the sprite's (A 0.74, B 0.36, C 0.37); in the game I measured 0.70 / 0.30 / 0.34,
so the mantles may gain a little saturation. They must read as dyed wool, not as pastel.
Raise face, neck, arms and hands **together** by the same factor (keep the neck, collar-inside and cheek/arm gates), hue and
saturation unchanged. Hair, boots, cuffs, rope and staff keep their levels. The jerkin's mean stays within 5 %.

## 3. Deliver

1. New `export/mm6_pmn2_astra.glb` (and the staff only if its file changes), all LODs, shadows and the viewer rebuilt, the same
   gates as before passing. Prove in numbers that positions, indices, UVs, weights, joints and animations of every LOD you did
   not need to touch are unchanged against the installed candidate.
2. `review/s5/`: `game_like.png` (all four tiers in front and 34° view in a light like the game's close shot, old in-game crop
   beside them), `grain.png` (mantle and jerkin at 1 m and 2 m, before and after), `distance.png` (0°/1° pairs at 4, 6, 8 m).
   Look at each at full size before you stop, and say what you see.
3. `review/STAGE5_REPORT.md`, short: final levels, the grain and Y′ table (texture-space and predicted for the game), gates.

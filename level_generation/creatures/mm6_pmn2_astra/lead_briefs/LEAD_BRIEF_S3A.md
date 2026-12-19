# Lead: stage 2b accepted with five small fixes, then stage 3a (UVs and paint inputs, no Meshy yet) (Claude, 2026-12-18)

**Accepted and final:** proportions, hands, grip, bare arms and elbows, mantle over the raised arms, all ten clips (recovery, Death,
Dead, Hit and Fidget are right now). Change nothing there beyond what part A needs.

## A. Last shape fixes, before the UVs

1. **Black gap in the collar** (`head_game.png` 0°, 35°, 90°; `aim.png`; `head_back.png` 135°): a dark hole shows between neck and collar,
   left, right and behind. Close it: the collar's lining runs down the inside and meets the neck, or the mantle below it, in cloth.
   Gate: from the party's eye, 0–350° in 10° steps at 2 m in Standing, and in all look extremes of `aim.png`, no backface and no pixel of
   an open interior is visible. The collar's outer edge is still an even hoop: make its height vary a little and lay it lower at
   the sides, as masters 01–04.
2. **Armhole** (`lead_s2b/arms.png`: Standing 0°, Attack 18, Running): the jerkin's edge has a square skin corner on the chest. Make it one
   smooth curve from under the hem round the armpit, with a thin rolled leather edge. Behind the right arm in Walking 21 and Running 14
   (`s2/arms.png`, right side) a dark wedge opens between jerkin, arm and mantle: close it.
3. **Mouth** (`head_game.png` 0°): the smirk became a sad frown. Halfway back: the line level, corners at most 1 mm below the centre.
   Calm and serious, as master 06.
4. **Nape** (`head_back.png` 180°): the hair ends in one straight cut. Let the five locks end at different heights, 10–15 mm apart, with
   small notches between them, and carry their grooves up to the crown so that the outline is not a smooth egg.
5. **Polygon edges on the upper mantle** (`head_game.png`, both shoulders): smooth the shading; move a few triangles there if needed.

Repeat the stage 1 and 2 gates that these touch (contacts, look, closed shells, ≤ 12,000 triangles).

## B. Stage 3a: UVs and everything the paint needs

- UVs as `BRIEF.md` stage 3: `uv_atlas.unwrap`, head set separate and denser, hair strands running along one UV direction as far as
  possible, seams hidden (inner arm, under the hem, behind the ears, centre back under the hair). `texture_quality.py`: atlas ≥ 65 %,
  stretch p90 ≤ 1.5, fragments ≤ 3 %. The staff has its own small set.
- Region mask plan: mantle, trousers and pouches follow the tier (check every native tier sprite); jerkin, rope, leather, skin and
  staff do not. Hem, lining and collar inside belong to the mantle's region. The ramps come from the native palettes of
  A red, B green, C blue, and the violet fourth one. The head material has no ramps (four recoloured materials are expected).
- AO and normal bakes, the Meshy request files in `requests/` (body: masters 01, 03, 02, 04; head: 06, 08, 09, 10, flattened on neutral
  grey by alpha) and the two upload GLBs, checked with a local re-import. **Do not submit anything and spend no credits.**
- Local base colours per region as a preview: each tier lit from front, three-quarter and back, so that the mask can be judged.

## Brightness targets for the later paint (game, `review/ingame/before/01-close.png`, Rec.709, 0–255)

| Tier | mantle | jerkin | trousers | arm | face | boot |
|---|---:|---:|---:|---:|---:|---:|
| A red | 80.7 (part staff) | 53.5 | 80.2 | 133.4 | 121.3 | |
| B green | 134.8 | 46.6 | | 119.9 | 108.8 | |
| C blue | 108.9 | 37.6 | 76.7 | 126.8 | 80.8 | 24.0 |

The old arms are paler than his face; the new skin is **one** tan, the face's.

## Deliver

`review/STAGE3A_REPORT.md`; `review/s3a/`: `head_game.png`, `head_back.png`, `collar.png` (36 directions), `arms.png` as before,
`aim.png`, `uv_body.png`, `uv_head.png`, a checker render from front and back, the mask in flat colours, the tier preview. Look at every
picture at full size and fix what you see first. No Meshy, no install, nothing outside the project folder. Stop.

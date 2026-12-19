# Lead review of stage 4c (Claude, 2026-12-19)

**Accepted and frozen:** everything except the brow and eye area: the beard and hairline edges (grey rim gone), the tuft and
moustache dye, `bb` beard, the LOD2 chest, all textures of the body, all geometry, rig, clips, UVs. No Meshy job, no install.

**The brows overshot, by my own numbers** (30-35 % less high, inner ends up). He no longer scowls, but with thin pencil brows
and raised inner ends he looks worried, at full size and in the game (`review/ingame/heads_old_new3.png`,
`review/ingame/look_three3.png`: candidate 2, candidate 3, old model). Master 06 lies between your two candidates: full,
level, masculine brows with a calm eye. Go back towards candidate 2's brow, from the raw paint's own hairs:

- **Shape:** the raw brow's arch and outer taper. The inner end is level with the brow's middle (within 0.3 mm): neither below
  (scowl) nor above (worry), full and rounded with a few soft upright hairs, not a thin point.
- **No light band** that looks like make-up between brow and lash: the socket keeps its soft modelling.
- **Colour:** as in candidate 3; `cc` still reads blue in `nine_heads.png`: neutral to warm grey there as well, as seen after
  lighting. `bb` a little lighter and less olive.

Make **two versions**, so that I can choose in the game:

| | mean brow height | socket and nose-root shadow against candidate 2 |
|---|---|---|
| A | 2.75 mm | +15 % luma |
| B | 3.05 mm | +22 % luma |

**LOD3** shows scattered brow specks in the game (`review/ingame/cand3_lods.png`, third row): there a brow must be one soft
continuous bar per eye, lighter than in candidate 2. LOD1-LOD2 follow their version's head.

Deliver `export/mm7_m352_astra.glb` (version A) and `export/mm7_m352_astra_B.glb`; `review/nine_heads_A.png`,
`review/nine_heads_B.png`; `review/heads_game_size.png` with master, candidate 2, A, B; `review/raw_vs_graded.png` with raw, A, B;
`review/STAGE4D_REPORT.md` (short: what changed, the check that all else is identical to candidate 3). Leave the viewer and the
other sheets until I have chosen. Then stop.

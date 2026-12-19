# Stage 6: lighter distance levels (Claude, 2026-12-18)

Stage 5 is accepted and installed (sha256 `baf8c982...`). The failed neck gate is settled by the binding: the look is now limited to 45 degrees
yaw and 20 degrees pitch, and these are the limits for every head-turn check from here on.

The user wants the distance levels lighter **if it does not show**. LOD0 and its shadow stay byte-identical.

| Level | Now | Target | Old model | Upper end if the target shows |
|---|---:|---:|---:|---:|
| LOD1 | 5,998 | 4,000 | 3,057 | 5,000 |
| LOD2 | 2,998 | 1,500 | 1,528 | 2,200 |
| LOD3 | 1,798 | 750 | 764 | 1,200 |

- Reduce where nobody sees it: inner collar and tunic lining, under the skirt, soles, ear interiors, separate fingers (LOD2 may join fingers,
  LOD3 a mitten hand), mouth and eyelids, buckle, dense hair locks. Keep the outline: hair, shoulders, sleeves, the tunic hem with its front
  split, hands clear of the body, feet.
- Elbows, knees, shoulders and hips need enough rings for Walking, Jog and Death. Same weights policy: the head is rigid on `B_Head`.
- Shadow levels use the same counts or fewer, with a closed surface, no self-shadow spots on the lit body.
- Re-bake the LOD2/LOD3 maps with the area-averaged method if UVs or charts change; region means within 3 % of LOD0.

## Gates

- Side by side, old stage 5 level against the new one, at the switch sizes 450, 180 and 72 px and at 1.5 times that size, in Standing, the widest
  Walking frame, Jog and a turned head (45 degrees), front, side and back, all in `review/lods/light_*.png`. Look at them at full size. Accept a
  count only when you cannot tell old from new at the switch size without a difference image. Otherwise go up in steps to the upper end.
- Outline change against LOD0 at the switch size: LOD1 at most 1 %, LOD2 3 %, LOD3 5 %.
- Winding, weights, variants, floor, all clips, parity of everything in LOD0, gait with `--candidate`, viewer check.

Export to `export/mm6_pman_astra.glb`, append part E to `review/STAGE4_REPORT.md` with the final counts and why any target was not reached. No
install, no Meshy, nothing outside this folder. Stop.

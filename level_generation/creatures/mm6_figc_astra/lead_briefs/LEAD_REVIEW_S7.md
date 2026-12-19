# Stage 7: captured walk and run, and one clean swing

Stage 6 is accepted and installed (`a4a83518…`): plates, Death, Hit and the idea of the Attack stay as they are. Two things are left.

## A. Walking, Running, Jog, Sprint and Fidget are still typed

`python3 level_generation/creatures/mm6_figc_astra/review/motion_fault/gait_cmp.py` (run from the repository root), normalized to the same height:

| | shoulders turn | hips turn | axe hand travel | pelvis up/down |
|---|---|---|---|---|
| clan soldier Walking | 23° | 0° | 472 mm | 27 mm |
| ours Walking / Running | **4°** | 1° | **83 mm** | 56 mm |
| clan soldier Running | 45° | 12° | 1,075 mm | 42 mm |
| ours Jog / Sprint | **8°** | 3° | **161 mm** | 55 / 46 mm |

He glides with a frozen upper body: the same fault as the old attack. Use the same donor, `mm9_clansoldier.glb`, and the retarget you wrote in `scripts/capture.py`:
1. `Walking` → our Walking, and our Running clip, which has nearly the walk's stride (1.85 m). `Running` → Jog and Sprint (Sprint with more lean and reach than Jog). Trunk, pelvis, neck, clavicles, both arms **and legs**.
   The axe arm swings with the weight of the axe; the shield arm stays carried as the donor's does.
2. Keep names, durations and measured strides (bindings 1.783 / 3.0072 / 3.798), so `actors.yml` stays unchanged. Soles do not slide, loops close, the run keeps its flight phase if the donor has one.
3. Targets: shoulders ≥ 80 % and axe-hand travel ≥ 70 % of the donor's. The axe must not cut the leg, the shield or the tabard: turn the grip or widen the arm a little, do not shrink the swing.
4. `Fidget` from the donor's `Fidget`, fitted to 2.833 s, beginning and ending in Standing. If the donor's clip suits him worse than the present one, keep ours, show both in a strip and say why. Standing stays.
5. The plate driver stays the pure function of the arm. `plate_sync.py` limits as in stage 6.

## B. The swing hesitates

`python3 review/motion_fault/axe_edge.py`: the cutting point reaches 12.5 m/s at 0.767 s, **falls to 6.9 at 0.800**, then jumps to 22.5 at 0.850, and is down to 2 m/s by 0.917.
1. From the hang to the blow the speed rises without a dip (no sample more than 5 % under an earlier one), peak at 0.83–0.87 s.
2. After the blow the axe carries on: at least 5 m/s at 0.90 s, falling smoothly, not stopped dead. He may sink further into the bend.
3. In the blow more speed goes across the edge than along the haft (now 13.9 against 17.4 m/s): open the wrist later and let the head come round. Flat of the blade ≤ 15° off at 0.850 s.
4. Keep hand peak ≥ 12 m/s, shoulders ≥ 60°, wrist gate, blow at 0.85 s, ends in Standing.

## Proof

- Strips of the five clips, 12 frames, front and side, donor / installed / new; the swing as a speed curve, old and new; the two tables again.
- All stage 6 gates on the changed clips, `gait_gate.py` with the existing bindings, LOD ladder 0.25/0.20, viewer. Death, Dead, Hit, Standing, mesh and maps byte-equal or say what changed.
- Export to `export/mm6_figc_astra.glb`. **No Meshy, no install, nothing written outside this folder.** Report `review/STAGE7_REPORT.md`, then stop.

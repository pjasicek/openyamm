# Codex brief: HD prop masters for the Baa glaive (`rob_soldier_glaive`, tiers B and C)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md`, routed by the orchestrator; written by lane L6
(2026-12-10). Procedure for the image work: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_soldier_claude/references_hd/prop_glaive/`.
Do not edit any other file, do not run builds, do not call Meshy.

## What it is for

The Guard of Baa (704, Maestro set `xm1206`) and the Lieutenant of Baa (705, `xm1207`) carry one polearm, the same in
both sets. Lane L6 builds it as a rigid 3D attachment held in the soldier's right fist (the installed MM6 halberd's
grip). The masters are the shape and paint authority for that build: L6 will most likely model it in Blender from the
profile master (blade outline extruded with a bevel, turned shaft) and paint it from the masters, so **a clean, flat,
orthographic profile matters more than a pretty render**.

## Native sources (read these first)

- `level_generation/creatures/rise_of_baa/native/xm1207/attack/xm1207ac2.png`, `xm1207ad2.png` (side frames: the head in
  near profile, the best views), `xm1207ac0.png`, `xm1207ad0.png` (front frames), `xm1207/attack_front.png` (all front
  frames), `xm1207/standing_views.png`.
- `level_generation/creatures/rise_of_baa/native/xm1206/standing_views.png`, `xm1206/attack_front.png` (the same weapon).
- Enlarged sheet of four frames: `level_generation/creatures/rob_soldier_claude/review/props/glaive_native_frames.png`.

## The shape, as the native frames show it

- **Head** (about the top quarter of the weapon), all in ONE flat plane through the shaft:
  - a long, thin, straight top spike continuing the shaft line, diamond-section, sharp point;
  - on ONE side only, a broad blade attached along the shaft just under the spike: its cutting edge is a concave
    crescent ending in two horns, the upper horn longer and sweeping up and outward, the lower horn shorter and
    pointing down and outward; the blade is widest at the horns, its back joins the shaft over a short socket;
  - the other side of the shaft is clean (no axe, no hook); if the frames show a small back spur, keep it small.
- **Socket and collar**: a short iron socket where the head meets the shaft, with a thin yellow-green ring (visible in
  every native frame as a bright green-yellow dot) just under it.
- **Shaft**: long, straight, round, pale grey-white (painted or pale ash), plain.
- **Butt**: a dark iron cap, about one tenth of the length.
- Proportion: the whole weapon is a little longer than the soldier is tall; the head from the collar to the spike tip
  is about 0.28 of the total length; the blade's width at the horns is about the length of the blade along the shaft.

## Colour and material

Blade and spike: dark, blackened steel, satin, with a narrow lighter honed bevel along the cutting edge and the spike's
edges (the native shows the blade near black with a grey rim). Socket and butt cap: dark iron. Collar ring:
yellow-green (brass with a green tint). Shaft: pale grey-white. No ornament, no engraving, no blood, no rust.

## Views (PNG, plain flat mid-grey background #808080, no shadow, no ground, soft even studio light, no perspective
distortion: orthographic look)

| File | View | Canvas |
|---|---|---|
| `00_three_quarter.png` | the whole weapon at a three-quarter angle, head up-right, butt down-left, diagonal across the canvas | 2048 x 2048 |
| `01_profile_full.png` | the whole weapon flat in profile (the blade's face toward the camera), horizontal, head to the RIGHT, blade's cutting edge UP | 4096 x 1024 |
| `02_head_profile.png` | the head only in the same flat profile, horizontal, head to the right, cutting edge up, from 10 cm below the collar to the spike tip, filling the canvas width | 2048 x 1024 |
| `03_head_edge.png` | the head seen exactly along the cutting edge (the blade as a thin sliver: its thickness and bevel), same placement as 02 | 2048 x 1024 |
| `04_head_back.png` | the head in profile from the other face (mirror of 02: shows the back of the blade and the clean side of the shaft) | 2048 x 1024 |

01, 02 and 04 must agree on the outline (02 is 01's head enlarged; 04 is 02 mirrored, same outline). Everything in
one plane: no twist of the blade relative to the spike.

## Runs

- RUN 1: `00_three_quarter.png` only, from the native frames. Stop for the gate.
- RUN 2 (after the gate): `01`-`04` with the selected `00` as input 1.
- At most one corrective regeneration per view; then select the better draft and stop. Records as for the body
  masters (`generation_runs.json`, `codex_last_message_*.md`).

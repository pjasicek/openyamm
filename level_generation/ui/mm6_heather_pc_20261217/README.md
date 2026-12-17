# MM6 NPC 157 (Heather Mitchell) as a player character: portraits and paperdoll (2026-12-17)

Source: `assets_dev/worlds/mm6/icons_x2/npc0157.png` (npc.txt row 1045, negotiator, Kriegspire house 1234).
Working prefix `girle` (the next MM6 woman after girla–girld). Nothing is installed. Review page: `viewer.html`
(`python3 viewer.py`), also the private artifact https://claude.ai/artifact/H2XQANSPppJHRkrZupasRF.

## Method

The Kreegan race recipe (`../kreegan_race_20261216/`) on a human woman, with an MM6 template and donor.

1. HD masters (Codex, `run_codex.sh`): `masters/master_face.png` from `refs/npc0157_hd.png` (the user's HD restoration
   of the portrait; the first attempt from the soft 126x146 bitmap drifted younger and glossier and is kept in the
   `attempt1/` folders) with MM6 girla,
   girlc, girld frame 01 as framing/style (`masters/BRIEF_FACE.md`); the doll master `doll/girle/pose_a.png` on MM6
   girla's doll pose (`doll/girle/brief_pose_a.md`), then the arms `pose_b.png` / `pose_c.png` (`brief_arms.md`).
   After the HD master the doll head alone was repainted (`brief_head.md`, `pose_a_head.png`) and merged above canvas
   row 320 (24 px feather) onto the accepted body painting `pose_a_body.png`, giving `pose_a.png`.
2. Portraits (`girle_portraits.py`, wrapping `../hud_inventory/mm9_pc_portraits/portraits.py`): template girla;
   slot meanings in `mappings/mm6_girla.json` are girla's own acting (its 02 is a broad smile, not "cursed"), so the
   MM6 look wins over the MM7/MM8 consensus. MM6 families have no hyphen (`girla01.png`); the wrapper handles it and
   keeps its own `measurements_families.json` (shared cache plus girla, `measure-template`).
   Result (HD identity): one A and one B sheet, no repairs; grid clean, sampling 3.22, no clipping, B/A head ratio
   1.008; verify 23 pass, 27 check, 4 template, 2 mismatch (41 and 55 follow girla's own acting).
3. Doll (`girle_dolls.py`, adapted from the Kreegan `dolls.py`): donor row 39 (girla, type 1). Changes against the
   Kreegan builder: 1 px fit refinement at full resolution; every layer takes the donor layer's exact alpha with
   bare pixels filled from the nearest painted colour; the body is kept under the 2 px slack above/left of an arm
   layer's origin (else a 1 px gap shows at the elbow); the body keeps the donor origin (60, -47); no foot trim.
4. Bench (`bench_check.py`, the real workshop page of the local `output/pc_bench/site`): girle 99.91–99.92 % in all
   six hand poses, identical to the donor girla; 56 / 56 portraits load. `review/bench*.png`, `review/bench.json`.

## Open points

- Her stone (12) is lighter than MM6's dark metallic stone. Repair 12 with `girle_portraits.py repair girle 12 --families girla,girlb,girlc --frontal 12`
  if wanted.
## Installed (2026-12-17, user approval)

- `assets_dev/engine/icons_x2/`: frames `girle01..56.png`, doll layers `grle{bod,lhd,lhu,lho,rhb,rhd,rhu}.png` (from
  `doll/girle/layers/girle*.png`), guild picture `npc1587.png` (`review/npc1587.png`: the MM9 `npc_picture` recipe at
  a closer crop, like the MM6 close-ups npc1578-1586). All 0644.
- `character_data.txt` row **89**: row 39 (girla) with the new body, hands and face prefix `girle`, voice 38 (girla's),
  class 4, background `6backdol`, body 60 / -47, NPC picture 1587, race 0, world mm6. Party creation offers it like
  girla (available, human).
- Face atlas `faces_girle.oytex`: `tools/cook_ui_textures.py`, then `--profile android`, `--verify` (0 problems).
- In-game check (`review/ingame/`, tour `tour_doll.yml` with `doll` console steps): HUD portrait and the character
  screen unarmed, sword + shield, plate + helm + cloak + belt + boots + two-hander, leather + staff.
  Replay: `SDL_AUDIODRIVER=dummy tools/heavy.sh 6 ./tools/run_game.sh --isolated <name> --world mm6 --map oute3.odm
  --seconds 60 --set debug.console=true --set debug.menu_input_tour_path=<abs>/review/ingame/tour_doll.yml`.

## Doll edges and joins (2026-12-17, after install)

Checked on request: the arm joins and the outline. Both came from the donor girla's exact alpha, which carries its
2 px stair-stepped outline and a see-through ring at the elbow (the body's soft rim above the forearm, with nothing
under the forearm's soft top row). `finish_edges()` in `girle_dolls.py` now runs after the cut:

- Body made solid where every arm variant of a side starts, inside the native silhouette (156 px); arm rims that sit
  inside the body-plus-arm silhouette next to solid body made solid (`arm_px_made_solid_at_body`); the concave notch
  where the forearm's outline steps out from the upper arm's filled in the arm layer, inside its own frame
  (`arm_px_notch_filled`, 47 px), so a dark cloak behind her no longer shows through as a line.
- Colour: the body eased toward the forearm colour within 6 px of the join (`seam_blend`) and dark outliers in the
  contact zones replaced by the 9 px median (`despeckle`): the painted crease and dark fringe read as a seam line.
- Outline: each layer cut down to a smooth curve just inside its native outline (Gaussian 1.5 px on a 4x
  supersample, level 190); nothing added outside except the elbow notches. Within 3 px of a join the native alpha is
  kept, so smoothing cannot open a gap.
- Layers saved at the donor layers' exact sizes and origins (the bench centres a smaller upload, the game does not).

Results: see-through pixels at the joins (`check_joins.py`) 23/74/5/6 against girla's 29/149/10/62; fitting
bench 95.9-96.2 % match, 1890-2180 missing (the inset outline: equipment covers that band), 9 outside (41 in the empty
left-hand poses: the filled elbow notch). Images: `review/joins_magenta.png`, `review/elbow_dark.png`,
`review/outline_zoom.png`, `review/outline_before_after_hands.png`, `review/ingame/elbows_zoom.png`.

Not ours: with a two-hander the plate armour (94) is drawn between the upper arm and the forearm, and its own dark
outline shows across the elbow. Native girla shows it stronger (`review/ingame/plate_girla_vs_girle.png`).

## Repaired 03, 07, 10 (2026-12-17, user review)

The user found tired 03 and paralyzed 10 looking like her neutral 01: her heavy-lidded identity passed the per-slot
`verify` as "tired", and the stare lost its wide eyes. `delta_gate.py` now compares each slot's change from 01
with girla's (MediaPipe blendshapes; rises and eye opening count). It flagged 03 and 10, and 07 (insane) staring
only half as wide. Repairs with sharper meanings in `girle/mapping.json` (how far from 01 the lids go) and
families that show the look clearly: 03 pc04, pc02, pc06, 7pc08; 10 pc01, pc05, 7pc08, 7pc07; 07 pc06, pc02,
pc12, pc04 (`girle/repair_03`, `repair_07`, `repair_10`). After: their eye features pass the delta gate (only
"brows raised" remains, which reads 0 for her strong brows in every frame); verify 21 pass, 29 check, 4 template,
2 mismatch (41, 55 as before; 03, 07, 10 check on extras: wide eyes read as gaze up). Installed and the face atlas
cooked again (desktop and Android). Comparison: `review/repair_03_07_10.png`.

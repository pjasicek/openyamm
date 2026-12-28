# Hand-off of mm7_m438_astra

1. Read `README.md` (state) and the last section of `../opus_wave/lead_messages/mm7_m438.md`.
2. Is a round running? `ps -o pid,ppid,cmd -p <number in the newest astra_s<n>.pid>`. If yes, wait for it. If no, read `astra_last_message_s<n>.md`.
3. The lead reviews at STOP A and STOP B, writes the fault list into the lead message file and a brief `lead_briefs/S<n>.md`, and resumes the same session with `leadf_run.sh`.

## Claude round, STOP E (27 December): accepted by lead F, ready to install

`ready/` = finished package: near model, LOD1 to LOD3, four shadow levels, forearm with three far levels (`444fd3aa`, `dd840a85`). Pictures and gates: `review/claude/stopE/`. What is known and left: `README.md`, section STOP E, "Known". Fixes F76 to F85.
Next: the install by the lead, step by step in `ready/INSTALL.md`; no third review.
After a change of colour: `tune.json`, `tx_maps.py`, `far3.py`, `tx_export.py --ready`. After a change of points: from `shape3.py` on (order on top of `CLAUDE_FIXES.md`), then all gates.
Keep: as below, and `work/before_final2/`.

## Claude round, STOP C2 (27 December): reached, waits for lead F

`ready/` = painted near model (`16e46114`, `0620c029`). Pictures and gates: `review/claude/stopC2/`. Fixes F68 to F75 and the list "Still open": `CLAUDE_FIXES.md`. State and rebuild: `README.md`, section STOP C2.
Next: the lead's review and the three reviewers, repairs; only then far levels and shadows (`../opus_wave/REDUCTION_BATCH4.md`), then the install.
After a change of colour only: `tune.json`, `tx_maps.py`, `tx_export.py --ready`, `game.sh`, `boards.py`, `gamelum.py`. After a change of points: `softplaces.py` first, then the gates too.
Keep: `work/f2/`, `work/paint/`, `work/c/`, `references_repaint/`, `textures_claude/`, `work/before_final1/`, `work/before_claude/`, `work/astra/`. The private game copy is deleted; `scripts/private_game.sh` makes it again.

## Claude round, STOP C1 (26 December): accepted with eight corrections, done

Grey shape and motion are done for points 1 to 15 of `review/final/merged_1.md`. Pictures: `review/claude/stopC1/`; fixes F35 to F55 in `CLAUDE_FIXES.md`.
Next, after the lead's answer: `tx_freeze.py --again`, new UVs where the shape changed (head, flank, shin, stump, inner legs, club), bake, paint (points 16 to 20), game pictures, STOP C2, then the same three reviewers. No far levels before that.
The parts have changed: 'Flank' is new, 'Tendons' is gone, 'Skull' belongs to the body; the `tx_*` scripts and `look.py` must learn this first.
`work/before_final1/` is the reviewed version, keep it. `work/c/head_sdf.npy` (90 MB) is only a cache of `headform.py`.

## Claude round, STOP B (26 December): reviewed, not accepted

A Claude worker has taken over from Astra. Read `CLAUDE_FIXES.md`, then `README.md`, section "Claude round, STOP B". Pictures: `review/claude/stopB/`.
Next: the lead's review and the three reviewers, repairs, and only then the far levels and shadows (`../opus_wave/REDUCTION_BATCH4.md`), then the install.
Keep: `work/f2/` (frozen meshes, UVs, bakes), `work/paint/` (projections), `work/c/` (detailed meshes), `references_repaint/`, `textures_claude/`, `work/before_claude/` and `work/astra/` (read only).
The private game copy is deleted after every run; `scripts/private_game.sh` makes it again.
Open: see the list of remaining faults in `CLAUDE_FIXES.md`, section "Still open".

## S5 · STOP B3

Stopped for lead review. Read `review/stopB3/REPORT.md` and wait for the next brief.
The new body begins 17da1ce0 and the forearm 8fd59a2b. The original actor patch is unchanged.
The comparison covers 651 unchanged accessors and nine changed base colours. See `changes.txt`.
Both GLBs match `export/`, the cook inputs and source textures. No install or git writes.

- `native.jpg`, `head.jpg` and `skin.jpg` show the face and torso. The paired skin views are
  B2 on the left and B3 on the right. Face median 84.19, R−B 11.93, torso fine detail 3.538.
- `day.jpg`, `dungeon.jpg` and `game_faces.png` use the private game captures. Faces read better
  in both, but remain dark in the dungeon. `switch.jpg` shows the four graded levels.
- The accepted underarm, wounds, clothing, bones, release and held pose are frozen. The original
  shamble and nod allowances still apply. The gait, visibility, contact and look checks were repeated.
- The private game tree and temporary comparison copies were removed. The README documents the
  grade from the B2 inputs. Keep the S4 samples, all original sources and `work/film/lead/` intact.
  No new painting or Meshy.

## S4 archive · STOP B2

Stopped for lead review. Read `review/stopB2/REPORT.md` first. The ten points, including the late
shoulder note, are complete. No install or git writes. Wait for a new brief before proceeding.

- The candidate in `ready/` contains the body (9339ebc7), separate forearm (5cbc4904), proposed
  three-row patch (e81bb4cd) and `sha256.txt`. All three checksums and six frozen inputs passed.
  Keep the original forearm for Xeen. Only the proposed MM7 rows bind the new one.
- The five new Codex paintings, prompts and projected samples are in `work/s4/`. Keep the older
  raw samples used for local detail. Meshy spend is zero. Temporary copies of STOP B used for
  the paired renders have been removed. See `changes.txt` for their hashes.
- Geometry, UVs, rig, levels, shadows, living clips and release are frozen. Only the left thigh,
  calf and foot rotations change from Death frame 30 and throughout Dead. A first roll folded
  the crotch. The corrected pose passed both visibility tests across all levels.
- Check `skin.jpg` and `game_skin.jpg` for the repaint, `armpit_pair.jpg` and `armpit.jpg` for
  Attack 8–16 at 45°, and `settle.jpg`, `corpse.jpg` and `game_death.jpg` for the landing.
  All ten tours finished. The private game copy has been removed. Leave `work/film/lead/` alone.
- The raw bob gate still reports the accepted shamble and nod exceptions. Tier C wear remains
  faint in the dungeon. Full numbers and remaining faults are in the report.

## S3 archive · STOP B

The ten private tours finished and the private tree was removed. All three SHA-256 checks passed.
The 900-triangle far level cleared both visibility tests. The UV occupancy and gait exceptions
are documented. Review the remaining faults first in `review/stopB/REPORT.md` and wait for the next brief.
`ready/` contains the body, new forearm, three-row patch and sha256.txt. The current `export/`
files should match these two GLBs exactly. No install or git operation is part of this stop.
The other game rows still need the old Xeen forearm. Leave `work/film/lead/` alone.

Use `review/stopB/a3_shoulder.png` and `a3_Attack.png` for shoulder motion before the UV freeze.
The five native views, faces, fingers and wounds, tier and level boards, archive comparisons and
game tours are in the same folder. The raw gate traces there belong to the textured GLBs.
`a3/` contains the earlier clay traces. Meshy spend for S3 is zero.

Keep `work/frozen/`, the source and high meshes, bind arrays, five guides and paintovers, samples,
bakes, donor data and the local probe scripts. The README gives the rebuild order and wrapper.
Only a newly authorised geometry round should change the locked surface. The clay stages overwrite
the working exports. Re-running the game tours creates a temporary private tree with read-only
links to the game data. Remove only that exact tree after the run. The proposed contact frame
is 18 (0.600 s), the released arm leaves Sword's grip at 12 and first lands at 29 in Death.

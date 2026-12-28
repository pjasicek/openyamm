# Hand-off of mm6_mer1_astra

## Now: stopped at STOP E, waiting for the lead (27 December 2026)

1. Nothing runs, nothing is installed. `ready/`: body, club, `actors_rows.patch`, `sha256.txt`. Boards and gate results: `review/claude/stopE/` (`final_*.txt`, `new_gates.txt`, `far_gate.txt`, `see_through_LOD*.txt` are of the package; the others of `export/`, which `same.txt` proves equal).
2. Done: must points 1 to 4 of `review/final/merged_2.md`, 6, 7 and 9; far levels and shadows. Not solved: point 5 (F93). Not worked on: 8 and most of 10 to 20, see "Known" in `README.md`.
3. For the install: `actors_rows.patch` belongs to the package (`impact: 0.567`).
4. Changes: colour `tune2.json`, `compose2.py`, `far.sh`, pack; mesh or clips: the whole order in `README.md`.
5. The private game copy was deleted; `scripts/game.sh <run>` makes it again (without `NOCOOK=1`; `FROM=<folder>` for another package than `ready/`).

## Before: STOP C2 (27 December 2026)

1. Nothing runs. Boards, game pictures and gates: `review/claude/stopC2/` (`final_*.txt` are the gates on the GLB in `ready/`). `ready/` holds the near model, the club, the rows patch and `sha256.txt`. Nothing is installed.
2. Done since STOP C1: the six corrections of `review/final/lead_answer_C1.md` and points 15 to 18, `CLAUDE_FIXES.md` F75 to F88, trap T23. "Before" is `work/stopC1_state/`.
3. Small faults still open: cloth step of about 10 to 15 mm under the corpse's right armhole seen from above; dark jags at the lowest point of the armhole in Attack 17 to 23; black back faces at the inner hem in Death 16 to 20; collar standing open beside the corpse's neck; model darker than the sprite in the tomb; green skirt 1.36 and boot shaft 1.37 times the sprite by day; wool mottling a little stronger than on the sprite.
4. A change of colour: `scripts/tune2.json`, then `scripts/round.sh day tomb faces` (compose, pack, game), copy `work/near/` to `ready/`, new checksums, `scripts/same.py ready`. A change of the mesh: `gates_c2.sh`, then bake and paint again.
5. The private game copy was deleted; `scripts/game.sh <run>` makes it again (without `NOCOOK=1`).
6. Next, only after the lead's answer: far levels and shadow meshes.

## Before: STOP B (26 December 2026)

1. Read the section "Claude round" in `README.md`, then `CLAUDE_FIXES.md`, `../opus_wave/BATCH7_NOTES.md` (its lessons at the end too) and the last sections of `../opus_wave/lead_messages/mm6_mer1.md`.
2. Waiting for: the lead's review of STOP B, near model only. Pictures and numbers in `review/claude/stopB/`, comparison in `review/claude/compare_*.png`.
3. Next after the review: three fresh reviewers, repairs, then far levels and shadows at the very end, then the user. For the user: the shorter attack needs `impact: 0.567` instead of `.321` in the rows of Merchants A, B and C (`contact_frame: 4` in `sprite_attack_timing.yml` stays); the proposal is `ready/actors_rows.patch`. `actors.yml` is untouched, nothing is installed.
4. A change of colour: `scripts/tune2.json`, then `compose2.py`, `pack2.py`, look in the game. A change of the mesh: export, clips (their repairs depend on the mesh), all checks; the UVs in `work/uv2/` are frozen on this mesh, moving points is allowed, adding or removing triangles is not.
5. The private game copy `work/private_game` was deleted; `scripts/game.sh <run>` makes it again (without `NOCOOK=1`).
6. Do not touch: `work/approved.npz`, `work/astra_last/`, `work/before_claude/`, `work/stopA_state/`, `work/stopA2_state/`, `work/ready_astra/`, `work/film/lead/`. `work/frozen/` and `work/paint/` belong to the old mesh.

# Astra's hand-off (before the Claude round)

1. Read `README.md` (state) and the last section of `../opus_wave/lead_messages/mm6_mer1.md`.
2. Is a round running? `ps -o pid,ppid,cmd -p <number in the newest astra_s<n>.pid>`. If yes, wait for it. If no, read `astra_last_message_s<n>.md`.
3. The lead reviews at STOP A and STOP B, writes the fault list into the lead message file and a brief `lead_briefs/S<n>.md`, and resumes the same session with `leadf_run.sh`.

S6 stopped at STOP B3 on 26 December for lead review. All four private runs
passed. The temporary game copy was removed. Nothing was installed or staged.
All 2,121 body accessors are identical to B2. Motion tests were not repeated.
Use review/stopB3/report.md as the index, colour.md for paired readings,
proof.txt for the binary comparison, and glb.txt for the GLB check. The pair
and proposed rows are in work/ready_astra/ now. See README.md for checksums and build order.

Keep work/beforeB3/ intact. Its B2 source pair is the baseline and supplies
frozen texels in compose.py. The older B pair is in work/beforeB2/.
The LOD2 dark wedge is a two-sided preview of the back of a lip fold.
inspect_b2.py now respects single-sided surfaces on every panel of stored.jpg.
Compare mouth.jpg with game_lip.jpg. No vertex normal or UV change was needed.

Keep the unpainted pair in export/, work/approved.npz, work/ground.npy, the
six UVs in work/frozen/, work/paint/ and the lead's work/film/lead/ intact.
Merchant_A4_bind remains the neutral input. touchup.py adjusts only the upper
lids and both thumb webs at LOD0. Keep the hidden neckline correction from B.
The near head supplies all three far head textures. The same hairline covers
the crop and the scalp. package.py softens their shading normals at distance.
Retain outer_robe in bake.py and compose.py for both sides of the hem.
Earlier B2 checks follow. All filenames below refer to review/stopB2/.
See grey_before.jpg and grey.jpg for the mesh comparison, and far_before.jpg
and far.jpg for the paint comparison with recomputed normals. Use stored.jpg
for the actual exported normals.

The GLB, grip, gait and visibility checks ran on the B2 candidate. All 51 grip
samples match B. No holes in the shared check and no exposed sky in the
all-key sweep. See folds.jpg for the three inner hem depth changes in Death.
See reduction.md for verified file hashes and comparisons. LOD3 switch p99
remains 15.1% above installed. In forced close views the face is flat, the
fingers narrow and the tabs absent at LOD3. The left hand still reads darker
in the fixed front light. The crop edge is visible from the side.

The checks used 109 new game pictures and nine existing installed level
pictures. runs.tsv checks timestamps and LOD settings. The temporary game
copy was removed. No installation, git writes or Meshy credits.

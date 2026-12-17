# Rise of Baa grip audit, 2026-12-11

Grip lane, read-only on every lane's files. Every `rob_` model that holds a prop, installed or candidate, through one
gate on every clip at 48 fps, main and LOD0 meshes only. Close-up sheets of every fail are in `grip_audit/`.

**Result: 12 pass, 17 fail in the main-hand table, 3 fail in the off-hand table.** The worst are the gorgon's bow
(the riser runs through the hand, 1 cm above the back of it) and the brute goblin's flail (the handle lies across the
knuckles). The installed soldier's off hand has the spear or glaive shaft across the back of its open fingers in
AttackThrust and Attack. The other fails are a handle held in the wrong part of the hand, a loose fist, a thumb off
the grip, or fingers sinking into the grip.

## 1. Validating the gate (devil r5 must fail, r6 must pass)

L2 found that L7's `grip_sheet.py` reads 0 mm over the back of the hand on the broken devil r5. My earlier
`grip_gate_rob.py` (rise_of_baa/scripts) is no better: it cannot read the devil at all, because it needs `B_R_` joint
names and a separate prop GLB ("need at least one array to concatenate"). Its back test also skips handle points that
fall outside the hand-skin cells, the same hole as L7's tool. So neither was used. I wrote a new gate that adopts
L2's measures and works on any rig: `scripts/grip_audit_gate.py`.

L2's `rob_devil_claude/scripts/grip_gate_dv.py` with `work/grip_v2.json` (`grip_audit/validate/l2_gate_r5.txt`,
`l2_gate_r6.txt`):

| export | L2 verdict | axis to channel | handle above back of hand | skin into handle |
|---|---|---|---|---|
| r5, `rob_devil_claude/export/rob_devil_r5_installed.glb` | FAIL, every clip | 7.08 cm | +4.18 cm | 1.96 cm |
| r6, `rob_devil_claude/export/rob_devil.glb` | PASS, every clip | 0.39 cm | -1.60 cm | 0.23 cm |

New gate, calibration set (`grip_audit/validate/*.txt|json`, `grip_audit/work/calibrate.sh`):

| export | expected | new gate | axis offset cm | depth vs back cm | wrap i/m/r deg | thumb cm | sink cm |
|---|---|---|---|---|---|---|---|
| devil r5 (above, `Whip_Grip` geometry) | fail | FAIL channel, back, sink | 7.3 | +3.1 | 111/164/188 | 0.6 | 2.2 |
| devil r6 (installed) | pass | PASS | 0.1 | -3.7 | 118/137/129 | 0.2 | 0.5 |
| titan before its grip fix (`rob_titan_claude/work/grip/`) | fail | FAIL channel, back, thumb | 6.4 | +3.4 | 130/145/161 | 2.6-5.3 | 0.3 |
| titan installed | pass | PASS | 0.4 | -3.5 | 123/156/156 | 0.2 | 0.2 |
| plague zombie before its fix (`rob_zombie_claude/work/grip/`) | fail | FAIL thumb, ring wrap | 0.7 | -4.3 | 107/115/82 | 0.8 | 0.0 |
| plague zombie installed | pass | PASS | 0.2 | -3.6 | 136/169/116 | 0.1 | 0.2 |
| mm6_bar1 solved sword fist (playbook reference) | pass | PASS | 0.5 | -2.6 | 135/126/112 | 0.3 | 0.4 |

The gate separates all seven. r5 fails on the same three counts as in L2's gate.

## 2. Method and limits

`grip_audit_gate.py <body> --side R|L (--prop <glb> --node <attach node> | --handle-joints <regex>)`, per frame:

- **Hand frame.** Taken from the side's hand joint and finger chains, found by name on any rig (`Bip01 R`, `Bip02 R`,
  `B_R_`, `_R`, ...).
- **Palm channel.** L2's line: knuckle centroid - 1.2 cm toward the wrist + palm surface + handle radius + 2 mm, along
  the knuckle line. The palm surface is measured once in the bind pose; in a posed fist, the curled fingers would read
  as palm.
- **Axis offset.** From the channel to the handle's own axis (PCA of the prop surface within the palm width).
- **Depth vs back.** L2's back test on densely sampled skin and prop surfaces. It also covers handle points outside
  the hand's footprint, where L7's tool has its hole. A value above 0 means the handle is above the back of the hand.
- **Wrap and gap per finger.** Wrap is the angle the finger's joint chain turns round the handle axis. Gap is the
  finger skin's distance to the handle surface.
- **Thumb.** Its distance to the handle, or over the index, to the index and middle skin.
- **Sink.** How deep finger skin goes inside the handle's cylinder.

Fail limits: offset > 2 cm or angle > 40 deg; depth > 0; index to ring gap > 0.6 cm (little > 1.0); index to ring
wrap < 100 deg (the little finger's wrap is reported but not gated); thumb > 0.8 cm; sink > 0.8 cm.

Verdicts come from `scripts/grip_audit_table.py`. These frames are left out of the verdict and listed in the table:

- **Let go.** The handle is more than 10 cm from the channel, or not at the palm at all. In Death, Dead and Die clips,
  every frame from the first one where the handle leaves the 2 cm channel counts as let go.
- **Prop hidden.** The attach node is scaled to zero. The outlaw hides its daggers outside its attacks.

Every other frame is a held frame and must pass. One failing frame fails the row.

Limits of the method:

- **Rigs with odd hands.** The channel offset depends on the knuckle joints. On the crusader, the reading means the
  handle sits in the finger curl. On the troglodyte, it is unreliable: three fingers, no thumb bone, finger roots 4 cm
  from the wrist, and the palm surface rests on 2 bind vertices. Read those rows with the sheet.
- **Sink on non-round grips.** Sink assumes a round grip. On a flat bow riser, a few millimetres of it can be the
  shape rather than fingers in the wood.
- **Sheets.** They show the worst held frame, idle frame 0 and attack at mid-clip, from four views: front, back of the
  hand, distal (from the fingertips) and radial. They are headless viewer shots through
  `mm8_m424_claude/scripts/viewer_shots.mjs`, on viewers built by `scripts/grip_audit_viewer.py` (prop attached as
  the bindings attach it).

## 3. Main hand

Rows 4, 5 and 26 are off-hand rows, in section 4.

| # | family | prop | hand | status | worst clip @ frame (48 fps) | axis offset cm (angle) | depth vs back cm | wrap deg i/m/r/l (max gap cm) | thumb cm | held frames failing | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | rob_devil (Pit Fiend A/B, Pit Lord) | burning whip | R | installed | Standing 0.000 s @ 0 | 0.1 (0) | -3.7 | 118/137/129/8 (0.5) | 0.2 | 0/1138 in 0/18 clips | PASS (sink 0.5) |
| 2 | rob_soldier (Soldier of Baa) | spear | R | installed | Standing 0.000 s @ 0 | 1.2 (10) | -2.2 | 128/142/139/116 (0.1) | 0.1 | 0/650 in 0/12 clips | PASS (sink 0.8) |
| 3 | rob_soldier (Guard, Lieutenant) | glaive | R | installed | Standing 0.000 s @ 0 | 1.1 (11) | -2.4 | 128/142/139/114 (0.1) | 0.1 | 0/650 in 0/12 clips | PASS (sink 0.5) |
| 6 | rob_crusader | sword (mm6_kni_sword) | R | installed | Attack 0.000 s @ 0 | 3.8 (5) | -1.6 | 119/125/122/132 (0.3) | 1.1 | 543/543 in 8/8 clips; let go in Dead (49), Death (52) | FAIL: channel, thumb (sink 0.1) |
| 7 | rob_swordsman (Swordsman, Templar) | sword (mm7_m406_sword) | R | installed | Standing 0.000 s @ 0 | 0.3 (3) | -3.0 | 137/122/125/104 (0.1) | 0.0 | 517/517 in 10/10 clips | FAIL: sink (sink 0.9) |
| 8 | rob_troll | club (mm7_m461_club) | R | installed | Fidget 0.500 s @ 24 | 0.6 (10) | -4.6 | 118/179/-/133 (0.9) | 1.9 | 568/568 in 10/10 clips | FAIL: thumb, wrap_index (sink 0.5) |
| 9 | rob_wraith | dagger (mm7_m430_dagger) | R | installed | Attack 0.000 s @ 0 | 0.3 (6) | -2.6 | 108/164/167/127 (0.6) | 2.6 | 739/739 in 10/10 clips | FAIL: thumb (sink 0.0) |
| 10 | rob_titan | sword | R | installed | Attack 0.000 s @ 0 | 0.4 (12) | -3.5 | 123/156/156/54 (0.2) | 0.2 | 0/834 in 0/10 clips | PASS (sink 0.2) |
| 11 | rob_plague_zombie | pickaxe | R | installed | Attack 0.000 s @ 0 | 0.2 (18) | -3.6 | 135/169/116/105 (0.2) | 0.1 | 0/1154 in 0/12 clips | PASS (sink 0.2) |
| 12 | rob_plate_woman (Veteran, Zealot, Executioner) | sword (mm7_m230_sword) | R | installed | Attack 1.172 s @ 56 | 0.5 (7) | -4.0 | 117/128/110/95 (0.2) | 5.3 | 716/716 in 11/11 clips | FAIL: thumb (sink 0.1) |
| 13 | rob_gorgon | bow (mm7_m282_bow) | L | installed | Death 0.000 s @ 0 | 0.8 (3) | +1.0 | 91/81/76/62 (0.1) | 2.1 | 431/431 in 7/7 clips; let go in Dead (49), Death (53) | FAIL: back, sink, thumb, wrap_index, wrap_middle, wrap_ring (sink 2.1) |
| 14 | rob_fallen_angel | sword (mm7_m150_sword) | R | installed | Attack 1.214 s @ 58 | 1.9 (6) | -3.4 | 137/126/137/117 (0.9) | 1.0 | 581/581 in 7/7 clips | FAIL: thumb, wrap_index, wrap_middle, wrap_ring (sink 0.0) |
| 15 | rob_corrupted_angel | sword (mm7_m150_sword) | R | installed | Attack 1.214 s @ 58 | 1.9 (6) | -3.4 | 137/126/137/117 (0.9) | 1.0 | 581/581 in 7/7 clips | FAIL: thumb, wrap_index, wrap_middle, wrap_ring (sink 0.0) |
| 16 | rob_harpy | sword (mm7_m262_sword) | R | installed | Attack 0.000 s @ 0 | 1.0 (2) | -3.1 | 196/179/164/156 (0.1) | 0.1 | 0/317 in 0/5 clips | PASS (sink 0.5) |
| 17 | rob_skeleton | sword (mm7_m398_sword) | R | installed | Standing 0.000 s @ 0 | 0.5 (0) | -3.4 | 133/147/135/115 (0.2) | 0.2 | 0/591 in 0/11 clips | PASS (sink 0.2) |
| 18 | rob_zombie (Infected Dead, Putrid Walker) | forearm club (mm7_m438_forearm) | L | installed | Fidget 1.985 s @ 95 | 0.9 (9) | -2.2 | 83/97/76/67 (0.6) | 0.1 | 1154/1154 in 12/12 clips | FAIL: sink, wrap_index, wrap_middle, wrap_ring (sink 1.5) |
| 19 | rob_dwarf A (L7) | hammer | R | candidate | Attack 0.000 s @ 0 | 1.7 (10) | -3.7 | 111/132/120/91 (0.1) | 0.1 | 0/562 in 0/10 clips | PASS (sink 0.5) |
| 20 | rob_dwarf B (L7) | mace | R | candidate | Attack 0.000 s @ 0 | 1.7 (9) | -3.8 | 108/131/121/92 (0.1) | 0.1 | 0/562 in 0/10 clips | PASS (sink 0.5) |
| 21 | rob_dwarf C (L7) | axe (mm7_m190_axe) | R | candidate | Attack 0.000 s @ 0 | 1.7 (10) | -3.7 | 111/132/121/91 (0.1) | 0.1 | 0/562 in 0/10 clips | PASS (sink 0.5) |
| 22 | rob_outlaw | dagger, right | R | candidate | Attack2 0.497 s @ 24 | 0.3 (8) | -3.2 | 101/109/108/101 (0.7) | 1.2 | 9/78 in 3/3 clips; prop hidden (zero scale) in 528 frames of 12 clips | FAIL: thumb (sink 0.0) |
| 23 | rob_outlaw | dagger, left | L | candidate | Attack2 0.497 s @ 24 | 0.4 (8) | -3.1 | 100/108/106/99 (0.7) | 1.4 | 6/60 in 2/3 clips; prop hidden (zero scale) in 546 frames of 12 clips | FAIL: thumb (sink 0.0) |
| 24 | rob_troglodyte | spear | R | candidate | Standing 0.000 s @ 0 | 4.3 (1) | -4.8 | 138/167/156/- (0.9) | no thumb | 1067/1067 in 15/15 clips; let go in Death (68), Death2 (63), Dead (49) | FAIL: channel, sink, wrap_index, wrap_ring (sink 1.2) |
| 25 | rob_corrupted_elf (L7) | bow (mm7_m154_bow) | R | candidate | Death 0.955 s @ 46 | 0.7 (10) | -4.7 | 105/108/101/70 (0.4) | 0.1 | 162/615 in 6/8 clips | FAIL: sink (sink 1.4) |
| 27 | rob_druid (L7) | spear, left | L | candidate | Attack 0.000 s @ 0 | 1.3 (22) | -1.7 | 104/103/131/99 (0.3) | 0.3 | 0/577 in 0/10 clips; let go in Dead (49), Death (143) | PASS (sink 0.7) |
| 28 | rob_brute_goblin A/B | flail | R | candidate | Sprint 0.000 s @ 0 | 3.9 (4) | +0.1 | 64/120/157/61 (0.5) | 6.0 | 550/550 in 8/8 clips; let go in Dead (49), Death (107) | FAIL: back, channel, sink, thumb, wrap_index (sink 1.0) |
| 29 | rob_servant (L6) | staff (mm7_m274_staff) | L | candidate | Attack 0.000 s @ 0 | 2.2 (20) | -3.0 | 79/95/101/94 (0.3) | 0.2 | 420/420 in 7/7 clips; let go in Dead (49), Death (97) | FAIL: channel, wrap_index, wrap_middle (sink 0.1) |
| 30 | rob_devotee (L6) | staff (mm6_sor1_staff) | R | candidate | Attack 0.000 s @ 0 | 0.5 (5) | -2.8 | 122/149/124/38 (0.5) | 0.1 | 0/649 in 0/9 clips | PASS (sink 0.0) |
| 31 | rob_recruit (L6) | sword (mm7_m226_sword) | R | candidate | Attack 0.000 s @ 0 | 0.5 (3) | -2.3 | 158/164/132/140 (0.3) | 0.8 | 678/678 in 10/10 clips | FAIL: thumb (sink 0.4) |
| 32 | rob_crossbowman (L6) | bow (mm7_m154_bow) | R | candidate | Death 0.955 s @ 46 | 0.7 (9) | -4.4 | 108/112/106/75 (0.2) | 0.2 | 92/615 in 2/8 clips | FAIL: sink (sink 1.1) |

Columns:

- **Axis offset.** The largest over held frames.
- **Depth.** The highest handle point relative to the back-of-hand skin. Above 0 means above the back of the hand.
- **Wrap.** The smallest over held frames.
- **Max gap.** The largest finger gap.
- **Thumb.** The worst of its distance to the grip or to the index/middle.

The druid's left hand (row 27) holds its spear; its right hand is row 26.

## 4. Off hand (second hand near a two-handed shaft)

| # | family | prop | hand | status | worst clip @ frame (48 fps) | axis offset cm (angle) | depth vs back cm | wrap deg i/m/r/l (max gap cm) | thumb cm | held frames failing | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | rob_soldier (Soldier of Baa) | spear, off hand | L | installed-offhand | AttackThrust 0.333 s @ 16 | 10.0 (78) | +6.0 | 20/20/14/1 (8.2) | 4.1 | 43/43 in 3/3 clips; let go in Standing (83), Walking (49), Running (25), Fidget (97), Attack (27), Attack2 (32), Hit (44), Death (92), Walk2 (52), Jog (30), Dead (49), AttackThrust (27) | FAIL: back, channel, sink, thumb, wrap_index, wrap_little, wrap_middle, wrap_ring (sink 1.6) |
| 5 | rob_soldier (Guard, Lieutenant) | glaive, off hand | L | installed-offhand | AttackThrust 0.646 s @ 31 | 10.0 (89) | +5.8 | 2/5/3/1 (11.7) | 4.1 | 46/46 in 3/3 clips; let go in Standing (83), Walking (49), Running (25), Fidget (97), Attack (27), Attack2 (32), Hit (44), Death (92), Walk2 (52), Jog (30), Dead (49), AttackThrust (24) | FAIL: back, channel, sink, thumb, wrap_index, wrap_little, wrap_middle, wrap_ring (sink 2.2) |
| 26 | rob_druid (L7) | spear, right | R | candidate-offhand | Attack 1.066 s @ 51 | 5.8 (20) | +0.0 | 9/18/13/24 (5.4) | 1.6 | 20/43 in 1/1 clips; let go in Attack (25), Dead (49), Death (175), Fidget (119), Hit (25), Running (36), Standing (145), Walking (49), Walk2 (39), Jog (36), Sprint (28) | FAIL: back, channel, sink, thumb, wrap_index, wrap_little, wrap_middle, wrap_ring (sink 1.4) |

An off hand that stays away from the shaft is fine. These rows fail only where the hand comes within 10 cm of the shaft
without gripping it.

## 5. The fails, read from the sheets

Sheets: `rise_of_baa/grip_audit/<tag>_sheet.png` (single shots in `grip_audit/sheets/<tag>/`, viewers in
`grip_audit/viewers/<tag>/`).

**Severe: the handle is not in the fist (the devil r5 kind).**

- **rob_gorgon bow (L)**, `gorgon_sheet.png`. The riser runs through the hand on every held clip:
  - it rises 1.0 cm above the back-of-hand skin;
  - the fingers sink 2.1 cm into it and wrap only 62-91 deg;
  - the thumb is 2.1 cm off.

  Installed.
- **rob_brute_goblin flail**, `goblin_flail_sheet.png`. The handle lies across the knuckles and the backs of the
  fingers, 3.9 cm dorsal of the channel and level with the back-of-hand skin (+0.05 cm). The index wraps 64 deg and
  the thumb is 5-9 cm away. Every clip. Candidate.
- **rob_soldier spear and glaive, off hand (L)**, `soldier_spear_L_sheet.png`, `soldier_glaive_L_sheet.png`. The off
  hand never grips the shaft. In AttackThrust and Attack, the open hand meets the shaft with the shaft across the back
  of its fingers, 3.9-6.0 cm above the back of the hand. The right-hand grip passes. Installed.

**The handle is in the wrong part of the hand, or the fist is loose.**

- **rob_crusader sword**, `crusader_sheet.png`. The fingers are closed round the grip (wrap 119-132 deg, gaps up to
  0.3 cm), but the grip sits in the finger curl, 3.8 cm toward the knuckles from the palm channel. The thumb rests
  1.1 cm off the grip. The pose is static over all 8 clips. It reads as held; it is not a palm grip. Installed.
- **rob_fallen_angel and rob_corrupted_angel sword** (same rig and prop), `fallen_angel_sheet.png`,
  `corrupted_angel_sheet.png`. Loose fist: the fingers stand 0.7-0.9 cm off the grip on every frame, the grip sits
  1.9 cm off the palm toward the knuckle line, and the thumb is 1.0 cm off at Attack 1.21 s. The idle distal view shows daylight
  between the fingers and the handle. Installed.
- **rob_zombie forearm club (L)**, `zombie_ab_sheet.png`. The club is a severed forearm, 6.5 cm thick at the grip.
  The fingers wrap only 76-97 deg, sink 1.4-1.5 cm into it, and are spread over it in Attack. Installed.
- **rob_servant staff (L)**, `servant_sheet.png`. The staff is pinched in the fingers rather than the palm: 2.0 cm
  toward the fingertips from the channel, tilted 20 deg, index 79 deg and middle 95 deg. Candidate.
- **rob_troglodyte spear**, `troglodyte_sheet.png`. A three-fingered claw with no thumb bone holds the 5.4 cm shaft
  in the curl of its long fingers, a loose cage with the shaft clear of the palm. The fingers sink 1.2 cm into the
  shaft; in Backpedal the index and ring gaps open to 0.6-0.9 cm. The 4.3 cm channel offset is not trustworthy on
  this hand (section 2), so the sink and the sheet are the evidence. Candidate.
- **rob_druid off hand (R)**, `druid_R_sheet.png`. In Attack, the open right hand hangs over the shaft without
  gripping it, its palm channel 4.5-5.8 cm from the shaft axis. The left-hand grip passes (row 27). Candidate.

**Thumb off the grip (fingers fine).**

- **rob_plate_woman sword**, `plate_woman_sheet.png`. The thumb is 2.5-5.3 cm from both the grip and the fingers on
  every clip (5.3 cm at Attack 1.17 s). Installed.
- **rob_wraith dagger**, `wraith_sheet.png`. The thumb sticks out 2.6 cm from the grip and the fingers on every
  frame. Installed.
- **rob_troll club** (four-fingered hand), `troll_sheet.png`. The thumb is 0.9-1.9 cm off the bone in Attack,
  Fidget, Running, Run, Hit, Death and Dead; it is 0.5-0.6 cm off in Standing, Walking and Walk2, within the limit.
  The index is lifted 0.9 cm off the bone on every clip. Installed.
- **rob_outlaw daggers R and L**, `outlaw_R_sheet.png`, `outlaw_L_sheet.png`. The daggers exist only in the attack
  clips; the attach nodes are scaled to zero on 528 and 546 of 606 frames. Where they show, the fist is closed, but
  the thumb stands 1.2 cm (R) and 1.4 cm (L) off in Attack2 (9 and 6 frames). Candidate.
- **rob_recruit sword**, `recruit_sheet.png`. A good fist (wraps 132-164 deg); the thumb is 0.83 cm against the
  0.8 cm limit. Marginal: it looks right on the sheet. Candidate.

**Fingers sink into the grip (grip placement right).**

- **rob_swordsman sword**, `swordsman_sheet.png`. The handle is in the palm, the fist closed, the thumb over it. The
  fingertips sink 0.9 cm into the grip (limit 0.8) on every frame. Cosmetic. Installed.
- **rob_corrupted_elf bow**, `elf_sheet.png`. The grip is right in idle and attack. The fingers sink 0.8-0.9 cm into
  the riser in a few frames of Standing (22), Fidget (5), Running (6) and Attack (4). In Death (76 frames) and Dead
  (49), the hand keeps the bow while the fingers close into it, up to 1.4 cm at Death 0.955 s. Candidate.
- **rob_crossbowman bow** (same bow), `crossbowman_sheet.png`. Only Death and Dead fail: the fingers sink 0.9-1.1 cm.
  Candidate.

## 6. Models that hold nothing (not audited)

- rob_winged_priest: its staff was removed; the hand is open and has no finger bones.
- rob_magog: a flame on the palm.
- rob_archpriest: no prop.
- the prophet (L6): a halo only.
- rob_monk, rob_crimson_lord, rob_djinn, rob_storm_elemental and rob_earth_elemental: palm sockets for effects only.

## 7. Files and re-running

All paths below are under `level_generation/creatures/rise_of_baa/`.

- **Gate:** `scripts/grip_audit_gate.py` (exit 0 PASS, 1 FAIL, 2 no finger chains).
- **Table:** `scripts/grip_audit_table.py` (`--offhand` for section 4).
- **Viewer:** `scripts/grip_audit_viewer.py <tag>`.
- **Sheet:** `scripts/grip_audit_shots.py <tag>` (needs the review server on 127.0.0.1:8912).
- **Rows:** `grip_audit/audit_list.tsv`, with tag, status, family, prop, side, body, prop GLB or `handle:<regex>`,
  and attach node. Candidates point at the lanes' current `export/` and `base/` files.
- **One row:** `bash grip_audit/work/run_one.sh <tag>`.
- **All rows:** `grip_audit/work/run_all.sh`.
- **Tables:** `grip_audit/table.md` and `table_offhand.md`.
- **Sheets for the fails:** `grip_audit/work/sheets_fails.sh`.
- **Results:** per-row reports in `grip_audit/runs/<tag>.json` and `<tag>.txt`, with every frame's numbers.
- **File stamps:** `grip_audit/work/file_stamps.tsv` (sha256 and mtime of every audited file). No audited file
  changed after its run.
- **Check after a lane's fix:** run `run_one.sh <tag>`, then `grip_audit_table.py`. A row passes only when it shows
  0 held frames failing.

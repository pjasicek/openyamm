# kr_yeti_claude: the Yeti (Kore lane C, line C-06)

Kore's own copy of MM9's Bigfoot (`mm9_bigfoot.glb`, "MM9 Bigfoot C") with the palette's yeti skins. Rows 12330 to
12332 (Yeti Yearling, Yeti, Silverback Yeti; 70 x 250; A x 0.85, C x 1.15). No credits.

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm9/models/mm9_bigfoot.glb`, sha256 `220d20852544cdc6`, 24,675,856 bytes, modified 2026-11-07T20:52:07, copied 2026-12-05T13:30:38. Rework ledger: not on the list.

Clips: Standing 2.2 s, Walking 0.9 s, Running 0.7 s, Fidget 4.8667 s, Fidget2 2.5 s, Taunt 1.2 s, AttackMelee 0.9667 s, AttackMelee2 1.0333 s, AttackRanged 1.0333 s, Hit 1 s, Hit2 1 s, Death 1.8 s, Death2 1.1 s, WalkFidget 1.8 s, Backpedal 1.1 s, BackpedalRun 0.8 s, JumpingDown 1.3333 s, LyingDown 2 s, Dead 1 s.
Skins: bf_a, bf_b, bf_c. Nodes: 74 (`source/source_version.json`).
<!-- source:end -->

## Build and checks (2026-12-05)

`scripts/build.sh` (re-runnable, no credits): copy, `kr_shared/reskin.py` from MM9's white tier `bf_c` (its dark
chest, channel 1, and face stay), fur on channels 0 and 3 with its 50x paint spread compressed (`--contrast fur=0.4`,
as MM9's own white tier does), skin on channel 2: `kr_yeti_a/_b/_c` (cream, darker cream, grey Silverback over black
skin), winding 0, binding from "MM9 Bigfoot C" x 1.0 with all 19 clips (sizes A x 0.85, C x 1.15 from the rows).
Installed; validation 0 refused. Floor audit: ok. Detached parts: 0. Viewer: 3 skins, 19 clips, no console error;
shots read. Left: the in-game sheet (the Rind, wave 1).

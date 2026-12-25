# Fourth batch (lead D), started 2026-12-24

Characters: `mm6_dwa1`, `mm7_m174`, `mm6_mfp`, `mm6_bar1`, `mm6_natm`. Binding for their workers.

- **All rules of [BATCH3_NOTES.md](BATCH3_NOTES.md) apply to you too** (weapon goes AT the victim, raw bitmaps first, head turn before the UV freeze, light far levels and shadows at once, disk, regression cases), and with it `BRIEF.md`,
  `ASTRA_TIPS.md` and `BATCH2_NOTES.md`. Only its character list and its "leave alone" list are not yours.
- **Leave alone:** every character of leads A, B and C (tables in `HANDOFF.md`), `attack_review/` and the viewer. Copying a script out of a finished project into yours is fine.
- Order of authority: what the user said, then the raw bitmaps (`<model>_opus/review/lead_native/`, `<model>/native/`), then the lead's task (`lead_messages/<model>.md`), then masters and brief.
- **Weapons and props that Xeen rows also carry** (`mm6_dwa1_axe.glb`, `mm6_bar1_sword.glb`) are not changed. A better one is a new file, `<name>_opus.glb`, for this character only.
- Four leads share `heavy3.sh` and `on_server.sh`. Use the server first. Install only after your lead's word.
- **Knees over planted feet (lead A, 24 December, seen by the user):** when you add your own hip or trunk keys, the knees keep the donor's direction and swing sideways while the feet stand still. In attack, hit and every clip with planted feet, measure
  the knee's direction against the foot's on every frame, and look at it from the front. `mm8_m656_opus/scripts/plant.py` has an optional `knee=` for it (copy it, do not edit it there).
- **Never run a script that lies in another project,** not even with `--help`: most ignore options and write into their own folder (on 24 December that overwrote the "before" pictures of `mm8_m472_opus`). Read it, copy it into yours, change the paths, then run it.
- **Falls (lead D, two of two workers):** no jump in the death. Feet stay planted while the hips sink; no frame in which feet, knees and hips are all in the air. At the end everything rests: hands, toes, weapon, hair and beard on the floor, not above and not below it.
- **Nothing of lead D's five characters goes into `assets_dev` until the user says so** (user, 24 December), not even for a test. This overrides "install after your lead's word": the lead cannot give that word alone. Candidates are shown in the game through an isolated copy or overlay outside `assets_dev`; finished ones wait in the project folder, ready to install.
- **The bench server works again (24 December, 15:35):** its disk was full from about 13:00 to 15:35; the cause (the desktop's file indexer) is off and 167 GB are free. Use `on_server.sh` first again. Files written through it in that time: check that they are complete.

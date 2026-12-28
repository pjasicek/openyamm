# mm8_m476 (MM8 troll warrior, skull club): handoff at the pause of 28 December 2026

The user paused the work through lead I. It is a pause, not a rejection. The task stays as written in
`../opus_wave/lead_messages/mm8_m476.md`; round 1 is PREPARATION only (no head, trunk or arms yet).

## State

Only reading was done. **Nothing has been built, measured, painted or auditioned.** No job was started, so none is running.
On disk: only the lead's inputs, `review/lead_native/`, `review/lead_old/`, `review/ingame/before*`, and this file.
I did not change them. There is no `README.md`, `scripts/` or `work/` yet.

## Read so far

- Fully: `LEADI_NOTES.md`, the task, `waves/RULES.md`, `BRIEF.md`, `ASTRA_TIPS.md`, the brief `D08_mm8_m476.md`, `ASTRA_FIXES.md`,
  `BATCH2_NOTES.md` to `BATCH7_NOTES.md`, `CLAUDE_TOUCHUP.md`, `motion_trace/README.md`, `HEAD_BOB.md`, `REVIEW_PANEL.md`,
  `PAINT_OVER_TEXTURING.md`, `ANIM_LIBRARY.md`, `DONORS.md`, `ALL_dark_paint.md`, `CLAUDE_HD_MASTER_REFERENCES.md`.
- In part: `lead_messages/mm8_m440.md` (first 22 of 30 KB), `mm8_m440_astra/CLAUDE_FIXES.md` (headings only).
- Not yet: `donors/lomm/TROLL.yml` and `ORC.yml`, the older `mm8_m476_*_claude/README.md`, the old masters, `actors.yml` rows
  (Xeen rows that use the body), the installed GLB, `lead_old` films, `ingame` pictures.
- Sprites opened: `stand.png`, `attack.png`, `attack_side.png`, `head.png`. Not opened: `attack_quarter`, `walk_front`, `walk_side`,
  `hit`, `fidget`, `death`, `death_side`, `tiers`.

## Seen on the sprites (by eye, not measured)

- They agree with the task on: two small white upright horns, black swept-back mane, orange ear inside, grin, grey upper arm to
  olive forearm, open sides of the cuirass, studded bands, steel only on the front of the boots, club in the left hand.
- Stand from the side: head carried in front of the chest, knees bent, seat behind the heels.
- Cuirass: the front ends in a rounded lobe under each armhole; the side opening runs from there to the belt.
- Attack frames a to h: a stand; b and c club hangs down behind the left shoulder, hand above head height, right arm out in front;
  d club over the head, already stepping; e and f deep lunge, trunk well forward, right arm swung back, club low in front;
  g and h upright again, club rising in front.
- In e and f the club lies across the body at knee height, seen from the front. The task asks for the victim straight ahead at chest to
  belly height at the hit, and the task wins: take the wind-up and the lunge from the sprite, not the end direction.
- The skull sits across the end of the shaft, teeth outward; one horn curls up, the other down and back; pale wrappings at grip and neck.

## Donor ideas (none auditioned)

- Attack: `lomm/TROLL` Hattack1. The index says it strikes with the left hand, so it needs no mirror; it is a claw swing, so the club
  direction must be set by us. Beside it `lomm/ORC` WAttack1 or WAttack3 mirrored, and one MM9 blow still to be chosen.
- Other clips: the index names TROLL stand, wince1, wince2 and taunt for this model; its walk and deaths need floor work and its run is
  a series of leaps. ORC has a rolling walk, a strong run, two staggers and two deaths.
- Donor clip names belong in `work/` in tracked projects; this file names them only for the pickup. Move them to
  `work/donors.md` when `work/` exists.

## Next step

1. Open the sprites and read the files listed as not opened or not read above.
2. Limb table from `review/lead_native/raw/m476sa0_*.png` to `m476sa4_*.png` (256 x 256 cut-outs): 16 to 20 widths, front and side, and the
   heights of elbow, wrist, fingertips, knee and ankle. Script in `scripts/`, result in `README.md`.
3. New masters (Codex through `../claude_shared/codex_slot.sh`), donor auditions on a stand-in body, rig plan, club, boots, cuirass
   parts, material briefs. Then report and wait for the findings of the troll peasant `mm8_m480`.

First command, the donor facts (no heavy job):
`cat /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/anim_library/donors/lomm/TROLL.yml`

Heavy jobs: `opus_wave/wave_heavy.sh i <cap GB> <command>`; films of a GLB: `opus_wave/leadi_film.sh <model> <body.glb> <out dir> <clips|all> [held.glb node]`.

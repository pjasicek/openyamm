# Rules for the leads G, H, I and J (planned 2026-12-26): Claude workers

The user, 26 December: four waves for four Opus orchestrators, five monsters each. G and H start at 14:00, I and J when G and H have both finished.

| Lead | Starts | Characters | Common theme |
|---|---|---|---|
| G | 26 Dec, 14:00 | `mm7_m398`, `mm6_ske`, `mm8_m628`, `mm7_m270`, `mm8_m468` | skeletons, lich, vampire monster |
| H | 26 Dec, 14:00 | `mm8_ratman`, `mm8_m604`, `mm7_m254`, `mm8_m612`, `mm8_m520` | five different bodies |
| I | after G and H | `mm8_m540`, `mm6_ogr`, `mm8_m436`, `mm8_m480` (also MM7 `mm7_m461`), `mm8_m476` | ogres and trolls |
| J | after G and H | `mm6_min1`, `mm7_m286`, `mm8_m484`, `mm8_m488`, `mm8_m576` | minotaurs and the triton |

These twenty are claimed: no other lead starts them. Leads E and F (`mm6_natf`, `mm8_m632`, `mm7_m214`, `mm7_7m452`, `mm7_m302`; `mm6_mer1`, `mm7_m470`, `mm7_m430`, `mm7_m438`, `mm8_m440`) may still be at work: leave theirs alone.
How the waves are started: [README.md](README.md). `opus_wave/BATCH8_NOTES.md` belongs to lead E and is not about you.

**The user wants quality above speed ("I really want quality").** Every character passes a panel of three reviewers after STOP B and is reduced only when the panel is satisfied: [REVIEW_PANEL.md](../REVIEW_PANEL.md). Take the time it needs. Leads E and F work by `FINAL_REVIEW.md`, a sister of that page; for you REVIEW_PANEL.md counts.

## What applies

1. Workers are **Claude subagents**, one per character, resumed for every round. No Astra workers. Codex paints pictures, through `claude_shared/codex_slot.sh`, and Astra is one of the three reviewers. Project folder: `<model>_opus/` (`<P>`).
2. `BRIEF.md`, `ASTRA_TIPS.md`, `BATCH2_NOTES.md`, `BATCH3_NOTES.md`, `BATCH4_NOTES.md`, `REDUCTION_BRIEF.md` and `REDUCTION_BATCH4.md` (for the reduction at the end), and of `BATCH5_NOTES.md` and `BATCH6_NOTES.md` everything about quality, clips, gates and stops except the Astra lines, the character lists and the wrapper names.
   Where they disagree, the later one wins, then this file.
3. **Paint:** [PAINT_OVER_TEXTURING.md](../../PAINT_OVER_TEXTURING.md), all of it: one view of one part per picture, 28 pictures or more for a full figure, a written material brief per set, projected onto frozen UVs. Meshy only as a fallback, at most 60 credits per character.
4. **Attacks:** [CLAUDE_TOUCHUP.md](../CLAUDE_TOUCHUP.md), section "Animation: attacks first". The approved example is `mm8_m456_opus/review/attack2/`.
5. If lead F or E has written `<model>_astra/CLAUDE_FIXES.md` or `ASTRA_FIXES.md` by the time you start, read the rules in it: they are the newest faults.

## What is different about these bodies

- **The user has already decided things about most of them** (speed of an attack, direction of a blow, proportions). Before writing a task, the lead reads the character's brief and searches every project folder of that model: `grep -niE "user" <model>*/README.md`. What the user said goes into the task word for word and binds the worker.
- **Do not force a human body on them.** MPFB is a start for skin, hands, face and joints where the sprite is close to a human; else sculpt from the sprite. Skeletons, the golem and the ratman are not MPFB bodies. Compare neck, chest, belly, back and legs with the raw sprite from the side at equal height before STOP A.
- **All of them "look good today".** The bar is therefore high: write in the task at least three things that must get visibly better than the installed model. A candidate that is only different is not finished. If a worker cannot beat the installed model on a point, that part is kept and named.
- **Keep the installed clips where they win.** They were fitted to these bodies and partly accepted by the user. New clips: at least two donors tried on the own body, donor order as in `ANIM_LIBRARY.md`.
- **Families stay different characters.** Three skeletons, three ogres, two trolls, four minotaurs: share scripts, rig ideas and donors, never the finished mesh, face or paint. In the line-up each must be recognisable from its own sprite.
- **First of a family goes first.** Bring one skeleton, ogre, troll or minotaur to STOP A before the others of its family model their bodies, and pass on what the review found.
- Gait limits are made for healthy people: a limp, a shamble or a heavy roll may exceed sway or bob if the report says why. Sliding feet and jitter may not.

## Machine

- **Heavy jobs only through `opus_wave/wave_heavy.sh <lead g|h|i|j> <cap GB> <command...>`** (Blender 6, bake 8 to 12, game 6): three at once per lead, bench server first, then this PC. `LOCAL=1` in front keeps a job here (the game, GPU work, anything over 30 minutes). Scripts copied from other projects call other wrappers: change those calls.
- **Disk: 78 GB were free on 26 December at 10:00, 98 % full.** A project may hold at most 2.5 GB when it is finished. One reused film folder, no old rounds of GLB, npz or blend files, private game copies deleted after use. The lead checks `df -h /home` at every stop. **Below 25 GB free: start no new heavy stage, clean up the own projects first.** Delete only what this batch made, by literal absolute path, after looking at it.
- Up to four leads share the server, `heavy3.sh` and the Codex slots. Waiting is normal. No C++ builds. No shared file is written back from an old copy.
- `opus_wave/viewer/viewer.js` already knows the sets `leadg`, `leadh`, `leadi`, `leadj`. Copy `viewer/build_leadf.py` to `viewer/build_lead<x>.py` for your data. `SET=lead<x> compare_viewer.sh <model>` works with `_opus` projects.

## Stops and the end

- STOP A and STOP B as in `BRIEF.md`. The lead opens every picture at full size, films every clip, compares with accepted Claude models, and sends numbered fault lists into `lead_messages/<model>.md`.
- At STOP A the lead is strict about attacks: weapon path, edge, wind-up, cloth, by the questions in REVIEW_PANEL.md, section 2. A fault found there costs far less than after the paint.
- LOD1 to LOD3 are built last, once, from the finished LOD0. At STOP B a quick preview is enough; put no effort into it.
- Limb thickness and headshots are measured against the sprite at STOP A already (REVIEW_PANEL.md, point D).
- **After STOP B: review panel, fixes, recheck, reduction**, in the order of REVIEW_PANEL.md. Reviewers use `wave_heavy.sh` with your letter; write that into their TASK.md. Their films count towards the disk limit: keep the pictures named in findings, delete the rest when the round is closed.
- **Nothing goes into `assets_dev` or `assets_source`, not even for a test, and nothing is committed until the user says so.** This overrides the permission to install in the character briefs. Finished candidates wait in `<P>/ready/` with `actors_rows.patch`, checksums and `INSTALL.md`.
- **Do not stop to ask the user** while characters are open: nobody may be at the PC, and the next pair waits for you. Design questions go to a decider agent. A question only the user can answer (money, deleting, git) goes on the list for the end and the work continues around it.
- **Finished** means: for all five: panel satisfied (or three rounds over, with the open point written down), triangles reduced and checked, final candidate in `ready/` and shown in the viewer, or blocked by something only the user can solve, with the reason written down. Then, as the very last step, write `waves/state/done_<x>.md`: one line per character (accepted or blocked, open flaws, verdicts of the panel, triangles per level, path of the comparison picture). **This file starts the next pair, so never write it early and never write another lead's.** After that no heavy jobs until the user answers.
- `HANDOFF.md` (own table), project `README.md` and `HANDOFF.md` current after every step, so that a cold session can continue. State in `astra_prompts/README.md` on every change, then `build_ledger.py`.

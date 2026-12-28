# Lead J: paused by the user on 28 December 2026, 14:22. How to go on

The user: "stop on a checkpoint, make a handoff to continue." Nothing of lead J runs any more, nothing is installed, nothing is committed. Go on only when the user says so.

## State

| Step of `waves/lead_j.md` | |
|---|---|
| 1 claim, table in `HANDOFF.md` | done |
| 2 sprites enlarged and looked at, masters and installed films looked at, user's words collected | done for all five |
| 2 "before" pictures in the game | done for m488, min1, m286, m484; **missing for the triton, see below** |
| 2 tasks `lead_messages/<model>.md`, common notes `LEADJ_NOTES.md` | written |
| 3 workers | started 14:21, paused one or two minutes later: they were still reading. Their own state: `<P>/HANDOFF.md` |
| 4 to 7 and the end | nothing yet; no body, no paint, no `done_j.md` |

## To go on (new or resumed session of the lead)

1. Read `waves/lead_j.md`, `waves/RULES.md`, `REVIEW_PANEL.md`, `LEADJ_NOTES.md`, the five tasks and this page. Look at `<P>/review/lead_native/*.png` yourself before the first review: the tasks are built on them.
2. `df -h /home` (83 GB free at the pause; below 25 GB no heavy stage). Tell lead I ("Lead I creatures") nothing; its characters are not ours.
3. The triton's missing pictures, one after the other, from `opus_wave/`:
   `LOCAL=1 ./wave_heavy.sh j 6 python3 ../astra_prompts/lead_ingame.py ../mm8_m576_opus before --world mm8 --ids 133,134,135 --size 1.2`
   and the same with `before_fight` instead of `before` and `--fight` at the end.
4. Workers. In the **same session of the lead**: SendMessage to the ids in `waves/state/leadj_agents.txt`: "Go on from your HANDOFF.md, task and stop unchanged."
   In a **new session** the old ids cannot be woken: start five new ones (Agent tool, `general-purpose`, `model: opus`, `effort: high`, in the background) with the prompt below, and write the new ids into the same file.
5. Order: `mm8_m488` and `mm8_m576` go to STOP A. `mm6_min1`, `mm7_m286`, `mm8_m484` first go to STOP 0 (limb table, axe and hard parts in grey, rig plan, attack audition) and model their bodies only after the lead's review of m488 at STOP A; put its lessons into `LEADJ_NOTES.md`, "Found on the way".

**Prompt for a worker** (fill in model, brief and stop):
> You are the only worker of one character: `<model>`, in the creature rebuild of /home/pjasicek/github/OpenYAMM. Your lead is lead J; you will be resumed for every round until the finished reduction. Paths are in level_generation/creatures/; your project is `<model>_opus/`.
> Read fully: `opus_wave/LEADJ_NOTES.md` (binding, with its reading list), your task `opus_wave/lead_messages/<model>.md`, your brief `astra_prompts/<brief>`, and `<model>_opus/HANDOFF.md` if it exists. Look at every sheet in `review/lead_native/` at full size and at the installed model's films in `review/lead_old/`.
> Work to <STOP A as in LEADJ_NOTES.md | STOP 0 as at the top of your task>. Nothing into `assets_dev` or `assets_source`, no git writes, no other project, no shared file, no further agents, no deletes except your own files by literal absolute path; heavy jobs only through `opus_wave/wave_heavy.sh j <cap GB>`; no C++ builds; Blender output never to /tmp. README.md and HANDOFF.md after every step. End your turn at the stop: at most 30 lines, own worst points first, absolute picture paths.

Briefs: `mm8/D04_mm8_m488.md`, `mm8/D12_mm8_m576.md`, `mm6/D05_mm6_min1.md`, `mm7/D08_mm7_m286.md`, `mm8/D09_mm8_m484.md`.

## Findings worth keeping

- `mm6_min1`: the sprite shows **human legs, shoes and gold lattice greaves**. Brief and masters give him hooves: wrong. The task says so.
- `mm8_m488`: the installed attack hits with the left arm, the sprite with a straight right punch.
- `mm8_m484`: the table in `lead_j.md` says "two-handed axe", but the user chose the **one-handed** attack and had the two-handed one dropped. The accepted kind, direction and length stay.
- `mm8_m576`: the user accepted the forward lunge; the overhead stab of the sprite is not wanted.
- All five installed attacks: hardly any movement in the legs; standstill before or after the blow in m286, m484 and m576.
- `mm8_m484` also stands in Xeen and is a co-op player body: names and nodes stay.

## Where each worker stopped (details in `<P>/HANDOFF.md`)

| Character | Reached | Next step |
|---|---|---|
| `mm8_m488` | Reading done but for some donor notes and the regression case; sheets looked at. No script, nothing measured | Measure `raw/m488sa0_a.png` and `m488sa2_a.png` at 2.11 m standing height, `scripts/joints.py`, limb table; then body from an MPFB trunk with own neck, head, legs |
| `mm6_min1` | Reading, all sheets, installed skeleton and axe frame measured, sprite height 266 px = 1.85 m; `scripts/grid.py`, `info.py`, `work/donors.md` | Read the limb table off the four grids in `work/tmp/`, axe, audition with sprite-sized horns on the proxy |
| `mm7_m286` | Reading, sheets, first landmarks by eye (217 px high, horns .147 above the skull, shoulders .355, axe about .63); `scripts/grid.py`, `work/donors.md` | Script the measuring, finish the limb table, axe and bracers, rig plan, audition |
| `mm8_m484` | Reading, sheets, landmarks by eye, axe about 1.10 x .52 m (installed 1.25 x .553) | Limb table by script, the size question below, attack study, hard parts in grey |
| `mm8_m576` | Reading, sheets, limb widths and stance measured (8.98 mm a pixel, 1.698 m to the crest tip: today's scales stay); 16 helper scripts copied from `mm8_m612_opus`, not run | Look at the masters and the unread guides, `scripts/macro.json`, `scripts/dump_body.sh`, fit the body to the widths |

## Open for the lead

- **Size of the guard (`mm8_m484`).** With the sprite's tall horns and the fixed scale the horn tips stand at 1.783 m, so his body becomes clearly smaller than the installed one, whose horns are short. The worker proposes to follow the sprite and measures the installed stand first. Not decided; the same question may come for `mm7_m286` and `mm6_min1`.

- **Reviewers.** The written rule for J is two Opus and one Astra (`review_astra.sh`). For G and H the user changed that to three Astra xhigh. For J the user has said nothing: keep the written rule unless they do.
- Still to write: `viewer/build_leadj.py` (copy of `build_leadh.py`), a freeze script for the panel (copy of `leadg_freeze.py`, with `leadj_tasks/`).
- `waves/state/done_j.md` is written last of all, after all five are finished. It does not exist and must not be written now.

Own scripts: `leadj_sheets.py` (sprite sheets), `leadj_film.sh`, `leadj_stills.sh`, `leadj_old.sh` (films of the installed models), `leadj_before.sh` (game pictures).

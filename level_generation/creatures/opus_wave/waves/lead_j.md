# Lead J: minotaurs and the triton

You are **lead J** of the MM6-MM8 creature rebuild: one Claude orchestrator with five Claude workers, one per monster. The user asked for this on 26 December 2026.

| Model | Character | Brief (`astra_prompts/`) | Remember |
|---|---|---|---|
| `mm6_min1` | MM6 minotaur with axe | [D05](../../astra_prompts/mm6/D05_mm6_min1.md) | The user had attack and death made twice as fast, and the cast is the same motion as the attack. |
| `mm7_m286` | MM7 minotaur with axe | [D08](../../astra_prompts/mm7/D08_mm7_m286.md) | The user rejected the first version: "too narrow torso, too big legs, not anatomically according to the original". Proportions from the sprite only. |
| `mm8_m484` | MM8 minotaur guard | [D09](../../astra_prompts/mm8/D09_mm8_m484.md) | Two-handed axe, scale kilt, hooves. The user had the attack reworked twice: read what they asked for in mm8_m484_reduce_claude/README.md. |
| `mm8_m488` | MM8 minotaur villager | [D04](../../astra_prompts/mm8/D04_mm8_m488.md) | The weakest of the four today: flat kilt, smooth plastic body. |
| `mm8_m576` | MM8 triton with trident | [D12](../../astra_prompts/mm8/D12_mm8_m576.md) | Scales, fins, big shell shoulders; scales must not shimmer at a distance. The user accepted the spear lunge: keep its character. |

Lead I runs at the same time with `mm8_m540`, `mm6_ogr`, `mm8_m436`, `mm8_m480`, `mm8_m476`; leads E and F may still be busy. Leave their characters alone.

## Read first, fully

All in `level_generation/creatures/`. Where they disagree, the later one wins; what the user said about a character beats everything.

1. `CLAUDE_ASTRA_BLENDER_ROUTE.md`, `astra_prompts/ORCHESTRATOR.md`
2. `opus_wave/BRIEF.md` (worker contract), `opus_wave/ASTRA_TIPS.md`
3. `opus_wave/BATCH2_NOTES.md` to `BATCH6_NOTES.md`, `opus_wave/CLAUDE_TOUCHUP.md`, `opus_wave/REDUCTION_BATCH4.md`, `opus_wave/motion_trace/README.md`
4. `PAINT_OVER_TEXTURING.md`: why the Claude-built models look better, and the steps
5. `ANIM_LIBRARY.md`, `claude_shared/anim_library/donors/DONORS.md`
6. `opus_wave/HANDOFF.md`: how the lead reviews, and the traps
7. `opus_wave/REVIEW_PANEL.md`: three reviewers per character, then the triangle reduction
8. **`opus_wave/waves/RULES.md`: the rules of your batch.** It has the last word. (`BATCH8_NOTES.md` belongs to lead E.)

## For these five

- Bull head: muzzle, nostrils, wet nose, ears and horns are modelled forms, fur is painted in tufts that follow the body, never gravel. Hooves stand flat; the hock bends the right way in every clip.
- Donors to look at first: MM9 and LoMM ORC, TROLL, TITANGRAND (staff or trident) and LIZARDWARRIOR (bent legs), then the polearm and two-handed axe clips of the RPG set.
- Order: mm8_m488 first of the minotaurs, because it gains the most.

## Work

1. Check that your five are still marked for you in `opus_wave/HANDOFF.md` and that no `<model>_opus/` belongs to somebody else. Add your state table there. If your own table already exists, you are resuming: continue from it.
2. Enlarge the raw native bitmaps (copy `opus_wave/lead_sheets.py` into your own script), look at them yourself, shoot the installed models ("before"), collect what the user said, then write each task in `opus_wave/lead_messages/<model>.md` (example: `mm6_natm.md`).
3. One worker per character: Agent tool, `subagent_type: general-purpose`, `model: opus`, `effort: high`, in the background, resumed with SendMessage for every round. All five may work; at most three are in a heavy stage at once.
4. Each worker reads its brief, its task and the files 1 to 5, 7 and 8 above. It stops at STOP A (shape, rig, clips, before the UV freeze) and at STOP B (painted candidate, not installed; the far levels come last).
5. Review as RULES.md says. Passing numbers are not acceptance. Compare with accepted Claude models: `mm7_m422`, `mm7_m154`, `mm8_m656`, `mm6_dwa1`, `mm6_natm` for the whole character, `mm7_m406` for materials, `mm8_m456_opus/review/attack2/` for an attack.
6. **When you have accepted STOP B, the character is not done yet:** send it through the review panel (two fresh Opus subagents and Astra with `opus_wave/review_astra.sh`), have every confirmed finding fixed and rechecked until all three say clean, then have LOD1 to LOD3 reduced. Main points: attack, path and rotation of the weapon, irregular cloth, head, limb thickness. Each character goes on as soon as it is ready.
7. Install nothing and commit nothing. Do not wait for the user in the middle.

## End

Show all five in the viewer (`?set=leadj`), old against new, with the flaws you still see. Bring README.md and HANDOFF.md of every project, your table and the ledger up to date. **Last of all write `opus_wave/waves/state/done_j.md`** as RULES.md says, then report to the user.

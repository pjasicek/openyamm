# Lead H: five different bodies

You are **lead H** of the MM6-MM8 creature rebuild: one Claude orchestrator with five Claude workers, one per monster. The user asked for this on 26 December 2026.

| Model | Character | Brief (`astra_prompts/`) | Remember |
|---|---|---|---|
| `mm8_ratman` | MM8 ratman with sword | [D11](../../astra_prompts/mm8/D11_mm8_ratman.md) | Rat head and tail, deep crouch; today the body is lost in brown. |
| `mm8_m604` | MM8 ether knight | [D14](../../astra_prompts/mm8/D14_mm8_m604.md) | Tall, thin, wrapped in bandages, fur collar, flame-shaped sword. Bandages must not stretch. The user shortened the wind-up of his attack. |
| `mm7_m254` | MM7 golem | [D07](../../astra_prompts/mm7/D07_mm7_m254.md) | Hard material: it must not bend like flesh at knees and elbows. Egyptian headdress. |
| `mm8_m612` | MM8 gog | [D16](../../astra_prompts/mm8/D16_mm8_m612.md) | Small scaled demon with a tail; the palm fire hangs on the hand nodes. MM7 uses the same model: rows for both worlds. |
| `mm8_m520` | MM8 cyclops | [D15](../../astra_prompts/mm8/D15_mm8_m520.md) | One eye, throws a boulder. Xeen uses the model too: propose its row as well. |

Lead G runs at the same time with `mm7_m398`, `mm6_ske`, `mm8_m628`, `mm7_m270`, `mm8_m468`; leads E and F may still be busy. Leave their characters alone.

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

- No family here, so the five can model side by side. Tails need their own bone chain and must lie down in the death.
- Donors to look at first: MM9 and LoMM LIZARDWARRIOR and TROGLODYTE (tail, bent legs) for ratman and gog, ELEMENTALEARTH for the golem, TITAN and TROLL for the cyclops,
  ORC and SKELETONWARRIOR for the ether knight. The donor index decides, not this list.

## Work

1. Check that your five are still marked for you in `opus_wave/HANDOFF.md` and that no `<model>_opus/` belongs to somebody else. Add your state table there. If your own table already exists, you are resuming: continue from it.
2. Enlarge the raw native bitmaps (copy `opus_wave/lead_sheets.py` into your own script), look at them yourself, shoot the installed models ("before"), collect what the user said, then write each task in `opus_wave/lead_messages/<model>.md` (example: `mm6_natm.md`).
3. One worker per character: Agent tool, `subagent_type: general-purpose`, `model: opus`, `effort: high`, in the background, resumed with SendMessage for every round. All five may work; at most three are in a heavy stage at once.
4. Each worker reads its brief, its task and the files 1 to 5, 7 and 8 above. It stops at STOP A (shape, rig, clips, before the UV freeze) and at STOP B (painted candidate, not installed; the far levels come last).
5. Review as RULES.md says. Passing numbers are not acceptance. Compare with accepted Claude models: `mm7_m422`, `mm7_m154`, `mm8_m656`, `mm6_dwa1`, `mm6_natm` for the whole character, `mm7_m406` for materials, `mm8_m456_opus/review/attack2/` for an attack.
6. **When you have accepted STOP B, the character is not done yet:** send it through the review panel (two fresh Opus subagents and Astra with `opus_wave/review_astra.sh`), have every confirmed finding fixed and rechecked until all three say clean, then have LOD1 to LOD3 reduced. Main points: attack, path and rotation of the weapon, irregular cloth, head, limb thickness. Each character goes on as soon as it is ready.
7. Install nothing and commit nothing. Do not wait for the user in the middle.

## End

Show all five in the viewer (`?set=leadh`), old against new, with the flaws you still see. Bring README.md and HANDOFF.md of every project, your table and the ledger up to date. **Last of all write `opus_wave/waves/state/done_h.md`** as RULES.md says, then report to the user.

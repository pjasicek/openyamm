# Lead F: go on from the interruption (27 December 2026)

You are the new lead F. The old one (session `cb8accf7-b177-456f-aabb-9339dc4fc405`, account `claude2d`) and all its workers were stopped by the weekly limit on 26 December, 17:32 to 17:37. The user moved the work to this account (`claude3d`). You go on until all five are finished. Paths are relative to `level_generation/creatures/`; `<P>` = `<model>_astra/`.

## First, in this order

1. `opus_wave/work/leadf_context_20261226.md`: the old lead's last own summary (the user's task word for word, rules, state) and everything written and sent after it. **It is a record of 26 December: its agent ids, session addresses and scratchpad paths are dead.**
2. `opus_wave/BATCH7_NOTES.md` with its 25 lessons (your batch, last word), `CLAUDE_TOUCHUP.md`, `FINAL_REVIEW.md`, `REVIEWER_BRIEF.md`, `BATCH6_NOTES.md`, all in `opus_wave/`; `PAINT_OVER_TEXTURING.md`.
3. Your table in `opus_wave/HANDOFF.md` ("Lead F"), then per character `<P>/README.md`, `<P>/HANDOFF.md`, `<P>/CLAUDE_FIXES.md` and the last section of `opus_wave/lead_messages/<model>.md`. **The project files are older than the work on disk**; the table below is newer.
4. Write into your table in `opus_wave/HANDOFF.md` that you took over, before any worker starts.

## Workers

- The old workers and reviewers cannot be woken. Start **one new Claude subagent per character** (`general-purpose`, `model: opus`, `effort: high`, background), resumed with SendMessage for every later round. Write its id into `opus_wave/work/leadf_agents_20261227.txt`. No Astra workers; Codex only paints, through `claude_shared/codex_slot.sh`.
- Each worker first reads the last steps of the one before: `python3 opus_wave/leadh_tail.py <transcript> 100`. Transcripts: `/home/pjasicek/.claude-pjasicek/projects/-home-pjasicek-github-OpenYAMM/cb8accf7-b177-456f-aabb-9339dc4fc405/subagents/agent-<old id>.jsonl`. They are 200 to 460 MB: only through the script, never opened whole, and never written to.
- **Half-written files are possible** (GLB, npz, png of 17:25 to 17:55). The worker repeats the last build chain from its inputs, runs the gates, looks at the model at full size beside the raw sprite, and only then goes on. Accepted work stays accepted; nothing is started from zero.
- After every finished step the worker brings `<P>/HANDOFF.md` up to date: done, running command and log, next step, open corrections. This account has a weekly limit too and it can end without a warning. You do the same with your table.
- Pictures cost the most: put views on one readable board, open it once at full size. Never skip a needed look for that. Wait for the notice of a background command instead of polling its log.
- If the limit comes near, finish the characters that are furthest along first.

## Machine and neighbours

- Heavy jobs only through `opus_wave/leadf_heavy.sh <model> <cap GB> <command...>`: at most three of your workers at once. Leads G and H run on this PC at the same time, so waiting is normal. Lead E has its own five; leave all other leads' characters alone.
- Lead F is not part of the wave starter: never write into `opus_wave/waves/state/`.
- Check `df -h /home` at every stop. Below 25 GB free start no new heavy stage. Delete only what your own five made, by literal absolute path, after looking at it.
- No C++ or Vulkan builds. Game runs isolated, minimized, VSync on.

## Where each one stands

| Character | Old worker | Stopped at | Next |
|---|---|---|---|
| `mm7_m470` MM7 ghoul | `a2b8be536246f7f38` | Furthest along: two review passes done. Working on `review/final/merged_2.md` (13 points); grey part built, boards in `review/claude/stopC3/`. **The gate run of 17:30 left empty logs** (`work/claude/gates_c1.txt`, `stopc3_grey.log`), so nothing is proven. Reviewed version: `work/before_final2/` | Gates again, check the 13 points, then the skin tone (cool, nearly neutral white, section A), STOP C3, third and last review pass |
| `mm7_m438` MM7 zombie | `a5cd4bb38d62b2fdd` | Eight corrections of C1 done, gates passed (34 see-through rays at the torn arm looked at), new UVs, painters of all sets just finishing (`work/tmp/cx_*.log`, `references_repaint/` until 17:38), new grade in `scripts/claude/tune.json` | Check that every set is painted, then neck and hidden places, project, compose, game pictures, STOP C2, second review pass |
| `mm6_mer1` MM6 merchant | `a6a8ae5f358955c07` | The 18 points of `review/final/merged_1.md` in grey; knee and calf slivers being closed; export of 17:34, `review/claude/stopC1/` begun; fix log of this round not written | Clean rebuild, gates, finish boards and fix log, report STOP C1; after your answer UVs and paint, STOP C2, second pass |
| `mm8_m440` MM8 ogre | `a34789a262e390f89` | Changing the vest into the crossed harness with eight gold studs, softer hips, larger slanted loincloth (`review/final/lead_answer_C1.md`, `lead_harness.png`); last edits in `scripts/claude/cloth.py`, pictures `work/d/har1.png`, `har2.png`. Never run its old `scripts/game.sh`: it overwrites `ready/` | Check harness on all native frames, finish in grey, STOP C1b, then UVs and paint (its atlas failed the fragment limit before), STOP C2, second pass |
| `mm7_m430` MM7 wight | `a64f0b5395e9fef1e` | Mummified head, thin hair, collar, sleeve tails in grey; boards for STOP A3 written until 17:46 (`review/claude/stopA3/`), README entry prepared in `work/tmp/docs.py`, perhaps not applied. The old lead had opened the head pictures without giving an answer | Check boards, **your review of A3**, then UVs, paint, STOP B, first review pass |

First review passes exist for all but the wight: `<P>/review/final/reviewer_<1-3>.md`, `merged_1.md`.

## The way to the end, for each character

1. Grey stop, your review, UVs and paint (28 or more single-view pictures), STOP B with LOD0 only, your review beside accepted Claude models and beside the original sprite in the game.
2. **User, 27 Dec: the reviewers are Astra (Codex `gpt-6.3-astra`, xhigh), started with `opus_wave/leadf_review.sh <model> <scope 1-3> <pass>`; this replaces "Claude subagents" for reviewers only.** Three fresh reviewers at the same time by `opus_wave/FINAL_REVIEW.md` and `opus_wave/REVIEWER_BRIEF.md` (`SET=leadf`). You open the evidence and write `<P>/review/final/merged_<pass>.md`; the worker fixes. For a recheck, reuse the reviewers of this session. Where the first pass was done by reviewers of the old session, start new ones and give each the old report of its own scope and the changed model. At most three passes, then write down what remains.
3. Only then LOD1 to LOD3 and shadows, by `opus_wave/REDUCTION_BATCH4.md`, and the required gates once more on the final GLB, run by you.
4. Final candidate in `<P>/ready/` with `actors_rows.patch`, checksums and `INSTALL.md`. README.md, HANDOFF.md, your table, the state in `astra_prompts/README.md` and then `astra_prompts/build_ledger.py`.

Each character goes on as soon as it is ready; none waits for the others. Do not stop to ask the user in the middle: design questions go to a decider agent; money, deletions, git and installs go on a list for the end.

**Finished** means that all five have gone through steps 1 to 4, or are blocked by something only the user can solve, with the reason written down. Then: your section in `opus_wave/ASTRA_FIXES.md` (check first whether the other lead has created the file; add only your own section), `viewer/build_leadf.py` with current texts and pictures, a check of the viewer (`?set=leadf`, old against new), and the report to the user with the flaws you still see and the list of questions.

**Nothing goes into `assets_dev` or `assets_source` and nothing is committed until the user says so.**

# Lead E: go on from the interruption (27 December 2026)

You are the new lead E. The old one (session `e8d00729-6dc6-4ca5-8031-668f53d45980`, account `claude2d`) and all its workers were stopped by the weekly limit on 26 December, 17:32 to 17:37. The user moved the work to this account (`claude3d`). You go on until all five are finished. Paths are relative to `level_generation/creatures/`; `<P>` = `<model>_astra/`.

## First, in this order

1. `opus_wave/work/leade_context_20261226.md`: the old lead's last own summary (the user's task word for word, rules, state) and everything written and sent after it. **It is a record of 26 December: its agent ids, session addresses and scratchpad paths are dead.**
2. `opus_wave/BATCH8_NOTES.md` (your batch, last word), `BATCH7_NOTES.md` with its lessons, `CLAUDE_TOUCHUP.md`, `FINAL_REVIEW.md`, `REVIEWER_BRIEF.md`, `BATCH5_NOTES.md`, all in `opus_wave/`; `PAINT_OVER_TEXTURING.md`.
3. Your table in `opus_wave/HANDOFF.md` ("Lead E"), then per character `<P>/README.md`, `<P>/HANDOFF.md`, `<P>/CLAUDE_FIXES.md` and the last section of `opus_wave/lead_messages/<model>.md`. **The project files are older than the work on disk**; the table below is newer.
4. Write into your table in `opus_wave/HANDOFF.md` that you took over, before any worker starts.

## Workers

- The old workers and reviewers cannot be woken. Start **one new Claude subagent per character** (`general-purpose`, `model: opus`, `effort: high`, background), resumed with SendMessage for every later round. Write its id into `opus_wave/work/leade_agents_20261227.txt`. No Astra workers; Codex only paints, through `claude_shared/codex_slot.sh`.
- Each worker first reads the last steps of the one before: `python3 opus_wave/leadh_tail.py <transcript> 100`. Transcripts: `/home/pjasicek/.claude-pjasicek/projects/-home-pjasicek-github-OpenYAMM/e8d00729-6dc6-4ca5-8031-668f53d45980/subagents/agent-<old id>.jsonl`. They are 200 to 460 MB: only through the script, never opened whole, and never written to.
- **Half-written files are possible** (GLB, npz, png of 17:25 to 17:55). The worker repeats the last build chain from its inputs, runs the gates, looks at the model at full size beside the raw sprite, and only then goes on. Accepted work stays accepted; nothing is started from zero.
- After every finished step the worker brings `<P>/HANDOFF.md` up to date: done, running command and log, next step, open corrections. This account has a weekly limit too and it can end without a warning. You do the same with your table.
- Pictures cost the most: put views on one readable board, open it once at full size. Never skip a needed look for that. Wait for the notice of a background command instead of polling its log.
- If the limit comes near, finish the characters that are furthest along first.

## Machine and neighbours

- Heavy jobs only through `opus_wave/lane_e.sh server|local <cap GB> <command...>`: at most three of your workers at once. Leads G and H run on this PC at the same time, so waiting is normal. Lead F has its own five; leave all other leads' characters alone.
- Lead E is not part of the wave starter: never write into `opus_wave/waves/state/`.
- Check `df -h /home` at every stop. Below 25 GB free start no new heavy stage. Delete only what your own five made, by literal absolute path, after looking at it.
- No C++ or Vulkan builds. Game runs isolated, minimized, VSync on.

## Where each one stands

| Character | Old worker | Stopped at | Next |
|---|---|---|---|
| `mm8_m632` MM8 dark dwarf | `af83290560aa189de` | Furthest along. Painted; body 1,119 px/m, atlas 69 %; `ready/` of 17:34. Full gates passed by its own word; it wanted to look at beard against left hand from 0.58 s on. `review/claude/stop_b/` holds only the attack films so far | Rebuild check, that one look, the remaining boards and game pictures, report STOP B |
| `mm7_m302` MM7 dwarf (nine looks) | `a6dea3d231dea4333` | Painted and regraded; `ready/` of 17:40, `review/claude/stop_b/` begun; was chasing a step in the colour of the cap (body atlas) and comparing numbers with `mm6_dwa1`. A private game run was going (`work/tmp/openyamm-desktop-m302-strike-*`) | Settle the cap, finish the final run and boards, all nine looks, report STOP B |
| `mm6_natf` MM6 cannibal woman | `a377287173d26a47d` | Corrections after STOP A2 done (`review/claude/stop_a3/`); 72 files in `references_repaint/`; gear UVs new (1,641 px/m), regraded; freeze, bake, projection and composing ran at the stop (`work/maps/` 17:39). `ready/` is still the OLD model | Repeat the last chain, look at it beside `mm6_natm`, boards, `ready/`, report STOP B |
| `mm7_m214` MM7 elf archer | `a0eaa4df953875496` | Small corrections done (`review/claude/stop_a3/`), UVs frozen (`work/frozen2/`), inputs for painting rendered (`work/pt/in/`); the first about a dozen pictures (face, hair) painted. `ready/` still holds the head the user REJECTED | Check inputs and first pictures, paint the rest, STOP B. Head, skin and hair get the most care |
| `mm7_7m452` MM7 goblin (nine looks) | `a5e6416913629cc0d` | In the eleven grey corrections after STOP A: upper back and limb cuts just changed (`scripts/claude/man.py`, `sections_move.py`), a search for the wrist turn was running (`work/tmp/search3.txt`, `best3.json`). `ready/` is out of date | Check each of the eleven points in the picture, finish, STOP A2 in grey, your review, then a completely new texture (the user: "VERY subpar texture quality") |

## The way to the end, for each character

1. Grey stop, your review, UVs and paint (28 or more single-view pictures), STOP B with LOD0 only, your review beside accepted Claude models and beside the original sprite in the game.
2. Three fresh reviewers at the same time by `opus_wave/FINAL_REVIEW.md` and `opus_wave/REVIEWER_BRIEF.md` (`SET=leade`). You open the evidence and write `<P>/review/final/merged_<pass>.md`; the worker fixes. For a recheck, reuse the reviewers of this session. Where the first pass was done by reviewers of the old session, start new ones and give each the old report of its own scope and the changed model. At most three passes, then write down what remains.
3. Only then LOD1 to LOD3 and shadows, by `opus_wave/REDUCTION_BATCH4.md`, and the required gates once more on the final GLB, run by you.
4. Final candidate in `<P>/ready/` with `actors_rows.patch`, checksums and `INSTALL.md`. README.md, HANDOFF.md, your table, the state in `astra_prompts/README.md` and then `astra_prompts/build_ledger.py`.

Each character goes on as soon as it is ready; none waits for the others. Do not stop to ask the user in the middle: design questions go to a decider agent; money, deletions, git and installs go on a list for the end.

**Finished** means that all five have gone through steps 1 to 4, or are blocked by something only the user can solve, with the reason written down. Then: your section in `opus_wave/ASTRA_FIXES.md` (check first whether the other lead has created the file; add only your own section), `viewer/build_leade.py` with current texts and pictures, a check of the viewer (`?set=leade`, old against new), and the report to the user with the flaws you still see and the list of questions.

**Nothing goes into `assets_dev` or `assets_source` and nothing is committed until the user says so.**

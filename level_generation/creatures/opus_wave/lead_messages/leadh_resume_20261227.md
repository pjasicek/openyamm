# Lead H's workers: go on from the interruption (27 December 2026)

The account's weekly limit stopped all five workers on 26 December between 17:32 and 17:36. The old workers cannot be woken, so you are a new one and take over **one** character, the whole of it, from where it stands to the finished reduction. You are resumed by message for every later round.

## First, in this order

1. `opus_wave/waves/RULES.md`, `opus_wave/LEADH_NOTES.md` with its reading list, your task `opus_wave/lead_messages/<model>.md` (including "Review of STOP A" where there is one), `<P>/README.md`, `<P>/HANDOFF.md`.
2. The last steps of the worker before you: `python3 opus_wave/leadh_tail.py <transcript> 60` (more with a larger number; texts, commands and short results). Transcripts: `/home/pjasicek/.claude-pjasicek2/projects/-home-pjasicek-github-OpenYAMM/825ecacd-e104-4903-9ce5-124014a4403c/subagents/agent-<old id>.jsonl`. They are 120 to 250 MB: only through the script, never opened whole.
3. What is on disk. **A step that ran at the stop may have left half-written files** (GLB, npz, png). Do not trust the last products: run the last chain once more from its inputs, then the gates, then go on. No job of yours is running.
4. Look at the present model yourself, at full size, beside the raw sprite and the installed model, before you change anything. You are not bound to defend the work before you: what is weak gets repaired. What is good and accepted stays.

## Always

- **The limit can come again without a warning.** After every finished step write into `<P>/HANDOFF.md`: what is done, which command runs now with its log, what comes next, which corrections are open. A cold worker must be able to go on from it within minutes.
- Pictures cost the most. Put views together on one readable board, open each once at full size, and do not open the same strip again when nothing changed. Never skip a needed look for this.
- Wait for a background command by its notice, not by opening its log again and again.
- Leads G, E and F have other characters: leave them alone. Heavy jobs only through `opus_wave/wave_heavy.sh h`, three at once for all five of you. Golem and gog are further along and may be in the paint; the others do not wait for them.
- Unchanged: nothing into `assets_dev` or `assets_source`, no git writes, no deletes except your own project's files by absolute path, donor clip names only in `<P>/work/`.

## Where each one stands

| Character | Old id | Stopped at | Next |
|---|---|---|---|
| `mm8_ratman` | `a701d7432385125b1` | After the last change of the cloth lid (`garment.py`) the whole chain `work/tmp/all.sh` ran again; boards `review/stopA/` were written until 17:34 | Check that the chain and the boards are whole, own look, finish and report STOP A |
| `mm8_m604` | `a4c089c7afd2ef117` | Corrections of the neck rim and the hidden shoulder skin (`low.py`, `work/tmp/ed41.py`), step 11 done, step 12 not run. `review/stopA/` may be older than the model | Run the chain, gates and boards again, report STOP A |
| `mm7_m254` | `a476b6c91585d49bb` | STOP A accepted with 11 corrections. Corrections built (`work/logs/step5.txt`), films for `review/stopB/` running; `scripts/repaint_views.py` and `references_repaint/CODEX_BRIEF.md` just written, no UV frozen, nothing painted | Check each of the 11 corrections in the picture, then UV freeze, paint, STOP B |
| `mm8_m612` | `a900f309584ca0226` | STOP A accepted with 10 corrections. Corrections built, sheet `review/stopB/0_corrections.png` written; was looking at the raised rear foot in the attack (frame 24, `work/tmp/ft.py`) | Check each of the 10 corrections in the picture, finish the foot, then UV freeze, paint, STOP B |
| `mm8_m520` | `a47e19e345d926e84` | Whole pipeline ran through (`work/tmp/r22.log`); was looking for holes and at the hide (`work/film/holes.png`, `hide.png`) | Finish hide and hair, gates, boards, report STOP A |

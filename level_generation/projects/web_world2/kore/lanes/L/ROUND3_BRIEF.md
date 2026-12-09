# The Lantern on Kore: round 3, the split lines (2026-12-05)

Round 2 is counted (`lanes/L/tools/tally.py`, `lanes/L/tally.json`). Every clip on which two of the three votes
carried the same words is agreed and in `script.yml`; the units still split are in `lanes/L/ROUND3.md`, each with
the three round-2 votes side by side. Round 3 settles them: two of three wins.

Repository: `/home/pjasicek/github/OpenYAMM`. Paths are relative to `level_generation/projects/web_world2/kore/`.
Everything is read-only for you except your own file, `lanes/L/vote3_<your id>.md`. No git commands, no audio, no
paid services, no game runs, no other files.

## Read

1. `lanes/L/ROUND3.md`: the split units.
2. `lanes/L/vote_A.md`, `vote_B.md`, `vote_C.md`: the full round-2 rows (delivery, why) and each voter's set notes.
3. `lanes/L/script.yml`: the lines already agreed (status `agreed`), so you can see the set your picks join: no joke
   shape more than twice in a stage or a pool, nor more than four times in the game; a third of the story lines end
   plain; one dig at the party a stage; "my makers" at most five in the whole set; at most three Hesper echoes.
4. `lanes/L/ROUND2_BRIEF.md` and `lanes/L/WRITER_BRIEF.md`: the rules still hold, with the orchestrator's notes (keep
   the "Nothing here is on fire" register; cut any line that explains its own joke; keep reactions short).

## How to vote

- **Pick one of the round-2 votes' lines, word for word.** No new words and no merges in this round: that is what
  lets two votes meet. Where two round-2 votes already carry nearly the same line, take the one closer to the brief.
  If you change your round-2 vote to another voter's line, that is the point of the round.
- **Two-part lines** (both clips listed under one unit): give both rows, the same voter's pair, part 2 `cut` if that
  voter's line is one clip.
- **Pools and the twins**: fill exactly the slots `ROUND3.md` lists ("Slots to fill"), with lines from its
  candidates (the number in brackets is how many round-2 votes carried each). Lines already agreed stay; do not
  repeat them. Twins keep their `[key]` prefix.
- **Cut** only if the unit should have no line at all, and say why.

## Your file

`lanes/L/vote3_<your id>.md`: one table covering exactly the clips of `ROUND3.md` (for pools and twins, the slot
ids it lists):

| Clip | Pick | Final line |
| --- | --- | --- |
| kr_lantern_enter_d01 | B | ... |

`Pick` is the round-2 voter whose line you take (`A`, `B`, `C`), or `cut`. Then two or three sentences of set notes
if your picks change a count (a joke shape, "my makers", Hesper echoes).

Check before you finish (0 errors):

```
cd /home/pjasicek/github/OpenYAMM/level_generation/projects/web_world2/kore
python3 lanes/L/tools/check_vote.py lanes/L/vote3_<your id>.md --round 3
```

## Answer

Reply in under 80 words: your file's path, how many picks went to A, B, C and cut, and the check's result.

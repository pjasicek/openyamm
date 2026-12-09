# The Lantern on Kore: round 2, agreeing line by line (2026-12-05)

You are writer A, B or C again. All three drafts are in: `lanes/L/draft_A.md`, `draft_B.md`, `draft_C.md`. Now each
of you votes on every clip, over all three drafts, your own included. A clip is agreed when two of the three votes
carry the same words, so this round is where the script is decided.

Repository: `/home/pjasicek/github/OpenYAMM`. Paths are relative to `level_generation/projects/web_world2/kore/`
unless they start at the repository root. Everything is read-only for you except your own vote file,
`lanes/L/vote_<your id>.md`. No git commands, no audio, no paid services, no game runs, no other files.

## Read

1. `lanes/L/WRITER_BRIEF.md`: the user's words, the voice, the rules for the set. They all still hold.
2. `lanes/L/ROUND2_SHEET.md`: every clip of `script.yml` in order, with its facts (class, limit, the earliest state
   it can fire in, its QBits, the wave of its first map, what it must keep) and the three drafts' words side by
   side; a pool shows the union of every draft's variants; the twins show each draft's choice. This is your main
   working file: read it whole.
3. The three drafts' prose: each one's approach paragraph, "Text-only lines", "Set notes" and "Least sure". Look up
   a draft's row (its "Why") whenever you weigh it.
4. The standard: `level_generation/projects/hesper_hive/lanes/VO/FINAL_SCRIPT.md`. The states and talk rules:
   `lanes/L_lantern_triggers.md` sections 2 and 3, and the "Never" list at the end of section 6.
5. Facts as needed: `baseline/systems/directives.yml`, `progression.md` (sections 1, 2, 2.2, 7), `cradles.md`
   section 10, `baseline/combat/AMBUSH_TABLE.md`, `bosses.md`, `baseline/world/environment.md`, `dungeons.md`,
   `outdoor.md`.

## What the orchestrator said after hearing round one's test lines

The orchestrator listened to ten round-one lines recorded in her voice. Its notes, to apply in every vote:

- **The tone is right**: dry, flat, the joke in the words.
- **Keep the "Nothing here is on fire" register.**
- **Cut any line that explains its own joke.** A line that lands its turn and then adds a sentence saying why it
  is funny, or restates the turn, loses that sentence or loses the vote.
- **Keep reaction lines short.** Class `R` lines (pools, `event.*`, `place.*`) are heard in the middle of play: the
  shorter of two equal lines wins.

## How to vote

Judge by the brief, not by authorship. Pick your own line only if it is really the best.

**Prefer a draft's exact words.** Agreement needs two votes with the same words; a merge or a one-word trim matches
nobody unless another voter makes the same edit. Merge only when combining clearly beats every draft, and then keep
one draft's wording wherever you can. When two drafts already carry the same line (the sheet shows it), that line
needs only one more vote: take it unless it is wrong.

**Two-part lines** (the sheet shows `clip + clip_2`; a baseline line over 110 characters): vote the line as a whole.
Give both rows, with the same pick. Part 2 is either words or `cut`, meaning "one clip" (part 1 alone carries the
line, and must keep what the row must keep).

**Pools** (`pool.*`): write exactly as many rows as the pool has clips in script.yml (the sheet's heading says how
many: `pool.drop.after: 3 clips`), using the ids `_1` to `_N`; choose the best N lines from the union of the
drafts' variants, whatever their numbering. The order does not matter: pools are counted as sets. In `Pick` name
the source as the sheet labels it (`B4`, `A1`). A pool line names no place and no story fact. The `hatch` and
`thaw` pools can fire at S0 (the Rind's R-1 and R-2): every line in them holds at S0 (no ship, hull, deck, garden,
Gardeners). `sprung` lines are at most 40 characters.

**The two Hesper twins** (`kr_lantern_twin_known_1`, `_2`): a twin plays instead of its row when Hesper's QBit
120000 is set (the party met her there), so it must keep that row's facts and hold at that row's state, and it names
Hesper. Twin a one-clip row only (not a two-part line, a pool, or a row that already has a twin). The drafts chose
six different rows (the sheet lists them); choose the two best. Write the twinned key in square brackets at the
start of the Final line: `[directive.lock] Firstleaf. Spring for a thousand years. ...`. The order of the two does
not matter.

**Settled facts for this round:**

- `voice.manifest_skipped`: the drafts wrote it under `kr_lantern_event_manifest_skipped`; vote it under
  script.yml's id `kr_lantern_manifest_skipped`. It is the story's short reason ("the reason for the story",
  `progression.md` section 2, step 4), said once at the Sun Rail tower's door when Read the Manifest (121004) is not
  done, at S5 at the earliest. The door's own refusal follows as text (`sun_rail_shut`: "The Sun Rail opens to three
  Almanacs. You hold 2. ..."), so the line need not say what opens the door.
- `voice.no_flight`: said in the Dock at S0. Neither "ship" nor "deck". Must keep: nothing of the party's flies
  here, and Fly comes out as Fleet Foot.
- `hesper.way_home_2`: lane W has not yet named its trigger. Vote it as the drafts wrote it, for the first use of
  Hesper's gate ring on the Gate Mesa (K-22: the gate ring and the beacons send the party home without spell
  points). Nothing of Kore in it.
- `kr_ship_specimen` (`ship.D01-1`) is also the ship's `standing` line, heard at every Gardener ambush without its
  own line until those are recorded: 30 characters at most.
- `event.death_wake`: lane W has not said whether the game can tell a death on load; vote the lines anyway.
- Hesper's turns: the check now flags a run of five words shared with a Hesper clip. At most three such lines in
  the whole set, and only as deliberate echoes ("still your problem", "better than it did", "I will mind the
  ..."). "I have lit a beacon" is Hesper's Vharakesh line: do not reuse it.
- "My makers": at most five in the whole set.

## Your vote file

Write `lanes/L/vote_<your id>.md`. A short opening paragraph (the rules that decided many rows), then one table, one
row per clip of `script.yml`, in its order, every clip present (217 rows: pools at exactly their count, both rows of
every two-part line, both twins):

| Clip | Pick | Final line | Delivery | Why |
| --- | --- | --- | --- | --- |
| kr_lantern_arrival_known | A | Lantern online. This is not Hesper. Nothing here is on fire. I am not sure what to make of that. | Polite and level; a beat before "I am not sure". | A and C carry it; the register the orchestrator asked to keep. |

- **Clip**: script.yml's `sound`, exactly.
- **Pick**: `A`, `B`, `C` (a pool's variant label, `B4`, for pools), `merge`, or `cut`.
- **Final line**: the exact words, no quotation marks around them, no pipe character. For `cut`, a dash.
- **Delivery**: pace and tone in a few words, where a beat falls. The humour is in the words; the delivery stays
  flat.
- **Why**: one short reason.

Then a second table for the text-only lines, covering only the lines at least one draft proposed to change (each
draft's "Text-only lines" table):

| Where | Pick | Final text | Why |
| --- | --- | --- | --- |
| voice.ripe_one | keep | Your tree at {place} is ripe. It is on your map. | No draft's change beats it. |

`keep` means no change; otherwise `A`, `B`, `C` or `merge`. Placeholders such as `{place}` and `{count}` stay.

Then **Set notes**, as Hesper's voters wrote them (`hesper_hive/lanes/VO/vote_A.md`):

- the joke shapes in your picks and how often, per stage (the Rind, Firstleaf, Lastleaf, the sun-works) and in the
  game: none more than twice in a stage or a pool, nor more than four times in the game;
- the story lines that end plain (at least a third of them);
- the digs at the party's habits, one a stage at most;
- "my makers" count, Hesper echoes, repeated words to watch;
- any line likely over 7 seconds spoken (about 17 characters a second: 110 characters is about 6.5 s).

## Check before you finish

```
cd /home/pjasicek/github/OpenYAMM/level_generation/projects/web_world2/kore
python3 lanes/L/tools/check_vote.py lanes/L/vote_<your id>.md
```

It must report 0 errors (missing clips, pool counts, twin format, lengths, exclamation marks, seconds, "my makers",
Hesper turns). Read every warning: a word above a row's state is wrong unless you can say why it is not (the check
is a word list; "lamp" in "the blinking lamp" of a fault tag is fine at S0, "the lamp" on its rail is not before
S3). Fix or justify each in the row's Why.

## Answer

Reply in under 120 words: your vote file's path, how many picks went to A, B, C, merge and cut, the check's result,
and the two twins you chose.

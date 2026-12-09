# Lane L: the Lantern and audio (Kore, 2026-12-04)

Paths are relative to `level_generation/projects/web_world2/kore/` unless they start at the repository root.
`hesper_hive/` is `level_generation/projects/hesper_hive/`. Conformed to `PLAN.md`; where they differ, the plan is
right.

## 1. Mission

The Lantern is written into Kore as a character, in the voice Hesper gave her (K-32: ironic, dry, a companion, never
cringe): she speaks on events and, now and then, after a surprise, and the ship answers in a second voice. You make
her script with three writers, record it, and hand each line to lane W as a key, a text and a sound. You also make
Kore's music, ambience and sounds, inside four splits of the ElevenLabs cap.

## 2. Read first

1. `PLAN.md` sections 4, 5, 7, 8 and 10; `DECISIONS.md` K-3, K-14, K-22, K-24, K-25, K-26, K-31, K-32.
2. `lanes/L_lantern_triggers.md`: every trigger, the talk rules, what she knows when, the count, sample lines.
3. Her voice, in `hesper_hive/lanes/VO/`: `WRITER_BRIEF.md` (the user's words), `inventory.md` (section 7 and "How
   the lines play"), `ROUND2_BRIEF.md`, `vote_A.md` ("Set notes"), `ROUND3.md`, `FINAL_SCRIPT.md`, `PRODUCTION.txt`.
4. Kore's words and facts: `baseline/systems/directives.yml`, `progression.md` (sections 1, 2.2, 7), `cradles.md`
   (section 10); `baseline/combat/AMBUSH_TABLE.md`, `bosses.md`; `baseline/world/environment.md`.
5. Tools: `tools/audio/README.md`; in `level_generation/sounds/`: `hh_vo/` (voice), `hh_map2/gen_jobs.py` (music,
   beds, creatures), `hh_h101/make.py` (music levels), `hh_sd/` (a sound timed to a clip).
6. `hesper_hive/lanes/AU.md`, `V-AU.md`, `MU.md`, `SD.md`; `devdocs/AMBIENT_SOUNDS.md`; `hesper_hive/SPENDING.md`
   (rates); `hesper_hive/tests/vo_lantern_lines.yml`; `game/gameplay/VoiceLineQueue.h`; `lanes/W_INVENTORY.md` D, E.

## 3. What you own, and what you never touch

You own:

- `lanes/L/`: `script.yml`, the one source of every spoken word and its rule, which `build.py` reads; briefs,
  drafts, votes, `sound_names.yml`, `FINAL_SCRIPT.md`, `AUDIO_PLAN.md`, `tools/`; and four deliveries, `vo/`,
  `music/`, `amb/`, `sfx/`, each with its `jobs.yml`, takes, `picks.yml` and `install.yml`.
- `output/kore/L/` (logs) and `output/kore/review/L/` (the listening pages).
- Three clips in Hesper's `level_generation/sounds/hh_vo/`: the reworded Web greeting (K-3) and Hesper's two
  way-home lines (K-22), booked in `SPENDING.md` under lane L.
- The words: all the Lantern and the ship say, and her text-only lines (greeting, topics, hints).

You never touch the baseline (lane W is its one writer: a new key or a wrong fact is a request), any Lua or map
script, or engine code. You run no game: lane W runs your scenario and audio checks. You do not change a fact:
what a teaching line teaches, a Directive's condition, a name.

## 4. What you get, and what others wait for

| From | You get | Until it lands |
| --- | --- | --- |
| W | `Kore.react(key)` with the talk rules of the triggers file, section 2 (wave 0); `build.py` reading `lanes/L/script.yml` for every spoken line and each `lanes/L/*/install.yml`, a missing clip a warning and a differing text an error; the keys the triggers file marks new; sound id blocks, agreed before the first clip; the voice scenario and audio-trace runs at each gate | You write and record regardless |
| C | Each new body's clip lengths and event times | The row's `borrow` plays (an MM6 to MM8 sound) |
| D, O | The calls in ambush, hazard and place events; each map's arrival text and `built.json`; placed `ambient_sounds` | Lines exist with no caller |
| T | The style lock: mood words for music and beds | The concept's `SENSES` in `kore_data.py` |
| E | The voice queue drops a reaction when it is busy (wave 0) | Lane W's library keeps its own clock from each clip's length |

Others wait for you. Lane W: `script.yml` at the start of each wave (an unrecorded line plays as text through the
same queue), then `install.yml` rows. Lanes C, D and O: `sound_names.yml`, where every sound is promised by name
and id before it exists (a family's prefix, a map's music and bed, an emitter's loop).

## 5. Work, wave by wave

Sources. Voice: sections A to H of the triggers file, under the baseline's keys. Audio:
`baseline/combat/monsters.yml` (families, `borrow`), `abilities.md` section 4 (missiles) and `AMBUSH_TABLE.md`
(tells); `baseline/world/environment.md` (hazards) and `dungeons.yml` (`tiles`). Results go to section 3's
folders. A voice or audio task is done when section 7's checks pass.

| Wave | Task | Also done when |
| --- | --- | --- |
| 0 | **L0.1 Tools**, in `lanes/L/tools/`. Hesper's read Hesper's script and write Hesper's ledger. Make Kore's: `gen_jobs.py`, `pick.py` (Kore's names; limits 7.0 s, the ship 3.5 s, the Web greeting 6.0 s), `book.py` and `publish.py` (6.2), `check_script.py`, `tally.py` (Hesper tallied by hand), `make_review.py` | `tools/run_elevenlabs.sh plan` runs on `lanes/L/vo/jobs.yml` |
| 0 | **L0.2 The inventory, frozen.** `script.yml` v0: every row of the triggers file with the baseline's text, class, limit, state, and its wave (that of the first map it can fire on). `sound_names.yml` v0 | Every baseline key has a row; the id blocks are agreed with lane W (6.4) |
| 0 | **L0.3 The writers' brief and round one**, over the whole set (6.1) | Three drafts |
| 0 | **L0.4 Voice tests against Hesper's**: the ship's casting (6.3) and ten round-one lines across the kinds, beside Hesper's clips, at most 2,000 credits, on `output/kore/review/L/index.html` | The orchestrator has the page at G0: tone is corrected before the other 20,000 credits are spent |
| 0 | **L0.5 `AUDIO_PLAN.md`**, no spend: eleven music briefs, the beds, the sounds by family and thing | Each has a name in `sound_names.yml` |
| 1 | **Rounds two and three**, giving `FINAL_SCRIPT.md` v1 | Every row agreed or cut |
| 1 | **Voice batch 1**, after G0's baseline update: section A; every row of the Rind, D01, D02, D04 and west Firstleaf; every pool (they name no place, so no later gate stales them); the ship's ambush lines; Hesper's three. Hold every drop line until proofs P4 and P5 are settled (`baseline/world/SLICE_0.md`): a fallback turns drops into bursts | The page is ready for G1 |
| 1 | **Audio 1.** Music pilots: the Rind, Firstleaf; the glasshouses once those are accepted. Beds: the Rind, Firstleaf, Rime Alloy, Glasshouse. Sounds: the Gardeners of these maps, yeti, mantis; the fault tag, breaks, leak, Cradle, handcar, beacon lamp, gate ring, canister, the tells | Names delivered |
| 2 | **Batch 2**: the rows of D03, D05, D06 and the rest of Firstleaf. Music and beds: Comb, Heartwood. Sounds: the Wardens, the Comb Queen, bloomstag, snapdragon, hives, hedges, the five missiles | |
| 3 | **Batch 3**: the rows of Lastleaf, D08, D09, D10 and D12, with `orchard` and `catalogue`. Music and beds: Lastleaf, Granary, Rot. Sounds: Tiller, Heliostat, the Miller, basilisk, mycoid, gleaner, the Regard, the dungeons' hazards | |
| 4 | **Batch 4**: the rows of D13, D14 and the ending. Two more takes for the 25 lines that carry weight. Music: sun-works, the Husbandman's fight, the turned year. Beds: Sunworks, both decks after the ending | The ending heard whole at G4 |
| 5 | **The last takes**: the user's revision round; lines changed by balance; D07's and D11's rows; one loudness pass over every clip; the final page and `PRODUCTION.md` | Nothing unvoiced; no name still promised; no clip without a key; `SPENDING.md` equals the ledgers |

While a batch waits for its gate, write its fact check and prepare its jobs. Never record ahead of a gate.

## 6. How

### 6.1 The script: three writers, three rounds

As Hesper's lane VO. Writers are agents you start, three at a time; they spend no credits.

- **Brief** (`lanes/L/WRITER_BRIEF.md`): the user's words (Hesper's brief and K-32, verbatim), Hesper's voice
  section, the triggers file (its samples marked as samples), her lore, Hesper's `FINAL_SCRIPT.md` as the standard,
  the names in force (K-25 fault tag; K-26 Cradle, Dock, Lamp Room).
- **Round 1.** Writers A, B and C each write `draft_<id>.md` without reading each other: a row per trigger id of
  `script.yml` with a verdict (keep, rewrite, new, cut), the exact words, a delivery note and why. Ids are fixed:
  on Hesper writers renamed triggers and split their own votes. Pools are written half as large again.
- **Round 2.** All three read all drafts and write `vote_<id>.md`: pick A, B, C, merge or cut, the final words, and
  set notes. `tally.py` marks a line agreed when two votes carry the same words.
- **Round 3**, split lines only: two of three wins; a three-way split is the orchestrator's choice.
- **Fact check**, yours, before each batch is recorded: names and rooms against each map's `built.json`, each
  row's state and length, and that no line repeats its map's arrival text.

**Rules for the set**, kept by the voters and, where a machine can, by `check_script.py`:

1. No joke shape more than twice in a stage (the Rind, Firstleaf, Lastleaf, the sun-works) or in a pool, nor more
   than four times in the game. Voters list the shapes, as Hesper's set notes did.
2. Not every line is a quip: a third of the story lines end plain, and a teaching line puts its fact first.
3. Bosses and the finale keep their weight: no joke in `look_down`, the manifest's reading, `eye`, `year`, the
   Husbandman, `night_first`, `dawn_first`; the holotypes get respect.
4. Reactions come after the fact. She is surprised too and never says she knew. The joke is on the ship or on
   herself; one dig at the party's habits a stage.
5. At most 110 characters and 7.0 s; `sprung` lines 40 characters. Sixteen baseline lines are over: cut, or split
   in two. A place, a count or an item's name follows as a text-only line.
6. Nothing above the row's state (triggers file, section 3), no seconds, no count that assumes an order.
7. Kore does not reuse a Hesper turn. Lane S's lines borrow three ("still your problem", "better than it did",
   "I will mind the..."); as deliberate echoes, three may stay.
8. "My makers" at most five times: on Kore the danger is her makers' own work, and that is her thread. In
   third-person text she is "the Lantern", with no pronoun; the user says "her".

### 6.2 Recording, picking, install

Her voice is the same on both planets: ElevenLabs River `SAz9YHcvj6GT2YYXdXww`, `eleven_multilingual_v2`,
stability 0.85, similarity 0.8, three takes; each take treated with a 78 Hz ring modulation (mix 0.13) and a band of
170 to 6,600 Hz. A line is two jobs: `<clip>_take` (`tts`) and `<clip>` (`derived`, `each: true`), which carries
the treatment: the tool applies `ring` only there.

```
L=level_generation/projects/web_world2/kore/lanes/L
python3 $L/tools/gen_jobs.py                   # $L/vo/jobs.yml from script.yml, rows with status agreed
tools/run_elevenlabs.sh plan $L/vo/jobs.yml    # credits, before anything is paid
python3 $L/tools/book.py vo                    # the batch's rows into SPENDING.md, before the run
tools/run_elevenlabs.sh run $L/vo/jobs.yml
tools/run_elevenlabs.sh process $L/vo/jobs.yml
level_generation/sounds/xeen_20261120/work/venv/bin/python $L/tools/pick.py
python3 $L/tools/make_review.py                # output/kore/review/L/index.html
python3 $L/tools/publish.py vo                 # $L/vo/install.yml; the booked rows corrected to what was charged
```

`book.py` and `publish.py` hold `output/kore/locks/spending.lock` for the write. The pick is Hesper's: of the takes
two Whisper models read right and that fit the limit, the driest (least pitch movement) among the unhurried. The
humour is in the words; a take that acts the joke is the cringe the user refused. A beat is a `<break>` in
`prompt`; a misread name is respelt in `prompt`, never in `text`. You cannot hear: the page (every take, the pick
marked) is how the orchestrator and the user do. Hesper's three clips are made in `hh_vo` (edit
`hesper_hive/lanes/VO/tools/script.py`, run `hh_vo/gen_jobs.py`); lane W installs them with the reworded texts.

### 6.3 The ship's voice

A second speaker, shown as `The ship: "<line>"`: twenty short lines (triggers file, H). Cast it in wave 0: three
candidates of different register (a `voice_design` job or library voices, `tools/audio/README.md`) read the
combat design's five ship lines on the test page; the orchestrator chooses at G0. Its treatment is its own, so
the two are never confused: no ring, a public-address band, a short `room`, `loudness_db` matched to her clips.

### 6.4 How lane W receives a line

One entry of `script.yml` a clip: `key` (the baseline's), `class`, `limit`, `text`, `must_keep`, `state`, `needs`,
`until`, `note` (delivery), `prompt`, `sound`, `id`, `wave`, `status` (baseline, agreed, recorded, installed).
`build.py` takes every spoken line's text and sound from it; a key the baseline lacks is a request to lane W. A
text changed after recording falls back to `agreed`; the build refuses it until the clip is made again.

Sound ids are agreed with lane W before the first clip. Its first plan (`lanes/W_INVENTORY.md`, D) gives the
Lantern and the ship 64000 to 64219: the 217 clips need a larger block, and beds and placed loops one of their
own. Monsters have 64300 to 64899, ten a family; hazards, breakables and things 65000 to 65299; music 94001 up.

### 6.5 Music, ambience, sounds

| Kind | Split | Hesper's rate | Kore's plan |
| --- | --- | --- | --- |
| Music | 24,000 | 900 a minute | Eleven loops of two minutes (1,800 a take) and two retakes: 23,400. One track a map or tile set (H-101): the Rind with D01 to D03; Firstleaf; Lastleaf; the glasshouses; the Apiary; Heartwood; the granaries; the Rot; the sun-works; the Husbandman's fight in D14's arena; the turned year on both decks from QBit 121060 |
| Ambience | 4,000 | 165 a take of a 15 s loop | Twelve beds at 1.5 takes (the Rind, each deck before and after the ending, seven tile sets) and ten placed loops of 8 s: 3,850 |
| Sounds | 5,000 | 11 a second, 18 a take | About 140 sounds, one take first, more only after a failed listen: about 3,900 |

Sounds in this order: the Gardeners (thirteen families; nothing in MM6 to MM8 sounds like them), stock whose
`borrow` is another animal, the five missiles, hazards, breaks by material, the tells that are sounds (a panel
scratched from inside, a grate's rattle, the siphon's gurgle, shears under the wind), then things. Tiers are
`pitch` variants of one take. An attack sound is cut to its clip's contact time and levelled against its family.
Targets: outdoor music -21.4 LUFS, dungeons -16.8, a fight -16.0; beds -23 dB RMS. Prompts name no game, film or
artist; music needs `music: true`. Rain and thunder are the weather's own: check what the engine already plays.

### 6.6 What went wrong on Hesper

- 22 lines were recorded flat and early, then all again when the user asked for humour: voice tests first.
- Two clips still said "Cinder Reach" after the map was renamed: fact check at each gate; the build refuses.
- Map status texts replaced her subtitle, and two lines started together: everything through the queue.
- A halfway counter quip was cut by all three writers; ward counts were wrong in any order: rule 6.
- Three music tracks went unplayed after the user's listening page: pilots first, no area switching.
- Tests' waits broke when lines began to queue: lane W waits on `evt.VoiceLinesStarted()`, not on seconds.

## 7. Checks before you say done

- `check_script.py`: every key of `directives.yml` has a row and the reverse; lengths; states; Hesper's turns.
- Every installed clip: Whisper reads its `text`; it fits its limit; it has a `SPENDING.md` row.
- The page shows every take of the batch, and the orchestrator has it for the gate.
- At each gate lane W runs Kore's copy of `vo_lantern_lines.yml`, which you write, and the audio-trace check:
  each line once, its words, a speech sound, none overlapping; three ambushes sprung in a row give at most one
  reaction; no ambush line starts before its open event; each map plays its track and bed.
- Music wraps without a step and sits at its target; no promised name is left for the wave's maps.

## 8. Budget and logging

| Split | Cap | Planned |
| --- | --- | --- |
| The Lantern's and the ship's voice | 45,000 | 33,300 (217 clips; triggers file, section 5) |
| Music | 24,000 | 23,400 |
| Sound effects | 5,000 | 3,900 |
| Ambience | 4,000 | 3,850 |

The ledger and its rules are `PLAN.md` section 4. Each delivery's `jobs.yml` carries its split as `budget:`, and
the tool refuses past it. Run `plan`, then `book.py`, before every `run`.

## 9. Your state file

`lanes/L_STATE.md`, as plan rule 20. Stand-ins to list: lines that play as text with no clip; rows on borrowed
sounds; ambushes on the ship's `standing` line; the library's own clock for the busy queue. Requests open from the
first day, to lane W:

- every key the triggers file marks new, in the baseline;
- the two corrections of plan section 10, item 17 (`no_flight`; a key for the Sun Rail door's reason): lane W
  corrects the baseline, you write the lines;
- whether a death can be told on load (`event.death_wake`).

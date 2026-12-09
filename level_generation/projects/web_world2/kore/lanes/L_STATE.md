# Lane L state (the Lantern and audio)

Kept by lane L's worker (`PLAN.md` rule 20). A new worker can take over from this file alone. Paths are relative to
`level_generation/projects/web_world2/kore/` unless they start at the repository root.

## State

Stint 2 (session openyamm-37, 2026-12-05) **done**, stopped at a clean point: the script's rounds two, three and
four closed over the whole set (**all 217 clips settled: 211 agreed, 6 cut; `check_script.py` 0 errors, 0
warnings**; `lanes/L/FINAL_SCRIPT.md` v1), and the music and bed briefs ready for wave 1's pilots (job files planned
and dry-run booked). **No ElevenLabs spending this stint.** Wave 1's recordings wait for G0 (the user hears
`output/kore/review/L/index.html` first: the ship's voice A, B or C, and whether the Lantern's Kore lines carry
over).

Orchestrator's standing answers (stint 2 prompt): ship lines stay voice-neutral until G0; `budget:` guards at voice
99,000, music 24,000, sounds 18,000, ambience 14,400 (list prices; the real limits are PLAN.md section 4's splits in
charged credits, held by `book.py` against `SPENDING.md`); tone: keep the "Nothing here is on fire" register, cut any
line that explains its own joke, keep reactions short; lane T's `art/look/LOOK.md` is not accepted, so music and bed
moods stay on the concept's `SENSES`.

## Done

### Stint 2: the script

- **Tools** (`lanes/L/tools/`): `tally.py` rewritten: votes are counted by unit (a two-part line voted whole, each
  part with its own delivery; pools and the two Hesper twins as sets; a twin line starts `[key]`; an agreed twin
  takes its row's key, state, class and limit, `needs: 120000`, `twin_of`, and its row gets `unless: 120000`);
  `--round N` reads `vote<N>_*.md` and writes `tally<N>.json` and `ROUND<N+1>.md`; `--self-test` passes; aliases
  `kr_lantern_event_manifest_skipped` and `hh_lantern_way_home_2`. `check_vote.py` (a voter's file against
  script.yml and the set rules; `--round N`). `make_sheet.py` (`ROUND2_SHEET.md`: every clip's facts and the three
  drafts side by side). `tally_text.py` (the text-only table; see below). `apply_rulings.py` (rulings from outside
  the vote, idempotent). `make_final.py` (`FINAL_SCRIPT.md`). `check_script.py`: a Hesper turn is a shared run of
  five words (four flagged "is at the top"); "seconds" means a duration, not "Second ring"; a row's `state_ok`
  names words that are right above its state, with the reason; cut rows are no key request; rows whose key lane W
  has added are reported apart.
- **Round two**: brief `lanes/L/ROUND2_BRIEF.md`; votes `lanes/L/vote_A.md`, `vote_B.md`, `vote_C.md` (each 0 errors
  in `check_vote.py`); `tally.json`. 204 clips agreed; four part 2s cut to one clip (`no_flight`, `break_first`,
  `break_rule`, `sweep_first`); 9 clips in 7 units split.
- **Round three**: brief `lanes/L/ROUND3_BRIEF.md`, `ROUND3.md`; votes `vote3_A/B/C.md` (picks only among round-two
  lines); `tally3.json`: all 9 agreed (`return_b`, `event.handcar`, pools `burst.after_2`, `cells.after_1`,
  `reveal.sprung_1`, `broke.after_1-3`, `regard_dodged_2`). No three-way split: nothing for the orchestrator to choose.
- **Round four**, Hesper's gate line: round two's words ("...at no cost. Coming back to the hive is your own idea.")
  repeated Hesper `beacon_home`'s words and turn, which lane W's condition forbids, so it was reopened; brief
  `lanes/L/GATE_BRIEF.md`, fresh lines `gate_A/B/C.md`, vote `ROUND4.md`, `vote4_A/B/C.md`, `tally4.json`: C's line
  two to one, "The gate ring opens onto your own world and asks nothing for it. I keep looking for the catch."
- **Rulings applied** (`apply_rulings.py`): `event.death_wake` cut (lane W: the on-load hook cannot tell a death; the
  agreed words kept in `cut_words`); `hesper.way_home_2` renamed `hesper.gate_home` / `hh_lantern_gate_home` (lane
  W's baseline already uses that name); `state_ok` on `hail_next_2` ("manifest": the document named, not read),
  `spring_next` and `place.season_lock` ("autumn": said as the Season Lock opens on it), all three voters' reasons;
  15 `new_key` marks off (lane W added those keys); `hold` on the six drop lines (`voice.drop_after`,
  `pool.drop.sprung` 1-2, `pool.drop.after` 1-3) until proofs P4 and P5; `gen_jobs.py --with-held` takes them.
- **Key words for lane W**: `voice.no_flight` (one clip): "Nothing of yours will fly here; something holds us to the
  ice. Fly comes out as Fleet Foot: fast legs." `voice.manifest_skipped`: "This door carries the ship's orders, in
  my makers' hand: replant your world, and clear it first." Ship `standing` / `D01-1`: "Specimen out of its bed."
  Twins: `kr_lantern_twin_known_2` of `directive.leaks`, `kr_lantern_twin_known_1` of `event.gardeners_neutral`.
- **Text-only lines**: the voters labelled rows differently, so they were counted by hand (two of three or more)
  into script.yml `text_changes`: 10 changes (the greeting without a pronoun; topic 51002 titled "Status"; a status
  text before 121001; `status_tending` shown in steps; the gate box without Kore or trees; the Catalogue's hint;
  Winter's Directive named "The Fin Crown" until 121003; `leaks` named "Seal the Leaks"; `standing`;
  `lantern_planted`). `voice.ripe_many` kept. Listed in `FINAL_SCRIPT.md`.
- **The set**: 211 worded clips, 13,626 characters of Kore's (about 18,800 charged for three takes at Hesper's
  rate); "my makers" 3 (`manifest_skipped`, `surprise.D08-1`, `place.limb`); Hesper echoes: "I will mind the
  garden" (`leave_fallow`) and "better than it did" (`sire`); every proper name of the agreed lines is found in the
  baseline (65 names, scanned 2026-12-05). `FINAL_SCRIPT.md` v1 lists every clip by section, the twins, the cuts and
  the text changes.
- **Voice batch 1 prepared** (not booked): `python3 lanes/L/tools/gen_jobs.py --batch 1` writes `vo/jobs.yml`: 98
  Lantern lines, 196 jobs (the six drop lines held; five ship lines left out until the ship is cast); `plan` 19,821
  at list price of the 99,000 guard; `book.py vo --dry-run` would book 12,018; about 9,100 charged at Hesper's rate.
  Regenerate after G0's baseline update and the ship's casting.
- `sound_names.yml` regenerated: 211 voice clips, boss sets with lane W's ids, 40 things (`kr_leak_blast` 65149).

### Stint 2: music and beds (ready to record, no spend)

- `tools/gen_audio_jobs.py` holds every brief: eleven tracks, twelve beds, ten placed loops; Kore's signature in the
  music (a soft clockwork tick like far-off shears, and two glass-bell notes rising a fourth). It writes
  `music/jobs.yml` (`--wave 1`: `kr_music_rind` 94001, -16.8 LUFS; `kr_music_firstleaf` 94002, -21.4 LUFS; the
  Glasshouse 94004 held for G1, `--with-held`) and `amb/jobs.yml` (beds `kr_amb_rind` and `kr_amb_firstleaf` two
  takes each, `kr_amb_rime_alloy`, `kr_amb_glasshouse`; loops leak, Fall snow, halt, bank). `--list` prices every
  wave. `tools/run_elevenlabs.sh plan` runs on both: music 3,600 of 24,000 at list price, ambience 4,880 of 14,400;
  `book.py music|amb --dry-run` books 3,600 and 1,708 inside their splits (about 1,342 charged for the ambience).
- Guards: `common.py` `TOOL_BUDGETS`, written by `dump_jobs` with a comment beside each `budget:` naming the real
  split; `vo/jobs.yml` uses it too.
- `tools/level_music.py`: after `process`, levels each pick to its `target_lufs` (true peak at -1 dBTP or under),
  encodes `out/<id>/<id>_levelled.mp3`, checks the seam, writes `music/install.yml` and `music/levels.log` (tried on
  one of Hesper's tracks in the scratchpad: -16.0 to -16.8 LUFS, seam clean).
- `AUDIO_PLAN.md` updated: the agreed id blocks; lane W's answers (boss sets 65400-65427, `musicAreas` indoors);
  the signature and levels; the leak's loop is a steady hiss and its blast the one-shot `kr_leak_blast` (a loop
  cannot follow the hazard's 6 s blast); section 8 "Wave 1's pilots: ready to record" with the commands and costs.

### Wave 0 (stint 1)

- **L0.1 tools**: `common.py`, `seed_script.py`, `gen_jobs.py`, `book.py` (one `SPENDING.md` row a call before the
  run, under the lock; refuses past a split, stops at four fifths), `publish.py` (a correction row to what was
  charged; `install.yml`), `pick.py` (Whisper small.en and base.en, the clip's limit, the driest unhurried take),
  `check_script.py`, `assign_ids.py`, `make_sound_names.py`, `voice_test.py`, `make_review.py`.
- **L0.2** `script.yml` v0 (217 clips, ids 64000-64213 in lane W's block 64000-64399; Hesper's three rows in
  Hesper's range) and `sound_names.yml` v0.
- **L0.3** `lanes/L/WRITER_BRIEF.md` and round one: `draft_A.md`, `draft_B.md`, `draft_C.md`.
- **L0.4** voice tests (`lanes/L/vo_test/`), page `output/kore/review/L/index.html`: the ship's casting, A Daniel
  (`onwK4e9ZLuTAKqWW03F9`), B Alice (`Xb7hH8MSUJpSbSDYk0k2`), C Bill (`pqHfZKP75CvOlQylNhV4`), five ship lines,
  two takes each, 258 charged; ten round-one Lantern lines beside Hesper clips, 610 charged.
- **L0.5** `AUDIO_PLAN.md`.

## In flight

Nothing.

## Next

1. At G0, once the user has picked the ship's voice: write its `voice_id` into `script.yml` `voices.ship`
   (`gen_jobs.py` then includes the ship rows).
2. After G0's baseline update: rerun `apply_rulings.py` and `check_script.py`; the fact check against each map's
   `built.json` for batch 1 (the Rind, D01, D02, D04, west Firstleaf) as maps land (names, rooms, states; no line
   repeats its map's arrival text); then voice batch 1: `gen_jobs.py --batch 1`, `run_elevenlabs.sh plan`,
   `book.py vo`, `run`, `process`, `pick.py`, `process`, `make_review.py`, `publish.py`. Drop lines only after P4
   and P5 settle (`--with-held`).
3. Hesper's three clips (`hh_lantern_wake` with K-3's words, `hh_lantern_beacon_home`, `hh_lantern_gate_home`) in
   Hesper's `level_generation/sounds/hh_vo/` (edit `hesper_hive/lanes/VO/tools/script.py`, run `hh_vo/gen_jobs.py`;
   book with `book.py --jobs level_generation/sounds/hh_vo/jobs.yml --split voice --tag hh_vo <ids>`); lane W
   installs them.
4. Audio 1 after G0: `AUDIO_PLAN.md` section 8 (music pilots, four beds, four loops), then `level_music.py`,
   `publish.py`; the takes go on the listening page beside the voice batch for G1. Then the wave's sounds (the
   Gardeners of these maps, yeti, mantis, the fault tag, breaks, `kr_leak_blast`, Cradle, handcar, beacon, gate,
   canister, the tells): an `sfx` delivery with `TOOL_BUDGETS['sfx']`.
5. When lane T's look lock is accepted, read the briefs against its section 4 and change where they differ.
6. Kore's copy of Hesper's `tests/vo_lantern_lines.yml` once lane W's library names its calls.

## Requests

- **Orchestrator**: (1) At G0 the user picks the ship's voice (A, B or C) on `output/kore/review/L/index.html`
  and hears the Lantern's carry-over. (2) No three-way split was left for your choice. (3) Lane T's look lock for
  the music and bed moods, when accepted. (4) Your word, after G0, to start batch 1 (about 9,100 charged) and audio
  1 (about 4,950 charged: music 3,600, ambience 1,342).
- **Lane W** (it takes (1) and (2) first in its next stint): (1) the keys still requested: 75 new keys and 3 new
  twins (`kr_lantern_enter_d03_early`, `kr_lantern_winter_early`, `kr_lantern_twin_known_2`), as
  `tools/check_script.py` lists them. (2) `build.py` reads `lanes/L/script.yml` (`kore.lantern.script.v1`): one
  entry a clip by `sound` and `id`; `part` 2 follows part 1 in the same turn (a part with `status: cut` is not
  played: the line is one clip); `twin` rows by `needs`/`unless` (`twin_of` names the row a Hesper twin replaces;
  that row now carries `unless: 120000`); pools by `variant`; `next`, `next_missing`, `next_interrupted` with their
  own sounds; ignore `hold`, `state_ok`, `cut_words` (lane L's). (3) The final words above replace your interim
  words for `no_flight` and `manifest_skipped`; `ship.standing` and `D01-1` become "Specimen out of its bed."; the
  ten `text_changes` in script.yml (greeting, topic 51002, the status texts, the gate box, the Catalogue's hint,
  Winter's Directive's name before 121003, `leaks`' name and text, `lantern_planted`) are yours to apply in
  `directives.yml` and `cradles.md`. (4) Hesper's `gate_home` words: "The gate ring opens onto your own world and
  asks nothing for it. I keep looking for the catch." (5) `event.death_wake` is cut: drop the key if you added it.
- **Lane D**: the Rind's leak placed loop `kr_loop_leak` is a steady hiss; the map Lua plays the new one-shot
  `kr_leak_blast` (65149) at each blast. Place beds and loops by `sound_names.yml`; call `Kore.lantern`,
  `Kore.react`, `Kore.ship` with `script.yml`'s keys.
- **Lane O**: place beds and loops by `sound_names.yml`.
- **Lane C**: each new body's clip lengths and contact times (attack sounds are cut to them), from wave 1.

## Stand-ins

- Every Kore line plays as text through the voice queue (no clip installed yet).
- The ship's lines play as text until the ship is cast and recorded; every Gardener ambush now has its own line
  (the `standing` line is a fallback only).
- Monster families keep their `borrow` (MM6 to MM8 sounds) until Kore's own; borrow families keep it for good.
- No music on any map and no beds until the pilots (after G0).
- Mood words for music and beds: `kore_data.py` `SENSES` and `TILESETS` until lane T's look lock is accepted.
- The busy voice queue: lane W's library keeps its own clock from each clip's length until lane E lands the drop.

## Spent

ElevenLabs, voice split: **868 charged** (stint 1: the ship's casting 258, the ten Lantern lines 610). Stint 2: 0
(only `plan` and `book.py --dry-run`). In `SPENDING.md`: 50 booked rows and two correction rows; lane L's total 868
of the voice split's 45,000; music, sound and ambience splits untouched.

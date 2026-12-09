# The Lantern on Kore: writers' brief (round 1, 2026-12-05)

You are one of three independent writers (A, B, C). The other two get this same brief. In round 2 all three of you
read all three drafts and vote line by line, so write your own draft now without looking for theirs.

Repository: `/home/pjasicek/github/OpenYAMM`. Everything is read-only for you except your own draft file,
`level_generation/projects/web_world2/kore/lanes/L/draft_<your id>.md`. No git commands, no audio, no paid
services, no game runs, no other files. Paths below are relative to `level_generation/projects/web_world2/kore/`
unless they start at the repository root.

## The user's words (verbatim)

On Hesper, where the Lantern's voice was set (2026-11-28):

> "go through the "sounds" e.g. from the beacon or how its called like the quest giver in hesper in the followers,
> and check like if it isnt cringe or something. like the "welcome" sound when going to hesper first, the sound in
> the "web of worlds", and others. what my intention behind it is the voice - should be like ironic/sarcastic
> "funny", like dry humor or like idk how to call it, not to be cringe, companion, can have like sounds for when
> entering dungeons, entering the 2 hesper odm worlds, killing special bosses, completing the quests/special
> objectives etc."

On Kore (ruling K-32, 2026-12-04):

> "I want lantern written in, her 'humor' there, the lines (check hesper if it has some section regarding her), like
> 'on event' and occasionally on some 'surprises' like the monsters surprising player from walls/ceilings ... or like
> some events in general"

And, from the same planning: "in the end, it will be played be real people." The humour is on events and now and
then on a surprise. It is never constant.

## The voice

Hesper set it; Kore keeps it. Read Hesper's finished script first; it is the standard to meet:
`level_generation/projects/hesper_hive/lanes/VO/FINAL_SCRIPT.md` (65 lines, agreed by three writers), with the
writers' set notes in `level_generation/projects/hesper_hive/lanes/VO/vote_A.md` ("Set notes") and the character
notes in `level_generation/projects/hesper_hive/lanes/VO/inventory.md` section 7.

- **Dry, deadpan, ironic, quietly sarcastic.** A companion that has seen too much, not a jester. Understatement, a
  raised eyebrow in words; the humour comes from calm observation of the ship and of the party's habits.
- **Never cringe:** no wink at the player, no modern slang, no "epic", no exclamation marks, no pun for its own sake,
  no fourth-wall jokes about game mechanics, no joke shape repeated. A take that acts a joke is the cringe the user
  refused: the humour is in the words, said flat.
- **A real companion:** she cares in her own way, remembers what the party did, and her humour sits on real stakes.
  The holotypes (the first of every kind) get respect. The ending lands with feeling under the dryness.
- **She is surprised when the party is.** She never says she knew, never warns before a thing happens, never
  explains a surprise before it happens. The joke is on the ship or on herself; one dig at the party's habits a
  stage, no more.

## What the Lantern is, and what Kore is

- An Ancient seeker AI, a small drone of cold blue light, the party's only guide; she issues Directives (one
  sentence, one condition, paid the moment it is met). On Kore she joins at the gate whether or not the party met
  her on Hesper (Hesper's QBit 120000 tells which first line she says). Lore she can draw on: the Ancients seeded
  worlds; the Web of Worlds; the Silence; the Kreegan; Escaton, the Destroyer of MM8 (`kore_data.py` `WEB_FACTS`,
  `CANON`, `WHY_GO`; where `kore_data.py` differs from a baseline file, the baseline is right).
- Kore looks like a frozen moon and is an Ancient nursery ship: a seed vault, hatchery and proving ground, two decks
  of garden under glass (Firstleaf held at spring morning, Lastleaf at autumn afternoon) under a hull of ice (the
  Rind), lit by one lamp on a rail that has not moved since the Silence. Machines (the Gardeners) tend it; the stock
  it grows is every kind of creature, the first of each still kept. It is bound for Enroth with the order "planting
  on arrival": after a Destroyer, a nursery comes to replant, and nobody told it the Destroyer failed. A nursery
  clears the bed before it plants. The party turns its calendar (three Almanacs, then the sun-works) and sets it
  fallow. **On Kore the danger is her makers' own work: that is her thread.**
- Names in force: the fault tag (K-25: the ship's enamel plate with a broken ring and a blinking cyan lamp on
  whatever it means to mend; what wears one breaks, nothing else does); Cradle means only the planting bed (K-26);
  the arrival room is the Dock; D14's first room is the Lamp Room. The names of maps, rooms, bosses and things are in
  `baseline/systems/directives.yml`, `baseline/combat/bosses.md`, `baseline/combat/AMBUSH_TABLE.md`,
  `baseline/world/environment.md`, `baseline/world/dungeons.md` and `baseline/world/outdoor.md`. Use them exactly.
- How the first hour plays, the three new verbs (breaking, ambushes, water) and what she teaches:
  `baseline/systems/progression.md` sections 1, 2.2 and 7. The Cradle words: `baseline/systems/cradles.md`
  section 10.

## What you write to

1. `lanes/L/script.yml`: one entry a clip, 217 in all (197 the Lantern's, 20 the ship's). Each has its fixed id
   (`sound`), its `key`, class (`S` story, `T` teaching, `R` reaction, `ship`), `limit`, the baseline's `text` if it
   has one, `must_keep` (a fact that must stay), `state` (the earliest state it can fire in), `needs`/`unless`/
   `until` (QBits), `not_yet` (what she may not say there), and for ambush lines `moment` (`sprung` or `after`).
   An entry with `status: open` has no words yet: you write them. A baseline line the inventory counts as two clips
   has its whole text on part 1 and an empty part 2: split it (or cut it to one clip and say so).
2. `lanes/L_lantern_triggers.md`: when each row fires, the talk rules (section 2), what she knows state by state
   (section 3), the inventory (section 4) and **sample lines (section 6), which are samples for tone only, not the
   script.** You may keep a sample if it is right, but say so; do not copy them as a set.

## The rules for the set

1. No joke shape more than twice in a stage (the Rind, Firstleaf, Lastleaf, the sun-works) or in a pool, nor more
   than four times in the game. List the shapes you used at the end of your draft.
2. Not every line is a quip: a third of the story lines end plain, and a teaching line puts its fact first.
3. Bosses and the finale keep their weight: no joke in `directive.look_down`, `directive.manifest` (the reading),
   `directive.eye`, `directive.year`, `kill.husbandman`, `voice.night_first`, `voice.dawn_first`; the holotypes get
   respect, at most a dry edge.
4. Reactions come after the fact. She is surprised too and never says she knew. The joke is on the ship or on
   herself; one dig at the party's habits a stage.
5. At most 110 characters and about 7 seconds spoken (the ship: 30 characters, 3.5 s; the Web greeting 6 s). A
   `sprung` line is at most 40 characters. A place, a count or an item's name that varies follows as a text-only
   line, not in the spoken words.
6. Nothing above the row's `state` (triggers file section 3: she cannot say "ship", "hull", "deck", "garden",
   "Gardeners", "Enroth" or "Kore" at S0; she learns the Almanacs at S3; and so on). No numbers of seconds (turn-based
   play) and no count that assumes an order (the Almanacs, leaks and banks fall in any order).
7. Kore does not reuse a Hesper turn. Three deliberate echoes of Hesper may stay ("still your problem", "better than
   it did", "I will mind the..."); no more.
8. "My makers" at most five times in the whole set. In third-person text she is "the Lantern", with no pronoun.
9. The ship (section H of the triggers file) is calm, administrative, horticultural: it never jokes, never threatens,
   never says "you", and calls the party specimens, readers or stock. The humour is in what the Lantern says after.
10. A pool line names no place and no story fact: it can play on any map of its kind. Write every pool half as large
    again as script.yml asks (2 becomes 3, 3 becomes 5, 1 becomes 2): round 2 keeps the best.
11. The words on screen are exactly the words spoken. Write out what is said; a pause is punctuation.

## Two baseline corrections that are yours to word

- `voice.no_flight` names neither "ship" nor "deck": it is said in the Dock at S0, before the party has looked down.
  It must keep: nothing of the party's flies here, and Fly comes out as Fleet Foot.
- `event.manifest_skipped`: the Sun Rail tower's door, when the party reaches it without having read the manifest
  (QBit 121004 not set): the short reason it refuses (read `progression.md` section 2 for the gate and its rule).
  Lane W adds the key; you write the line.

Also check, and fix where you write them: `voice.break_first` and `voice.break_rule` say "the hull" and "the
Gardeners" at S0; `enter.d03` and `directive.winter` name Winter's Almanac, which she learns at S3 (each has an early
twin, `status: open`, for before S3); `voice.return_first` and `voice.return_b` need S1 and S3 (rewrite to hold from
S0, or say which `needs` to add); `voice.leave` promises growing trees to a party that may have planted none;
`directive.banks_first` repeats Hesper's pod line; sixteen baseline lines are over 110 characters.

## Your draft

Write `lanes/L/draft_<your id>.md`. First a short paragraph on your approach. Then one table, one row per clip id of
`script.yml`, in its order, with every id present:

| Clip | Key | Verdict | Line (exact words) | Delivery | Why |
| --- | --- | --- | --- | --- | --- |
| kr_lantern_arrival_known | voice.arrival_known | rewrite | ... | ... | ... |

- **Clip**: the entry's `sound`, exactly. For the extra pool variants continue the numbering
  (`kr_lantern_pool_drop_sprung_3`). Never rename an id.
- **Verdict**: `keep` (the baseline words as they are), `rewrite`, `new` (an open row), `split` (part 1 and part 2
  of a long line: give each part its own row and words), or `cut` (with the reason; for a part 2 you do not need,
  `cut` and "one clip").
- **Line**: the exact words, no quotation marks around them, no pipe character. For `cut`, a dash.
- **Delivery**: pace and tone in a few words, and where a beat falls.
- **Why**: one short reason, including what fact or state check it passes.

Then, after the table:

- **Text-only lines.** Read section I of the triggers file and `lantern` in `directives.yml` (the greeting, the five
  topics and their live texts, the hints, `ripe_one`, `ripe_many`, `leak_plugged`, `sun_rail_shut`). List only those
  you would change, in a table `| Where | Now | New | Why |`. The Cradle boxes are the ship's furniture and stay
  plain.
- **Set notes.** The joke shapes you used and how often, per stage and in the game; the lines that end plain;
  repeated words to watch; "my makers" count.
- **Least sure.** Three to five lines you are least sure of, each with one alternative.

## Answer

Reply in under 150 words: your draft's path, how many clips you kept, rewrote, split, wrote new and cut, and your
own top five lines.

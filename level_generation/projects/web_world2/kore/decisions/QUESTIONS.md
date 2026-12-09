# Kore: questions for the deciders (2026-12-04)

The user chose Kore ("OK I like Kore"), so question 1 is settled and is not reopened. Five independent deciders
rule on the rest. Questions 7 and 8 come from the user's follow-up message, quoted below.

Read first: `level_generation/projects/web_world2/README.md`, `BRIEF.md` and `kore/kore_data.py` (the whole design).
Hesper, the first planet, is described in `devdocs/hesper/README.md`.

## The user's follow-up (verbatim)

> in the end, it will be played be real people. if there will be this "fruit-growing" mechanic, player needs to
> understand and there needs to be a UI for this making stuff ultra simple. if the world (outdoor maps) are meant to
> be like some "outside" and some "inside" - like the garden or what it is - then flying would be an issue, since we
> likely cannot show way too much detail from neighboring map which cant really be acessed (is beyond the map
> bounds), so maybe fleet foot approach here - not sure. saying like gravity is a bitch so we use fleet foot. but
> this is me not reallyunderstanding the outdoor map layout and can be a moot point. [...] dungeons - i would like
> like some more "spacious" rooms compared to hesper I guess (some of the dungeons there felt a bit cramped)

## Questions

**Q2. Night inside the ship.**
- A: No night on either deck until the ending. The lamp is stalled; Firstleaf is always morning, Lastleaf always
  late afternoon. The first night is the reward for finishing.
- B: An ordinary day and night from the start. The lamp runs its rail; only the seasons are stuck.
- C: Held per deck until that deck's Almanac is taken, then that deck runs day and night; the ending turns the
  seasons.

**Q3. When Kore opens.**
- A: With the Web of Worlds itself, like Hesper (any finished MM6, MM7 or MM8 campaign).
- B: Only after Hesper is cleansed.
- C: After the party has reached Hesper at all (its first beacon), not after finishing it.

**Q4. Living grafts.** Hesper added the Implants skill with six sockets (`devdocs/hesper/IMPLANTS_SPEC.md`). Should
Kore add about three implants of its own (Heartwood Graft, Pollinator's Eye, Mycelial Net) as rows in that table?
- A: Yes. B: No. C: Yes, but only as rare optional finds (marked bosses), never on the main line.

**Q5. Dungeon count.** Fourteen as designed, or twelve (dropping the Aviary and the Byre, both small and optional)?
- A: Fourteen. B: Twelve. C: Fourteen in the design, but the two optional ones are the last things built.

**Q6. The tall drawers.** One optional room in the Cold Stacks has drawers "sized for you", hinting that the
peoples were grown on Kore too. The Lantern says one line and nothing more.
- A: Keep as a hint. B: Drop it. C: Make it explicit (the peoples were grown here).

**Q7. Flying.** Firstleaf and Lastleaf are decks enclosed by hull walls on all four sides under a built sky; the
Rind is the open outer hull. MM parties can cast Fly outdoors.
- A: Fly works on Kore as everywhere.
- B: No Fly anywhere on Kore; the party gets a ground-speed boost instead (the user's "fleet foot" idea), with a
  reason in the fiction.
- C: Fly works inside the decks (the walls and the vault contain it) but not on the Rind (thin air), or the
  reverse if you can argue it.
Check what the engine and the map format actually do at map bounds and at height before ruling (party flight
ceiling, the non-walkable border of an outdoor map, how Hesper's outdoor maps close their edges).

**Q8. Operating a Cradle.** The player must understand it at once. Which shape?
- A: No new screen. Click the Cradle, pick a seed from a plain choice list, the tree grows; click a ripe tree and
  pick who eats. The Lantern has a topic that lists every Cradle and its state.
- B: One small dedicated Cradle panel: the seed slot, what the fruit will do, time left, and who eats, plus markers
  for planted and ripe Cradles on the map.
- C: No panel at all: use a seed from the inventory on the Cradle (as items are used on things in MM), and a ripe
  fruit simply drops as an item anyone can eat.
You may combine (for example C for planting and B's map markers) if you say exactly what.

## Answer format (at most 600 words in all)

For each of Q2 to Q8:

    Qn: <letter or stated combination> · confidence high|medium|low
    Why: one or two sentences from your lens.
    Condition: optional, one sentence.

Then "Flags": at most three lines on anything in the design you think will fail for real players or cannot be
built, which nobody asked about.

Rules: read only. Do not edit, create or delete any file, run no git command, no builds, no game runs, no paid
service. Use file reads and searches only.

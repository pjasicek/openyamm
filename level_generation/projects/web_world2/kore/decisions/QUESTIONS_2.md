# Kore: second set of questions for the deciders (2026-12-04)

Kore has a verified baseline and a second revision. The user asked for five deciders on two questions "and any
other questions which might be open", and said: "all need to converge to best solution". So this runs in two
rounds: each decider rules alone, then sees the other four answers and may move. Rule for the best Kore, not for
agreement.

Read first: `level_generation/projects/web_world2/kore/BASELINE.md` (the index and the numbers), `kore/DECISIONS.md`
(rulings K-1 to K-14 are settled and are not reopened, except where a question below names one), and
`kore/baseline/REVISION_2.md` (what the user asked for last, in their own words). The lanes' facts are in
`kore/baseline/world/`, `combat/` and `systems/`: for each question the place to look is given.

## What the user has said that bears on these

> 1) destructible geometry, both outdoor, and indoor - we already support that. 2) likely 2 outdoor maps are
> sufficient (bigger ones), not sure how you imagined this, if it can be sanely adapted. 3) swimmable water - check
> if that makes sense somewhere, even in dungeons. (we already support that). 4) the "surprise" encounters - e.g.
> check verhoffin ruins - like you go and suddenly wall explodes and skeletons from them go after you, or they fall
> through a ceiling. I liked that.

Earlier: "in the end, it will be played be real people ... there needs to be a UI for this making stuff ultra
simple"; "dungeons - i would like like some more 'spacious' rooms compared to hesper"; a new skill or slot is
unwanted if it convolutes the game.

## Questions

**Q1. Outdoor destructibles.** The engine has `OutdoorDestructible`, but an ordinary outdoor map refuses to load it,
it runs no event when something breaks, and Map Studio cannot place it (`world/ENGINE_WORK.md` W-9, medium: several
days of engine and Studio work). Until then the 43 breakables on the two decks (hedge panels, glasshouse panes,
piers, silo walls, fence panels, sensor posts, hung hives and pods: `world/breakables.yml` maps `first` and `last`)
are stationary monster rows or faces that are shot down, which play today.
- A: Do W-9 in slice 1, so the first deck is built with real breakables.
- B: Do W-9 before slice 2 (lane W's recommendation): slice 1 proves the decks with fixture rows, then they are
  converted.
- C: Do not do W-9: fixture rows for good.

**Q2. The two outdoor maps.** The user asked for two outdoor maps, "bigger ones", if it can be sanely adapted.
Revision 2 made Firstleaf and Lastleaf the two outdoor maps and turned the Rind (the icy hull, the arrival, the look
down through the Skylight) into an open-sky indoor map of eleven rooms (`world/dungeons.yml` R00, `world/CHANGES.md`
revision 2).
- A: Keep revision 2: two decks outdoors, the Rind as an indoor arrival map.
- B: The Rind as one outdoor map and one merged garden map as the other. One map has one sun direction and one
  lighting bake, so "always morning on one deck, always late afternoon on the other, from one stalled lamp" is lost
  or faked.
- C: Something else you can show is better (say exactly what).

**Q3. "Bigger ones."** Both decks use the full 160-cell outdoor grid, as Hesper's maps do (113 walkable cells a
side, about 70 seconds across at a run). The format allows a side of up to 256 cells; no map that size has ever
been built, baked or measured (`world/CHANGES.md` revision 2, `world/outdoor.md` "The format, checked").
- A: Stay at 160. "Bigger" is met by two full-size decks that are denser than Hesper's maps.
- B: Grow the decks (say to what side) and accept the unknowns in building, baking, frame rate and walking time.
- C: Stay at 160 for slice 1 and measure one larger test map before deciding for the second deck.

**Q4. Swimming outdoors.** Swimmable, diveable water exists only on indoor maps; outdoor scenes take no water
volumes and outdoor swimming was declined once before (`devdocs/mm9_rework/MM9_WATER_SWIMMING_DESIGN.md`). All three
places the party dives are indoors (the Thawed's pool on the Rind, the Glasshouse's lily tank, the Sunken Terraces).
The Lilymere and the Sluice on Firstleaf and the paddies on Lastleaf are shallow.
- A: Leave it: diving is an indoor thing on Kore.
- B: Add outdoor water volumes so the Lilymere can be swum and dived (new engine work; estimate it).
- C: No engine work, but give the Lilymere a dive by other means (for example a flooded grotto under it as a small
  indoor map reached from the lake).

**Q5. If the ceiling drop fails its proof.** Eleven of the 41 ambushes drop monsters through a breakable slab
(`combat/AMBUSH_TABLE.md`, kind "drop"). The engine breaks slabs and drops whatever stands on them, but nobody has
combined the two on a Map Studio map; slice 1 proves it in the Lock. If the proof fails:
- A: Build W-11 (Studio: a breakable slab in a hole between two rooms, medium).
- B: The eleven become other kinds that are proven (bursts, hatches, cells), keeping their rooms and tells.
- C: Fake the fall: the slab breaks and the monsters are placed in mid-air under it.

**Q6. Small engine and Studio items: in or out?** Rule on each, one word and a clause.
- W-7: Studio writes a water surface tied to a mover (small to medium). Without it the Sunken Terraces' water
  steps instead of rising and its flood ambush is weaker.
- W-10: Studio gets a `dormant` key for monsters and a box trigger (small). Without it, waiting monsters are
  `hidden` (not drawn) and proximity is a ring of plates.
- S-4: a title and a picture on an event's choice box (small): "Cradle" and a picture of the bed over the buttons.
- S-8: a world may add reagents (small). Without it Kore's four herbs give two of Enroth's best when picked.
- S-10: a third death point (small). Without it a death on Lastleaf wakes the party on Firstleaf.
- S-12: a second map pin glyph (small), so a ripe Cradle looks different from a planted one.
- E-1: a monster where a missile lands (small): the Sower's seed pod roots where it falls.
- E-3: `onChargeEnd` for actor scripts (small): the First Bull's pillars and Old Share's fuel cells.

**Q7. A lone character.** Kills are shared and a Directive pays each member, so a solo run earns about 81 % of
what it would on Hesper (`systems/REVIEW.md` revision 2, `combat/TOTALS.md`).
- A: Accept it. B: Scale Directive experience up for small parties. C: Shift reward from Directives to kills until
  a solo run is within a tenth.

**Q8. Hesper and the two rules Kore added.** On Kore the gate ring or a lit beacon lamp sends the party home
without spell points, and a rest on either deck costs no food (`systems/progression.md` section 4). Hesper has
neither. A party that learns them on Kore will look for them on Hesper.
- A: Leave Hesper as it is. B: Give Hesper both. C: Give Hesper the way home only. D: Remove both from Kore.

**Q9. The first griffin.** The concept painted it with four wings; the body audit kept two, because a second wing
pair is medium model and rig work (`combat/abilities.md` section 2).
- A: Two wings. B: Four wings, as the holotype of its kind deserves.

**Q10. Anything else.** Name at most two further questions you think are open and would change what gets built,
each with your ruling. If you think none is, say "none".

## Answer format (at most 650 words)

For Q1 to Q9:

    Qn: <letter, or the stated combination> · confidence high|medium|low
    Why: one or two sentences from your lens, naming a file where a fact matters.
    Condition: optional, one sentence.

Q6 takes one line per item: `W-7: in|out, <clause>`.

Rules: read only. Do not edit, create or delete any file, run no git command, no builds, no game runs, no paid
service.

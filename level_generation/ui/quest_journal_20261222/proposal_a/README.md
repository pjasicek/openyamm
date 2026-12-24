# A: The Ledger

One page, two panes. Left (446 px): the land's quests under the places where they are given, one line each with a status
glyph. Right (499 px): the picked quest in full, with the people, the pay and a map that opens large.

## The request, point by point

| Asked | Here |
| --- | --- |
| List per location | Headings per outdoor map, with done/total and a brass progress line. The party's place first, then places with open quests, then the rest by name. Places with nothing open start folded. |
| "???" for quests not taken | Default (`spoilers=rows`): one "???" each, three to a line because they have nothing else to say. `count`: one line per place. `hint`: the detail names the house and marks it, never the quest or the giver. |
| Finished / in progress | Ringed gold `?` = ready, plain grey `?` = in progress, check = done, cross = can no longer be done, ring = not met. |
| Description and map on click | Text, who gave it, who takes it (a click on either moves the map), what to bring, what it pays, what the giver said, the quest before and after, the small map. |
| Per continent | Land tabs with done/total; a gold `?` marks a land with something to hand in. While searching they show the hits per land. |
| From data | Everything is read from the shared kit; only chains and exclusive pairs are listed in `ledger.js`. |

## The hard cases

- **Unmet quests** never match a search. In `rows` and `count` the detail shows the place's tally and its map without a
  marker. Unmet quests without a known place are always one counted line.
- **Closed quests** give the reason and link to what was chosen instead. They do not count in the total, so a place can
  reach 12/12. The Done filter includes them.
- **Long titles** wrap to a second line, never cut. `long=1` stretches names and labels by about 30 %. Tabs and filters
  drop one font size together when a label does not fit.
- **No title:** the first sentence of the journal text, cut at a word.
- **Chedian:** its 144 rows are journal steps; rows with the same title are one quest, which leaves 84. The
  kit names their people and towns (from MM9's `quest_interactions.yml`) but has no maps for them.
- **Nobody known to end it:** the pane leaves that person out.
- **No place known:** the pane names the people and shows the region's map unmarked, or no map at all.
- The nine "Prices" rows are folded into quest 1140 as "Not yet settled: ...". Xeen and Shared have no tab here
  (`land=Xeen` and `land=Shared` still open).

## Use

- **Mouse:** click, wheel, drag the brass bar; the wheel zooms the large map and dragging moves it.
- **Keyboard:** Up/Down lines, Left/Right between "???" or fold and unfold, PgUp/PgDn places, Enter map, `/` search,
  `[` `]` lands, Esc back.
- **Gamepad (proposed):** D-pad as the arrows, LB/RB lands, LT/RT places, A map, X what was said, Y filter, B back.
- **Touch:** rows are 40 px, headings 44 px, buttons 46 px or more.

## Native work

- **Code:** a quest page beside the trainer finder, sharing its tabs, search and map view. New: a clipped list with rows
  of variable height, folding and a scroll bar, the detail pane, the status glyphs.
- **`journal.yml`:** the quest page's viewport, both panes; Previous/Next go.
- **Data:** a generated `quest_places.txt` (giver, hand-in, place, needs, pay), a `Title` column, columns for "follows"
  and "excludes".
- **Save:** per quest, met / done / closed, set when its QBit changes. Old saves infer what they can.

## Weaknesses

- Quests are listed where they are *given*. One to be handed in here but given elsewhere is not under "Here"; a search
  for the town finds it.
- Every heading shows how many quests a place holds, a mild spoiler even in `count`.
- With two people, needs, pay and a chain, the small map shrinks to a strip about 200 px high.
- "What was said" is behind an icon button and may be missed.
- Place order changes as quests open and close.
- A quest without people, place or chain leaves the right pane mostly empty.

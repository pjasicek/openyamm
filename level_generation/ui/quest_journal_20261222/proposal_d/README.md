# D: The Book with Ledger and Atlas

A cross of the three proposals on the base of C. Parameters beyond the brief: `view=now|log`,
`filter=all|ready|active|done|unknown` (with `view=log`), `tabs=7`, `quest=<id>`, `long=1`, `words=1`, `note=1`.

**What comes from where**

- *C, the open book*: the two-page spread, To do and Quest log, the entry with the giver's speech (folded since the user's review), the story chain and the
  either/or pairs, the bookmark ribbon, the player's note, the map that unfolds over both pages.
- *A, the ledger*: land tabs over the full width with done/total and a gold `?` when something is ready there, the ringed
  ready mark, status filters, and place headings with a brass line and done/total. Closed quests do not count.
- *B, the atlas*: every known quest of the region on the unfolded map; quests at one door share a plate with a number, and
  clicking it again steps through them. A strip names the chosen quest and its person.
- *New here*: the search well sits in the left page. The map on the right page is as wide as the page and as high as
  the text leaves; a quest without a mark shows its region, and a page without any map ends in an ornament. Plates that would
  cover each other move off their door, with a thin line back. "???" stand five to a line; over 30 in one place become
  one line. Seven tabs fit with their numbers in the smaller type; if they did not, the numbers would go.

Keys: as in C, plus F for the next filter. Pad and touch are not tested.

**Native work**

- As in C: a page like `game/ui/GameplayJournalTrainers.cpp`, a generated quest table (giver, words, places), a `Title`
  column in `quests.txt`, chains from the event scripts with a reviewed list of choices, and a new SaveVersion for taken,
  done, bookmark and note.
- The right page is one column: title, status, the quest's sentence, a row per person (portrait, name, place), the map,
  reward, story and note. The map takes the height the rest leaves, 120 to 230 logical units, so the text has to be
  measured first. The giver's speech is folded; "Speech" in the giver's row unfolds it above the map.
- All sizes in `book.css` are logical units (page 518 x 456; stage pixels are 1.875 times that).

**Weaknesses**

- It has the most to learn of the four: tabs, two views, five filters, search and an unfolding map.
- The filters are marks without words; their names appear in the foot of the page only when pointed at or chosen.
- The log shows seven to nine rows at a time with one place open, because search and filters take two lines above it.
- A gold `?` on a place heading means a quest *given* there is ready; it may be handed in elsewhere (To do says where).
- With many quests in one town, plates stand beside their doors. Zooming in brings them back.
- The four quests of no land show only under the Shared tab (`tabs=7`).
- Chedian and Xeen have no positions in the data, so their pages have no map.
- The bookmark and note on quest 68 are samples; notes last until the page reloads.

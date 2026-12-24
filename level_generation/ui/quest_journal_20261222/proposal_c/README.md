# C: The Open Book

The journal is a two-page spread. The left page opens on **To do**: quests ready to hand in, bookmarked ones, then the
open ones under the place the party must go to, its own region first. **Quest log** turns the same page to the full list per
location. The right page is the selected quest as an entry: journal sentence, the giver's words and face, where to hand it
in with a map, reward, story before and after, the player's note.

**The request**

- *List per location, "???", finished, in progress*: Quest log. Each location folds and shows "done 4 / 16". Marks: gold
  `?` ready, grey `?` open, tick done, cross and strike closed, empty lozenge not met.
- *Description and place on click*: right page. The small map marks the hand-in; "Given by" switches it to the giver; a
  click unfolds it over both pages (zoom, drag).
- *Per continent*: tabs, each with its number of ready quests. *Generated*: everything but titles, chains and choices is.
- *Own notes (OY-56)*: a red ribbon bookmarks a quest, a two-line note sits at the foot of its entry. *OY-1004*: the log.

**Cases**

- *Unmet*: `rows` one "???" each, five on a line (over 20 in one place become one line with their number), `count` one line per place, `hint` adds
  the house, town and map, never the person. Search never matches an unmet quest; a chain shows one "???" ahead.
- *Done*: log only, with "Received" and the story. *Closed*: names the side the party took.
- *Long titles* wrap in rows and entry (`long=1` stretches all text 30 %). *No title*: the sentence's first 44 characters.
- *144 rows in Chedian*: steps that share a title fold into one quest (89 left), under the city or dungeon
  of its giver, else of its hand-in. Locations fold, headings stay in view. MM9 people have a map name but no position.
- *No place*: names without a map; such quests sit last, under "Place not recorded". The four "Shared" ones follow in "Any
  land", outside the totals. Xeen's tab is hidden (`land=Xeen` shows it).

**Use.** Mouse: click, wheel, drag. Keys: Up/Down rows, Left/Right or Tab pages (on a heading they fold, among "???" they step), `[` `]` lands,
Enter map, B bookmark, N note, R all the words, / search. Pad (proposed): D-pad the same, LB/RB lands, A map, X bookmark,
Y note with the on-screen keyboard. Touch: all rows and buttons are at least 40 px.

**Native work**

- *Code*: a page like `game/ui/GameplayJournalTrainers.cpp` (its tabs, search, map and pin are reusable), plus scrolling,
  a text box that cuts at a word, and a note field. `journal.yml`: one 518 x 456 area; Previous/Next go on this page.
- *Data*: a generated quest table (giver, words, hand-in, places) and a `Title` column in `quests.txt`.
- *Save*: per quest "taken" and "done", bookmark, note: a new SaveVersion. Old saves infer some done quests.
- *Chains*, from the event scripts (I ran both rules over MM6-MM8): an event that clears quest A and sets quest B gives
  51 pairs (85 > 3, 9 > 284, 25 > 13); an event that clears A and hands its NPC the topic that sets B gives 33 more
  (3 > 9, 11 > 25). Both need a filter: branches of one event read as links (284 > 9), and some pairs run both ways.
  *Choices*: two quests that one event clears together are candidates (14/15, 16/17, 31/33), but so are a quest and its
  sub-quest, so a short reviewed list is safer. Here only one chain (85 > 3 > 9 > 284 > 11 > 25 > 13) and those pairs are
  hard-coded.

**Weaknesses**

- Two pages in 971 px are tight: 34 characters a row, and the speech is cut to about 5-10 lines with "Read on".
- Two views of one page must be learned; the collector is always one key away from his list.
- "Where to go" is the hand-in, not the dungeon in between: the game does not know that, and players may expect it.
- Rewards are shown before the quest is done; that may be a spoiler. Quests without giver or hand-in leave a bare page.
- The review save's bookmark and note (quest 68) are mine, and notes last only until the page reloads.

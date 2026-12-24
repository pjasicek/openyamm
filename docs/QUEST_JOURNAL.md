# The journal's Quests page

The Quests page is a book of two leaves: what to do now or every quest by place on the left, the chosen quest on the
right. Design: mockup D of [the study](../level_generation/ui/quest_journal_20261222/README.md), approved 2026-12-22.
It covers the player requests OY-56 (open and completed quests apart, own notes) and OY-1004 (a completion log by
place).

## A quest's state

Nothing sets a quest's state; it is read from what the game already keeps:

- `quests.txt` says when a quest stands in the journal (`JournalQuestTable::isVisible`): then it is **open**, or
  **ready** when its hand-in would take it now (the same checks as the [quest markers](QUEST_MARKERS.md)).
- `CampaignState::clearedQuestBits()` remembers every quest bit that was set once and is clear now, with the topic
  event that cleared it. A quest that stood in the journal and does no more is **done**, or **closed** when the event
  that cleared it is one that drops this quest for another (`closed by` below: allying with the Temple of the Sun
  clears the Necromancers' quest too).
- A quest that never stood in the journal is **not met**: `???`.

Because the save holds the bare fact (which event cleared the bit) and the tables hold its meaning, a corrected table
also corrects the games already played. When a game saved before the bits were remembered (`questHistoryUntracked`) is
loaded, `rememberFinishedQuests` records the quests whose traces it finds as done: an award or a quest bit their hand-in
gives. That happens at the load, not on the page, because in co-op only the host's party has the awards.

Several rows of `quests.txt` that are steps of one quest (most of MM9's) are one quest in the journal, shown at the
step that stands now. The people and places are that step's own. Between two steps nothing stands; `waits` (below) keeps
the quest open there.

## The page

`game/ui/GameplayJournalQuests.{h,cpp}` lays the page out in the `JournalQuestPage` area; one pass over the layout
serves drawing and the pointer. The page's state (`JournalQuestPageState`) lasts while the journal is open.

- **Land tabs**: one per continent card and Shared, with done and total quests, and the gold `?` where one can be
  handed in. When the row gets too long the numbers go first.
- **To do**: ready quests, bookmarked ones, then the open ones by the place to go to, the party's place first.
- **Quest log**: every quest by the place it begins in, with five filters. The numbers leave closed quests out.
- **Search**: title, text, note, people and places of the quests the party knows, on every tab and in every state. It
  never finds an unmet quest.
- **The entry**: title, state, text, who takes and who gave the quest (a press shows that one on the map), the giver's
  own words folded under "Speech", the map, the items to bring and the pay, the story chain up to the next quest, the
  other side of a choice, and the player's note. The bookmark ribbon hangs at the top right; a scrolled entry keeps its
  title beside it.
- **The map** unfolds over both leaves: zoom, drag, and a plate at every door with quests the party knows.
- **Pay** goes through the ruleset (`ExperienceRules::eventExperiencePreview`, `questGoldBonus`): MAW scales it by the
  party's levels, so a finished quest there does not say what it paid.
- **Keys**: Up, Down, Page Up, Page Down, Home and End choose; Left and Right change the view or fold a place; `/` goes
  to the search; Enter unfolds the map, plus and minus zoom it; Escape closes what is open on the page, then the
  journal.

Bookmarks and notes (`Party::questMark`) are the player's own: saved with the party, not shared in co-op.

**Settings > Interface > Unmet quests** (`unmet_quests`) says how much the page tells of quests not met yet:
`rows` (a `???` each, with the place), `hint` (also the door to ask at) or `count` (one number per place).

## Where the data comes from

There is no quest table besides `quests.txt`. The page reads what the game already runs on:

| Shown | Source |
| --- | --- |
| Text, when it stands | `quests.txt` |
| Who gives and takes a quest | the row's `Given by` and `Turn in to`; without them, the NPC whose `npc.txt` topic sets or clears the quest bit |
| Name, portrait, house | `npc.txt`, `house_data.txt` |
| The giver's words, gold and experience | the global topic events (`QuestScriptIndex`: `Global.lua` with its overlays, the worlds' `events/common` scripts) and the mods' own topics; else the row's `pays`. MM9: its dialogue, only while the party is in MM9 (the table is that world's) |
| Items to bring | the hand-in's `questHandIns` metadata ([quest markers](QUEST_MARKERS.md)), else the row's `needs` |
| Title, places, story links | the optional columns of `quests.txt` |

### The optional columns of `quests.txt`

After `Author`, in every world's quest table (MM9's is `quests_overlay.txt`) and in a mod's
[quests table](modding/TABLES.md). Every one may be empty or missing. They are read when the game loads, so a filled in
or corrected cell also shows in games already played.

| Column | Meaning | Without it |
| --- | --- | --- |
| Title | A short English title. Rows of one owner (and one mod) with one title are the steps of one quest; such a row that shows until its own bit is set only reports progress (Enroth's stable prices). `-`: no quest at all | The text's first line when it stands above a body (MM9), else the text's start |
| Given by | An `npc.txt` number, or a name for a person without a row there (MM9). Several with `;` between | By topic, as above |
| Given in | The map file whose region lists the quest | "Location unknown"; listed only once the party has met it, never as `???` |
| Turn in to | As Given by | By topic |
| Turn-in map | The map file with the turn-in spot. Several people in different places: one map each, with `;` between, in the order of Turn in to | "Turn-in location unknown" |
| Turn-in X, Y | The spot on that map, in world coordinates; both or neither. With `;` between, one for each person | No mark on the map |
| Turn-in Z | The height, where an indoor map has several floors | 0 |
| Links | Clauses with `;` between, below | |

The page shows a mod's own outdoor map by its `<mod>_<map>` minimap picture ([Maps](modding/MAPS.md)).

For somebody inside a dungeon or castle the turn-in spot is its entrance on the outdoor map.

| Link | Meaning |
| --- | --- |
| `after 85` | The quest before this one in a story chain |
| `with 24 25` | Quests given together with this one (the alliances) |
| `either 33` | The quest this one closes, and that closes this one |
| `closed by 49 0` | Topic events that clear this quest without completing it; 0 for a map's script |
| `done q21 a8` | Quest bits (`q`) and awards (`a`) only a finished quest leaves: how a game saved before 3.30 tells it is done, and what ends a `waits`. With a `closed by` the bits alone tell done from closed, as one event may do either |
| `needs q12 !q13 i741*4` | What the hand-in takes, where its script's metadata does not say (Xeen): bits set or not set, items carried |
| `waits` | A step whose end only starts a wait for the next one: the quest stays open until a later step stands or its `done` is found |
| `finished` | A line that says the quest is over (a mod's last journal line): the quest is done while it stands. A quest whose first line is such a one is a deed: it is listed once done, never as `???` |
| `pays g1500 x35000` | Gold and experience for each member, where the script pays through a helper that the index cannot read |

A quest of a mod has no owner: it is listed on the tab of its Given in map's continent, else under Shared.

A malformed cell fails the load with its row; a mod's is reported under the mod's name. Xeen's and Hesper's columns are written by their world builders, from
`assets_dev/worlds/xeen/source/quest_pages.yml` and `land:` in Hesper's `source/directives.yml`;
`generate_mm9_quest_overlay.py` keeps the columns of the installed MM9 overlay and fails when a quest that has some is
gone.

Tests: `tests/QuestJournalTests.cpp`; the page itself is checked with the tours in
`level_generation/ui/quest_journal_20261222/native/`.

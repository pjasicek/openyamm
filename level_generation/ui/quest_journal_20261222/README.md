# Quest journal: design study (22 December 2026, D approved and built)

Built natively as mockup D on 2026-12-22: [the Quests page](../../../docs/QUEST_JOURNAL.md), captures in
`native/images/`. The user decided against generated quest tables: the page reads optional columns of `quests.txt` and the
loaded scripts, so what this study says about a `quest_places` table below is history.

Mockups A, B and C for the journal's Quests page, and D, their cross: every quest per land and location with its status, "???" for the ones not
met yet, and on a click the description, the people and the place on the map. Asked for by the user on 2026-12-22;
players asked for it in OY-56 (active and completed split, own notes) and OY-1004 (completion log by location).

Open `viewer.html` through a local web server. Brief of the study: [BRIEF.md](BRIEF.md).

| | Idea | Best at | Weakest at |
| --- | --- | --- | --- |
| **[D, the cross](proposal_d/README.md)** | C's book, with A's land tabs, filters and progress lines and B's region map with every known quest as a pin | Everyday use and completion on one page | The most to learn; filters are glyphs with counts |
| [A, The Ledger](proposal_a/README.md) | List by location on the left, the picked quest on the right | Completion per place; closest to the request | "What now" across the land; quests are listed where they are given |
| [B, The Atlas](proposal_b/README.md) | Region thumbnails, the region's map with quest pins, list and text around it | Seeing where to go; several quests in one town | Narrow list, much on the screen, MM9 has no map images here |
| [C, The Open Book](proposal_c/README.md) | "To do" (ready, bookmarked, open by destination) and "Quest log" (per location) as two tabs; the quest as a journal entry | Everyday use; also has bookmarks and own notes (OY-56) | Long speeches are cut; most native work in the right page |

## Today

`GameplayPartyOverlayRenderer.cpp` (`buildCurrentQuestTexts`, the Quests branch) stacks the sentences of the quests whose
QBit conditions hold, per land, and pages them. No status, title, giver, place or history.

## Can it be generated from data? Mostly yes

`shared/scripts/build_quests.py` is the prototype (10 seconds, reads only). It joins `quests.txt`, the `questHandIns`
metadata and QBit writes in the event scripts, `npc.txt`, `house_data.txt` and the door finder of
`tools/trainer_places.py`:

| Land | Quests | Giver known | on a map | Hand-in person known | on a map |
| --- | --- | --- | --- | --- | --- |
| Jadame | 71 | 60, and 7 given by a map event | 59 | 65 | 65 |
| Antagarich | 77 | 64, and 13 by a map event | 60 | 73 | 67 |
| Enroth | 61 (9 are progress lines) | 50, and 1 by a map event | 42 | 50 | 41 |
| Chedian | 144 journal steps, about 85 quests | 107 | not placed in the study | 101 | not placed in the study |
| Xeen | 122 | not read in the study | | not read in the study | |

What a native version needs besides the page itself:

- **History in the save**: when a quest's QBit is set and cleared (planned for OY-56). Old saves can only infer it.
  Done and closed need telling apart: an event that clears several quests completes one and drops the others.
- **A generated `quest_places` table**, like `trainer_places.txt`, with a staleness test and a short list of reviewed
  corrections (which person ends a quest whose event clears several).
- **Titles**: MM6-MM8 quests are sentences without titles. The 209 titles in `shared/data/titles_and_fixture.txt` are
  drafts for the mockups; the game would need a `Title` column and its translations. Without them a list falls back to
  the first words of the sentence.
- Not in the data: objectives in the middle of a quest (which dungeon, how many are left).

## Files

`shared/scripts/build_quests.py` (data), `build_kit.py` (fixture, maps, portraits, art), `capture.py` (previews, also
reports script errors and missing files), `sheet.py` (contact sheets); `viewer_build.py` (viewer manifest, captures and
the `publish/` copy). The states in the review save are invented; quests, people and places are the game's own.

# Phase 5: Arcane guild houses, teachers and MM9 trainers (brief)

Read first: [plan](../ARCANE_IMPLEMENTATION.md) (phase 1 status: the `ArcaneMagic` skill, the "Arcane Guild" house
type in code, the Arcane books and the new `house_rules.txt` "Spellbook shops" rule ids), [code map](CODE_MAP.md)
section "Houses, guilds, teachers", study [section 9](../SPELLBOOK_EXPANSION_STUDY.md) ("Teacher houses and solo
rules": the accepted teacher list), `level_generation/projects/arcane_guilds/README.md` (the buildings and maps),
AGENTS.md (no git add/commit/stash/reset; simple shell commands; scripts for multi-step work; never edit generated
map Lua: use overlays; MM9 generated files only through their generators). Other sessions have uncommitted work in
the tree (`house_data.txt` among them): exact in-place edits only.

## Guild houses

Five rows in `assets_dev/engine/data_tables/house_data.txt` (ids 1608-1612; check they are still free) and matching
`house_animations.txt` rows, type `Arcane Guild`:

| Id | Map (map_stats) | Name | Spellbook rule | Interior |
|---|---|---|---|---|
| 1608 | 151 New Sorpigal | Initiate Guild of the Arcane | the phase-1 rule up to spell 7 | `arc6int` |
| 1609 | 144 Free Haven | Adept Guild of the Arcane | the rule up to 11 | `arc6int` |
| 1610 | 63 Harmondale | Initiate Guild of the Arcane | up to 7 | `arc7int` |
| 1611 | 67 the Bracada Desert | Master Guild of the Arcane | up to 11 | `arc7int` |
| 1612 | 2 Ravenshore | The Arcane Guild | up to 11 | `arc8int` |

- Interiors: `level_generation/projects/arcane_guilds/interiors/out/<name>.ogv` (460x344 Theora loops made from Codex
  art, `README` there) installed as `assets_dev/worlds/<mm6|mm7|mm8>/videos/Houses/<name>.ogv`, with new
  `house_movies.txt` rows (picture ids after the last used) the house rows point at. The MM6 interior shows its seated
  master like the MM6 guild videos.
- Proprietors (columns 6-8): a guildmaster name and title per house, a portrait from the house's own world
  (`assets_dev/worlds/<w>/icons_x2/npcNNNN.png`; `level_generation/projects/arcane_guilds/tools/portrait_sheet.py`
  makes contact sheets with use counts). Pick robed, scholarly faces; avoid portraits of story characters.
- Hours, price multipliers, restock: like the same town's other guilds. No membership requirement.
- Learning the skill in the guild: the house type's taught skills (phase 1: `ArcaneMagic`, `Learning`).

## Teachers (new NPCs, one skill topic set each, like every MM teacher)

| World | Mastery | House | Notes |
|---|---|---|---|
| MM6 | Expert | 1228, New Sorpigal (Isao Magistrus, Expert Fire, lives there) | a new woman, second resident, portrait `0320` (chosen by the orchestrator) |
| MM6 | Expert | 1241, Eel Infested Waters (oute1 door event 51, empty) | |
| MM6 | Master and Grandmaster | 1386, Paradise Valley (outa2 ev 63, empty); moved 2026-12-08 to Silver Cove, new house 1613 (ARCANE_IMPLEMENTATION.md) | one teacher with both topics |
| MM7 | Expert | 1105 Bowes Residence, Harmondale (residents 588, 591) | third resident |
| MM7 | Expert | 1119 Benson Residence, the Bracada Desert (504) | second resident |
| MM7 | Master | 932 Eversmyle Residence, Steadwick (603) | second resident |
| MM7 | Grandmaster | the School of Sorcery (`7d14.blv`) entrance hall, friendly part (sectors 13-14) | a map actor like the receptionist Eric Swarrel (NPC 620, `7d14.scene.yml` npc_id actor): find the correct way to add an actor to an MM7 map (an overlay scene if the scene file is generated; check how the scene file is produced first) |
| MM8 | Expert | 900 the Hostel, Ravenshore (empty; locked while QBit 57) | |
| MM8 | Expert | 879 Aislen's House, Dagger Wound (Aislen, quest giver) | second resident |
| MM8 | Master | 594 House of Benefice, Shadowspire (Benefice) | second resident |
| MM8 | Grandmaster | 533 Greydawn Residence, Alvar (Myles Greydawn) | second resident |

- Rows: `npc.txt` (new ids after the highest; name, portrait from the world's own set, house, profession as other
  teachers, topics), `teacher_topics.txt` (new topic ids after the highest used, never 300-416 or the reserved MAW
  10001-10099, Xeen 40000+, Hesper 50000+; SkillId `ArcaneMagic` (or its number), mastery, text id, gold and skill
  requirements like the Light/Dark teachers of the same mastery and world), `npc_topic.txt` titles and
  `npc_topic_text.txt` texts (new ids after the highest), `teacher_autonotes.txt`, `teacher_ledger.yml` if it needs
  an entry per skill, then regenerate `trainer_places.txt` with `python3 -I tools/trainer_places.py` (and its
  `--check`). Teacher speech in each world's voice, short, like its neighbours' texts; English only (tables stay
  English).
- Names: invent fitting names (MM6/MM7/MM8 naming style: first and last name), none of an existing NPC.
- Requirements: as the same world's teachers of the same mastery (MM6's combined Master/Grandmaster teacher carries
  both topics with their own requirements).

## MM9

- `tools/mm9_import_discovery/generate_mm9_skill_trainers.py`: Arcane taught by the Elemental trainers
  (`ADDED_SKILLS["Elemental"]`, `TRAINABLE_SKILLS`), regenerate `worlds/mm9/data_tables/skill_trainers.txt` with the
  generator (never by hand), check MM9 trainer tests and `tools/mm9_import_discovery/check_mm9_map_lua.py` if it covers
  trainers. MM9 spellbook vendors: follow what phase 1 decided for `vendors.txt` `magic_school`.

## Not in this phase

The guild door events on the five town maps are installed by the orchestrator with the arcane_guilds map scripts
(`maps/placements.yml` gets `house: <id>`, the overlays call `evt.EnterHouse`). Leave the maps alone.

## Checks

- Unit tests and loaders: the game starts in MM6, MM7, MM8 and MM9 (headless scenario) with the new rows; teacher
  topics resolve to `ArcaneMagic`; `tools/trainer_places.py --check` passes.
- A headless scenario per world that enters one teacher house (EnterHouse on the existing door event, or by a
  scenario step that opens a house) and learns Expert Arcane from the teacher with enough skill and gold; and one that
  opens house 1608 directly and buys an Arcane book (if a scenario step can open a house by id).
- Update the plan's phase 5 section: every new id (houses, house_movies, NPCs, topics, texts), files, what is left.
  Do not commit.

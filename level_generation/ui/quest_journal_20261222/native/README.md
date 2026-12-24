# The Quests page in the game

`tours/*.yml` are menu input tours (1600 x 900) whose first line names the world and map to run them on; `images/` has
their captures. For example:

```bash
./tools/run_game.sh --isolated quests-mm8 --world mm8 --map out01.odm --seconds 60 --set video.vsync=true \
    --set debug.menu_input_tour_path=$PWD/level_generation/ui/quest_journal_20261222/native/tours/mm8.yml
```

`details.yml` covers long texts, the search keys, the zoom about the mark and a note on a scrolled entry.
`start.yml` shows an unmet log; run it with `--set gameplay.unmet_quests=rows`, `hint` or `count`. How the page works and
where its data comes from: [docs/QUEST_JOURNAL.md](../../../../docs/QUEST_JOURNAL.md).

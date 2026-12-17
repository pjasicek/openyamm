# Class info: traits on Choose Class and the in-game class view, 2026-12-11

The user's request of 2026-12-11 for the advanced classes
([plan](../../../devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md), "Class info"): show the class traits on party
creation's Choose Class, and show the same view in game to check a character's class again, by holding the right
button on the character screen's name and class.

## What was built

- **Traits are data.** A `traits:` list on a layer class in `layer.yml` (English; extracted by `tools/l10n.py`).
  An entry is a text (a rule) or a map with the text under `text`, `bonus` or `malus`, and optionally `ruleset`
  (`mmerge` or `maw`). The panel lists them as the race card lists a race's lines (user, 2026-12-12): a rule pale
  blue by a spark, a bonus green by a star, a malus red by a down arrow, at 16 px between thin rules. `{placeholders}` are filled from the bound rule tables
  (`game/rules/ClassTraits.cpp`): the class bar (`{bar}`, `{bar_damage_per_point}`, `{bar_damage_full}`...) and the
  weapon rules (`{pair_share}`, `{knockback_boss_share}`, `{precision}`, `{infusion_elements}`, `{blaster_divisor}`...).
  The loader keeps the active ruleset's traits and refuses a placeholder the class does not fill.
- **Written for** the Barbarian, Jarl, Marksman and Summoner lines (every step shows its line's traits). Base and MAW
  classes have none yet; a few YAML lines add them.
- **One drawer** (`game/ui/ClassInfoPanel.*`): title, description paragraphs, the Traits block and the line's skill
  table. Choose Class draws it in its right column, scrolled as one. The character screen shows only the title and
  the traits, at 21 px (the user, 2026-12-12: "keep just this"); a class without traits shows its description at
  18 px instead (`game/ui/GameplayClassInfoView.*`).
- **In game** it is a held inspection (`game/ui/GameplayClassInfoHeader.*`): while the right button, a touch screen's
  long press or a pad's X is held on the name and class of the Stats, Skills or Awards page. It lights the character's
  current step and shows the line's first class picture and description, plus a promotion's own paragraph. Nothing is
  drawn or worked out while it is closed. The header is a pad D-pad target.

## Folders

- `captures/`: engine-native captures at 1920 x 1080 and 1440 x 1080. They show Choose Class with the four classes
  under Standard and MAW (`<W>x<H>_<ruleset>_choose_<class>[_scrolled].png`) and the in-game view
  (`<W>x<H>_ingame_<nn>_<what>.png`).
- `viewer/`: the review page (`index.html`, `shots/` as JPEG copies), published as a private Artifact:
  https://claude.ai/artifact/5MG1WrUTBEq4kg9Rsx2xie
- `scripts/`:
  - `make_fixture.py` writes the scenario for the capture party, saved as `build/tmp_class_info/class_info.oysav`.
    The party is Hakon (Barbarian), Sigrun (Thane), Ari (Marksman), Kate (Knight) and Ilsa (Archsummoner), under
    Standard on `oute3`.
  - `make_tours.py` writes the in-game tours: the Inventory key, the Stats tab, the right button held on the name for
    each member, the Skills page header, and a stat row for comparison.
  - `make_creation_tours.py` writes the Choose Class tours per ruleset. `maw-probe` captures the grid to find the MAW
    card positions.
  - `captures.sh` runs the tours from the private binary `build/game/openyamm_class_info`, isolated, through
    `tools/heavy.sh 6`, silent.
  - `build_viewer.py` builds the review page.

## Rebuild

```
cp build/game/openyamm build/game/openyamm_class_info
S=level_generation/ui/class_info_20261211/scripts
python3 -I $S/make_fixture.py && bash $S/captures.sh fixture
python3 -I $S/make_tours.py 1920x1080 1440x1080 && bash $S/captures.sh game 1920x1080 1440x1080
python3 -I $S/make_creation_tours.py standard 1920x1080 1440x1080 && bash $S/captures.sh menu standard 1920x1080 1440x1080
python3 -I $S/make_creation_tours.py maw 1920x1080 1440x1080 && bash $S/captures.sh menu maw 1920x1080 1440x1080
python3 -I $S/build_viewer.py
```

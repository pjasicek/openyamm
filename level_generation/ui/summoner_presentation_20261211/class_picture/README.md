# Summoner class picture (2026-12-11)

Summoner phase 6, item 4 ([brief](../../../../devdocs/plans/summoner_implementation/PHASE6_PRESENTATION.md)). Phase 1
installed the sorcerer's picture as the Summoner's stand-in; this study paints its own:
`assets_dev/engine/hud_x2/menus/classes/summoner.png` (128 x 128 RGBA, 0644), drawn on party creation (Choose Class
grid, beside the class name, the class box and the party slot; `classIconTextureName` in
`game/ui/screens/PartyCreationSheet.cpp` finds it by the class name, no code change).

The class pictures have no source copy in `assets_source/` and no installer: the sixteen originals came from
`level_generation/ui/menu_study_20260928/class_icons_simple_20261006/`, the five MAW-era ones from
`level_generation/ui/maw_class_icons_20261025/` (copied in by hand). This one is installed by `scripts/build_runtime.py
--install` (temp file and rename, since assets_dev files are hard-linked into mirrors).

## Subject

A summoner with a wolf and an imp at their side. The set is one painted emblem per class, read at 20-34 design units,
and three heads (dark elf, dragon, bull) are already in it, so the picture is the three heads grouped as one emblem:
the hooded summoner, a grey wolf's head and a red horned imp's head.

## How it was made

- `CODEX_BRIEF.md`: the set's common prompt (from the MAW class icons brief), adapted for a group; `art.json` the
  variants. References in `refs/` (`scripts/make_refs.py`): all 21 other class pictures, and the three heads larger.
- `scripts/run_batch.sh` runs `codex exec` through `level_generation/creatures/claude_shared/codex_slot.sh`. Two
  runs, four image generations (records `raw/runs_*.json`, logs `raw/batch_*`):
  - Run a (round 1): `summoner_trio` (three heads) and `summoner_shoulder` (imp on the shoulder), one generation
    each. Both read at 64 px, but at 38 and 20 px the red imp merged into the oxblood hood.
  - Run b (round 2): `summoner_trio_contrast`, the trio with a near-black charcoal-indigo hood with a bright gold
    trim and a wolf-sized red-orange imp (Codex retried once for red fringe pixels; `_2` selected).
- Chosen: `masters/summoner.png` (= `summoner_trio_contrast.png`, 512 x 512): pale wolf, dark hood, bright imp stay
  apart at every size (`previews/sizes_in_game.png`: the three candidates, then the 21 installed pictures, at 64, 52
  and 38 px on the menu's stone colour).
- `scripts/build_runtime.py [masters...] [--install]`: `runtime_x2/<name>` (crop to alpha, 116 px on the longer side,
  centred in 128, as the MAW icons), the size preview, and with `--install` the game file.
- Spend: Codex subscription only, no paid API.

## Captures

`scripts/capture_menu.sh <name> <tour>` runs an isolated menu tour at 1600 x 900 with the private binary copy
`build/game/openyamm_summoner_class` (`debug.new_game_god_lich=false`, else the user's settings start a fixed Lich).
`tour_party_creation.yml`: New Game, Rules..., "Summoner class" on, Use These Rules, Enroth, the class box, Summoner,
Choose. No `could not resolve texture` in the log.

- [../captures/party_creation_choose_class.png](../captures/party_creation_choose_class.png): the Choose Class grid
  with the Summoner selected (grid button and the title beside its name).
- [../captures/party_creation_summoner.png](../captures/party_creation_summoner.png): a Summoner in the party (slot
  and class box).

## Other Summoner art checked

`scripts/find_standins.py` hashes every Summoner art file under `assets_dev` (names with summon, sbsm, stsm,
conjur, the pet HUD `*_pet_*`, the mobile pet button, the nine Command talent icons, the layer folder) against every
other file there: the class picture was the only byte-identical copy left, and it is replaced. The layer folder
`assets_dev/engine/layers/summoner/` holds data tables only (no art).

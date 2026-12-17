# Barbarian, Jarl and Marksman class pictures (2026-12-11)

Advanced classes phase 6a ([plan](../../../devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md), design in
[CLASSES.md](../../../devdocs/hotn/CLASSES.md)). Phase 1 installed the Knight's picture as the Barbarian's and the
Jarl's stand-in and the Archer's as the Marksman's; this study paints their own, the way
[the Summoner's](../summoner_presentation_20261211/class_picture/README.md) was made:
`assets_dev/engine/hud_x2/menus/classes/barbarian.png`, `jarl.png`, `marksman.png` (128 x 128 RGBA, 0644), drawn on
party creation (Choose Class grid, beside the class name, the class box and the party slot; `classIconTextureName` in
`game/ui/screens/PartyCreationSheet.cpp` finds them by the class name, no code change).

## Subjects

The set is one simple painted object per class (the Knight a sword, the Archer a bow, the Paladin a shield) or a
head. Two variants per class, one Codex image generation each (`art.json`):

| Class | Chosen | Other variant | Why |
|---|---|---|---|
| Barbarian | `barbarian_axes`: two great battle-axes crossed, a red rag on one haft | a horned fur-rimmed helm | two great weapons is the class (two-handers in both hands) and matches its Fury tab; the helm's horns read like the Minotaur's and the Death Knight's helm at 38 px |
| Jarl | `jarl_mace`: one flanged war mace with glowing teal glyphs | two crossed rune maces | one mace stays apart from the Barbarian's crossed axes at 20 px; the teal is his Runic Power |
| Marksman | `marksman_target`: an arrow split by a second in a straw target's gold | a quiver with a broadhead arrow | the bullseye says "the ultimate archer" and is the most distinct shape from the Archer's bow at every size |

## How it was made

- `CODEX_BRIEF.md`: the set's common prompt (from the Summoner's brief), `art.json` the six variants, reference
  `refs/refs_class_icons.png` (the 21 earlier pictures, from the Summoner study).
- `scripts/run_batch.sh` runs `codex exec` through `level_generation/creatures/claude_shared/codex_slot.sh`, one run
  per variant in parallel (records `raw/runs_*.json`, logs `raw/batch_*`). Nine image generations: three variants
  were retried once for alpha fringes touching the canvas edge or a halo.
- `scripts/build_runtime.py [--install]`: `runtime_x2/<variant>.png` (crop to alpha, 116 px on the longer side,
  centred in 128, as the set), `previews/sizes_in_game.png` (the six variants, then every installed picture, at 64,
  52 and 38 px on the menu's stone colour), and with `--install` the three chosen pictures (`CHOSEN`) into the game.
- Spend: Codex subscription only, no paid API.

Captures on the creation screen: [the phase 6a captures](../advanced_classes_presentation_20261211/README.md).

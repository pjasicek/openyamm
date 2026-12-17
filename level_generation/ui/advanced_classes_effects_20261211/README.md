# Advanced classes effects (phase 6b), 2026-12-11

The looks of the Barbarian's Fury and the Jarl's Runes
([plan](../../../devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md), phase 6b; [CLASSES.md](../../../devdocs/hotn/CLASSES.md)).
The sounds are in [`../../sounds/advanced_classes_20261211/`](../../sounds/advanced_classes_20261211/README.md). Page
art, icons and class pictures are phase 6a, in
[`../advanced_classes_presentation_20261211/`](../advanced_classes_presentation_20261211/README.md).

No new textures and no native sprites: every look is built from the effect library's existing sprites by
`advanced_class_effects()` in `tools/fx/generate_projectile_effects.py`.

## What plays where

| Look | Effect / code | Where |
|---|---|---|
| Casts of Cleave, Frenzy, Fire Rune, Thunder Rune | `openyamm:fx/aura/fury_cleave`, `fury_frenzy`, `runes_fire_rune`, `runes_thunder_rune` (`spell_auras.yml` party_buff of 155, 157, 158, 160) | In front of the party, as every party buff (`WorldFxSystem::triggerPartySpellFx`: a class ability plays its own binding and never another kind's default). |
| Second Wind | `openyamm:fx/aura/fury_second_wind` (heal of 156) | The same place. |
| Thunderclap | `openyamm:fx/impact/runes_thunderclap` (projectiles.yml `runes_thunderclap`) | At the Jarl's feet, turned to the view (`spawnSpellAreaVisual`, called by `ClassAbilityCasts`). The cone is authored at 105 degrees, between the 90 degree and the Grandmaster 120 degree cones, since the area look is chosen by spell only. Shared with co-op guests as the Summoners' area looks are. |
| Thunder Rune's leap | `openyamm:fx/projectile/runes_thunder_jump`, then `openyamm:fx/impact/runes_thunder_jump` (projectiles.yml `runes_thunder_rune`) | From the struck monster to the one the lightning jumps to (`GameplayFxService::queueSpellJump` → `WorldFxSystem::spawnSpellJumpFx`, a short fast flight). |
| Fire Rune and Thunder Rune on a blow | the melee library's fire and air element accents | `ClassAbilityLooks::runeAccents` adds the runes' share to the blow's elements, so the blow's own accent shows them. |
| Cleave's extra hits | the weapon's own blow and contact look | On each monster the blow sweeps into (`strikeClassAbilityFollowUps`). |
| Knockback | `openyamm:fx/impact/jarl_knockback` | Dust under the pushed monster, along the push, scaled to its height (`knockBackClassBlow`, with the hit-effects setting). |
| Frenzy on the HUD | `ClassAbilityLooks::FrenzyGlowColor` | Both portrait gauges (arcs or straight meters) glow blood red while it rages; in solo the medallion glows it in place of the danger glow. |
| Runes and Frenzy on the weapons (solo) | `FirstPersonViewModel::Input::weaponGlowColors` | Motes of the effect's colour along the held weapons, and the swing trail in that colour where the weapon has no element. |

## Terrify and Whirlwind

The Barbarian's solo-only Fury abilities (spells 161 and 162; the plan's "The Barbarian's solo page"), built by
`fury_solo_effects()` (called from `advanced_class_effects()`). Both are area looks at the Barbarian's feet, turned to
the view (+X ahead), from the same existing sprites. Authored and previewed, not yet installed (see Rebuild).

| Look | Effect / code | What it shows |
|---|---|---|
| Terrify | `openyamm:fx/impact/fury_terrify` (projectiles.yml `fury_terrify`), 1.1 s | A dark red glow on the floor at the feet (0.35 s); a red shockwave ring of 32 floor segments racing from 80 to 512 in 0.6 s, eased out (fast, then slowing); a darker red band of 28 alpha segments trailing it to 472; a low red heat wall (24 upright segments, up to 90 tall) riding the ring; dust (5 x 8) and embers (5 x 5) flung outward from the ring's front at 0.04-0.42 s. 85 fixed sprites, 65 particles. Authored for radius 512 at scale 1; spawned at scale radius / 512 (1.5 at Grandmaster's 768): the effect system scales every offset, path, emission radius, speed, wind and size alike and keeps the timing, so the ring meets 768 at the same moment, 1.5 times as thick (checked in `previews/terrify_*_scale1_5.png`). The flash lies on the floor: an upright glow at the feet would wash over a first-person view, most at 1.5. |
| Whirlwind spin | `openyamm:fx/impact/fury_whirlwind_spin` (projectiles.yml `fury_whirlwind`), 0.76 s, one each 0.5 s | Two blade trails circling once in 0.45 s, counter-clockwise from above: from the view's right (110 degrees round from ahead), across the front, to the left, then behind. Outer trail radius 220 at 75 above the feet, inner 150 at 100, 180 degrees apart; 14 segments each, a red edge lying flat (from above) and an ash-grey core leaning 30 degrees outward (from the side and the eye), white-hot where the blade is, gone 0.16 s behind it. Ash smoke shed along the outer path (about 20 puffs), 4 x 4 sparks flung off it, 6 dust puffs at the feet. 56 fixed sprites (about 20 at once), about 42 particles per spin, so a run of 8 spins stays light; a spin has faded before the one after next starts. |

Previews without the game: `scripts/preview_fury_solo.py` draws the generated library's fixed sprites and sprite
systems with the real textures from above, from the eyes (176 up, 60 degree view, sprites with their centre behind the
eye dropped, as the renderer does) and from a third-person camera, into `previews/`.

The blow looks and sounds play in the attacker's game, as the melee contact looks do. Nothing runs per frame for a
character without these classes: the HUD and view-model checks read three timers where those are already drawn.

## Folders

- `scripts/install_fx.py`: regenerates `engine/effects/authored/projectile_library.yml` (temporary file and rename)
  and writes the two binding blocks in `engine/effects/spell_auras.yml` and `engine/effects/projectiles.yml` (the
  latter with `fury_terrify` and `fury_whirlwind`, which the game's recipe list must know). It can be run again: each
  block is replaced, nothing else in either file changes. `--check` writes nothing; `--into DIR` writes the results
  under DIR instead of `assets_dev`.
- `scripts/preview_fury_solo.py` and `previews/`: Terrify's and Whirlwind's previews (above).
- `scripts/capture/make_captures.py` and `captures.sh`: the six capture parties, saved by scenarios, and their input
  tours, run isolated and slowed to 0.15x from the private binary `build/game/openyamm_p6b_effects`. Monsters a blow
  must strike are placed by the fixture scenario: monsters spawned from the console are not yet hostile to the party,
  so Thunder Rune's leap passes over them.
- `captures/`: native 1920 x 1080 shots, `<nn>_<what>_<game hundredths after the cue>.png`.
- `scripts/build_viewer.py` and `viewer_template.html`: the review page in `viewer/` (JPEGs, MP3s of the installed
  sounds and every take), published as a private Artifact.

## Rebuild

```
cp build/game/openyamm build/game/openyamm_p6b_effects
python3 -I level_generation/ui/advanced_classes_effects_20261211/scripts/install_fx.py
python3 -I level_generation/ui/advanced_classes_effects_20261211/scripts/preview_fury_solo.py \
    --library assets_dev/engine/effects/authored/projectile_library.yml
bash level_generation/ui/advanced_classes_effects_20261211/scripts/capture/captures.sh fixtures
bash level_generation/ui/advanced_classes_effects_20261211/scripts/capture/captures.sh jarl jarl_fight barbarian \
    barbarian_fight solo_jarl solo_barbarian
python3 -I level_generation/ui/advanced_classes_effects_20261211/scripts/build_viewer.py
```

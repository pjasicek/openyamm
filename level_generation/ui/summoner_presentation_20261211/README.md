# Summoner presentation (phase 6, 2026-12-11)

Brief: [PHASE6_PRESENTATION.md](../../../devdocs/plans/summoner_implementation/PHASE6_PRESENTATION.md). The Summoner's
own looks and sounds in place of what phases 1-5 borrowed. Review page: `viewer/index.html` (published as an
Artifact; `scripts/build_viewer.py` builds it from the captures and the installed sounds).

## Effects

Eighteen effects in `summoner_effects()` of `tools/fx/generate_projectile_effects.py` (the generator of
`engine/effects/authored/projectile_library.yml`), two new textures painted by Codex (`fx/CODEX_BRIEF.md`,
`fx/masters/`; `scripts/run_fx_masks.sh`) and installed with the library by `scripts/install_fx.py`
(`textures/summoning_circle_00.png` 512 px: a double ring of paw and claw glyphs round three claw slashes;
`summoning_bond_sigil_00.png` 256 px: two interlocking crescents; sprites, resource bindings and provenance rows).

| Effect | Where it plays |
|---|---|
| `aura/summon_beast`, `summon_fiend`, `summon_swarm`, `summon_champion` | A pet's body appears (summon, catch-up, Recall, map change): the circle on the floor and a short rise of light. Beast amber and teal, Fiend red and ember with smoke, Swarm small and quick (gold), Greater Summoning large with a ripple and rays. |
| `aura/dismiss_*` (same four) | A living body is removed (dismissed, time up, Sacrifice) or dies: the circle dims and the light sinks. |
| `aura/summoning_ward`, `summoning_ward_hold` | Ward Ally's burst, then held on the warded pet's body while the ward lasts. |
| `aura/summoning_mend`, `summoning_empower`, `summoning_spirit_link` | Mend, Empower, Spirit Link on the pets. |
| `aura/summoning_frenzy` | Feeding Frenzy on each of the hero's pets (was Spell Surge's look). |
| `impact/summoning_swap`, `summoning_bulwark`, `summoning_sacrifice`, `summoning_conjure` | The spells' area looks. |

Bindings: `engine/effects/spell_auras.yml` (new kinds `creature_summon`, `creature_dismiss` keyed by the pet's summon
spell, and a `talents:` map) and `engine/effects/projectiles.yml` (`scripts/bind_fx.py` wrote both).

Code: `SpellAuraEffectBindings` (kinds, `findTalent`), `WorldFxSystem::spawnPetSummonFx`/`spawnActorTalentFx`,
`game/gameplay/SummonerPetLooks.{h,cpp}` (kind to look spell, sound ids, a per-frame tracker of deaths and wards),
the world runtimes (`spawnPetBody`, `movePetBody`, `removePetBody` and `showPetLooks` in `IndoorWorldRuntime` and
`OutdoorWorldRuntime`; `showActorTalentLook`), `GameplayInteractionController` (order acknowledgements, the bond-full
sound, Feeding Frenzy's look and clip) and `FirstPersonViewModel` (Feeding Frenzy's own red cast, the Summoning school
colour).

## Sounds

`level_generation/sounds/summoner_20261211/` (its README lists every sound, id and when it plays): eleven cast sounds
(ids 47101-47111 in spells 144-154), appear, dismiss, pet death, Recall, bond full, Feeding Frenzy. Pet orders reuse
the interface click; Attack adds the first pet's own monster attack sound.

## Class picture

`class_picture/` (its README): the hooded summoner with a wolf and an imp, installed as
`engine/hud_x2/menus/classes/summoner.png`. No other Summoner art was still a copy.

## Captures

`captures/`, native engine shots of isolated runs slowed to 0.15x (time in the name: game hundredths of a second after
the cast): `scripts/capture/make_fixtures.py` (two saved parties), `make_tours.py` (input tours), `captures.sh`
(`fixtures`, then `party solo`, `SAVE=party ... again swap`), private binary `build/game/openyamm_summoner_presentation`.
A pet appears behind the party, so each summon is cast and the party then steps back to look at it.

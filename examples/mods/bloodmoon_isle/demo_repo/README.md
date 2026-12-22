# Bloodmoon Isle: OpenYAMM's example content mod

**Version 1.2.0 requires an OpenYAMM newer than 3.28** (content API and mod Lua API 1.1). A save made with 1.1.2 goes
on with it; Evenmorn Island is rebuilt once. For saves started with 1.1.1, keep that version installed.
On your first visit to the House of the Blood Moon, a bell calls a guard into the well. Defeat Abbot Corvin
and ask Sister Vela about the silent bell.

An example mod for [OpenYAMM](https://github.com/pjasicek/openyamm), made to show how content mods are built. It is
small and not a full adventure: an island south of Evenmorn Island, a dungeon under its shrine, one quest, the Blood
Moon Ghouls and their named Revenant, Ysolde the moon hunter with a quest of her own who then joins the party, a music track, placed sounds and a
loading picture of its own, a walkable ruined arch, scripts and a Czech translation, in the Might and Magic VII
world. The example's README in the OpenYAMM repository (`examples/mods/bloodmoon_isle/README.md`) lists which file
shows which feature.

![The isle from the pier](mods/bloodmoon_isle/listing/preview.png)

This repository is also the model for a mod repository of your own: press **Use this template** on GitHub, or run
`oymap mod new` in an OpenYAMM checkout, which writes the same layout. Its source of truth is
`examples/mods/bloodmoon_isle/` in the OpenYAMM repository, copied here by `sync_demo_repo.sh` there.

## Layout

Keep the OpenYAMM repository checked out beside this one (`../openyamm`, or set `OPENYAMM`):

```
AGENTS.md, CLAUDE.md     point an agent at ../openyamm/docs/modding/README.md, the modding guide
pack.sh                  stages the mod into the build mount, builds the Map Studio projects into the mod
studio/isle/, house/     the Map Studio projects of the island and the dungeon, each with a README
source/                  the art's makers: ghoul model, blade, altar and howl from the game's own art; the ruined
                         arch (Blender); the music, shore waves and hum synthesised by make_audio.py; the loading
                         picture (README)
mods/enabled.yml         turns the mod on for tests and test runs
mods/bloodmoon_isle/     the mod itself, what players install: mod.yml, listing.yml, maps/, tables/, assets/,
                         models/, world_items/, rendering/, rulesets/, scripts/, languages/
tests/                    two headless scenarios: bloodmoon_isle.yml plays the mod from the boat to the quest's reward,
                         bloodmoon_isle_hunters.yml the set, Corvin's fight, the replaced altar and the ending
dist/                    release ZIPs (not committed)
```

## Install

Download `bloodmoon_isle-<version>.zip` from the
[releases](https://github.com/pjasicek/openyamm-mod-bloodmoon-isle/releases) and unpack it into the `mods` folder of
your OpenYAMM user data folder, so that `mods/bloodmoon_isle/mod.yml` exists, or install it from the game's Mods
screen. Switch it on there (or add `bloodmoon_isle` to `mods/enabled.yml`) and start a new MM7 game. The mod's art
(the ghouls, the altar, the arch, the blade, Ysolde's face, the loading picture) is cooked for desktop and for Android
(`cooked/android/`); it has been played on desktop builds, and a check on an Android device is still to come.
Evenmorn Island's boat sails to the isle on Mondays and Thursdays; the brazier on Evenmorn's beach calls a rowboat.

From the pier, walk south to the red roof. The barrel outside the Red Lantern offers a wager on the inn's
Arcomage game. Win and return to it for the purse. Across the road you can buy spellbooks, bows and blades.
The roof and the dungeon's Rain and Ash seals each start as one PNG in `mods/bloodmoon_isle/assets/textures_x4/`.

In the tavern on Evenmorn, Ysolde asks for help on the south shore. Her talisman, the ring in the hunters' cache by the
campfire and the Moonsilver Blade belong together. The mod's options are in Settings, on the Rules tab.

## Build, test, release

From this folder, with the game and Map Studio built in `../openyamm`:

```sh
bash source/build.sh                                             # optional, regenerate the example art
bash pack.sh                                                     # cook art and rebuild both maps
../openyamm/openyamm-studio/build/oymap mod check mods/bloodmoon_isle --assets ../openyamm/assets_dev --mods mods
../openyamm/build/game/openyamm --headless-run-scenario "$PWD/tests/bloodmoon_isle.yml" --scenario-no-color
../openyamm/build/game/openyamm --headless-run-scenario "$PWD/tests/bloodmoon_isle_hunters.yml" --scenario-no-color
../openyamm/openyamm-studio/build/oymap mod zip mods/bloodmoon_isle --out dist
```

The ZIP's bytes depend only on the mod's files. A release is `gh release create v<version> dist/<zip>`, then
`python3 ../openyamm/tools/mod_submit.py mods/bloodmoon_isle` fills in the
[registry](https://mods.jasicek.net/)'s submission form. The whole flow is in the modding guide.

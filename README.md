# OpenYAMM

[![Discord](https://img.shields.io/badge/Discord-Join%20the%20server-5865F2?logo=discord&logoColor=white)](https://discord.gg/9zh5QV9RPr)

OpenYAMM is Open Yet Another Might and Magic: a modern C++ reimplementation of
Might and Magic VI, VII, and VIII, inspired by MMMerge and built on an engine
that started from Might and Magic VIII.

It uses the original game data with HD artwork, 3D monsters, a new interface,
modern rendering, and UX improvements.

![A ship and its reflection at Emerald Island](res/showcase/world-emerald-island.webp)

## Status

OpenYAMM is playable across Might and Magic VI, VII, and VIII, including
continent travel between the games. Windows, Linux, Android, macOS and iOS builds
are supported.

The releases also carry three further worlds on the same engine:

- **Might and Magic IX**, rebuilt as a fourth continent, Chedian. Work on it continues.
- **World of Xeen (alpha)**: Might and Magic IV and V remade on 82 new maps, with the main story
  and side quests. Its texts are English only for now.
- **Hesper**, a Kreegan hive planet. Finish the MM6, MM7 or MM8 story, and Town Portal's Web of
  Worlds takes the party there: two outdoor regions and fourteen dungeons.

The worlds share combat, spells, dialogue, quests, inventory, party state, and
save/load systems. Development is active, with ongoing work on gameplay
compatibility, polish, tooling, and the editor.

Questions, bug reports and news: join the [OpenYAMM Discord](https://discord.gg/9zh5QV9RPr).

## Features

- Might and Magic VI, VII, VIII and IX, World of Xeen and Hesper in one game
- 3D animated monsters and NPCs across all the games
- HD textures, items, equipment, portraits, and interface backgrounds
- Blended terrain, grass, a new sky, rain and snow
- Water reflections, lightmaps, shadows, and 3D decorations
- New spell and hit effects
- New HUD, menus, inventory, dialogue, and journal screens
- Real-time and turn-based combat, with battle orders for each party member
- Enemy health bars, floating damage, and party recovery indicators
- Interface in English, Czech, German, Spanish, French, Polish, Russian and Chinese
- Optional MAW ruleset
- Android touch controls and context actions

## Screenshots

Click a picture to open it at full size (1920×1080).

### Enroth, Antagarich and Jadame (MM6–MM8)

<table>
<tr>
<td width="50%"><a href="res/showcase/world-new-sorpigal.webp"><img src="res/showcase/world-new-sorpigal.webp" alt="New Sorpigal from above"></a><br>New Sorpigal</td>
<td width="50%"><a href="res/showcase/world-dagger-wound.webp"><img src="res/showcase/world-dagger-wound.webp" alt="Palm trees and huts on Dagger Wound Island under a red evening sky"></a><br>Dagger Wound Island at dusk</td>
</tr>
<tr>
<td><a href="res/showcase/world-frozen-highlands.webp"><img src="res/showcase/world-frozen-highlands.webp" alt="Snow falling on the town in the Frozen Highlands"></a><br>Snowfall in the Frozen Highlands</td>
<td><a href="res/showcase/world-free-haven.webp"><img src="res/showcase/world-free-haven.webp" alt="Free Haven and its harbor"></a><br>Free Haven</td>
</tr>
</table>

<details>
<summary>More of MM6–MM8</summary>

<table>
<tr>
<td width="50%"><a href="res/showcase/world-shadowspire.webp"><img src="res/showcase/world-shadowspire.webp" alt="The town of Shadowspire under a grey sky"></a><br>Shadowspire</td>
<td width="50%"><a href="res/showcase/world-ravenshore.webp"><img src="res/showcase/world-ravenshore.webp" alt="The red crystal in the middle of Ravenshore"></a><br>Ravenshore and its crystal</td>
</tr>
</table>

</details>

### World of Xeen (alpha)

<table>
<tr>
<td width="50%"><a href="res/showcase/xeen-vertigo.webp"><img src="res/showcase/xeen-vertigo.webp" alt="The timbered houses and towers of Vertigo seen from above"></a><br>Vertigo</td>
<td width="50%"><a href="res/showcase/xeen-skyroads.webp"><img src="res/showcase/xeen-skyroads.webp" alt="A dragon on a stone road floating above the clouds"></a><br>A dragon on the Skyroads</td>
</tr>
<tr>
<td><a href="res/showcase/xeen-lakeside-tree.webp"><img src="res/showcase/xeen-lakeside-tree.webp" alt="An old tree with a face among the woods near Lakeside"></a><br>The old tree near Lakeside</td>
<td><a href="res/showcase/xeen-castle-burlock.webp"><img src="res/showcase/xeen-castle-burlock.webp" alt="Two guards beside the portcullis of Castle Burlock under griffin shields"></a><br>The gate of Castle Burlock</td>
</tr>
</table>

<details>
<summary>More of Xeen</summary>

<table>
<tr>
<td width="50%"><a href="res/showcase/xeen-great-pyramid.webp"><img src="res/showcase/xeen-great-pyramid.webp" alt="A jackal-headed figure with a book on a throne inside the Great Pyramid"></a><br>Inside the Great Pyramid</td>
<td width="50%"><a href="res/showcase/xeen-plane-of-water.webp"><img src="res/showcase/xeen-plane-of-water.webp" alt="Sunken ruins and a stone causeway on the Plane of Water"></a><br>The Plane of Water</td>
</tr>
<tr>
<td><a href="res/showcase/xeen-cloudreach.webp"><img src="res/showcase/xeen-cloudreach.webp" alt="Winged creatures guarding a spired castle above the clouds in Cloudreach"></a><br>Cloudreach</td>
<td><a href="res/showcase/xeen-desert-town.webp"><img src="res/showcase/xeen-desert-town.webp" alt="A well and caravan houses in a town in the Desert of the Sphinx"></a><br>A town in the Desert of the Sphinx</td>
</tr>
</table>

</details>

### Hesper

<table>
<tr>
<td width="50%"><a href="res/showcase/hesper-kreegfall-gate.webp"><img src="res/showcase/hesper-kreegfall-gate.webp" alt="A portal ringed by curved horns on a lava field in Kreegfall"></a><br>The arrival gate in Kreegfall</td>
<td width="50%"><a href="res/showcase/hesper-imp-crucible.webp"><img src="res/showcase/hesper-imp-crucible.webp" alt="Imps outside a horned building in front of a burning hive spire"></a><br>Imps at the Imp Crucible</td>
</tr>
<tr>
<td><a href="res/showcase/hesper-demon-gate.webp"><img src="res/showcase/hesper-demon-gate.webp" alt="A green swirling portal in a fortress wall above lava in Vharakesh"></a><br>The Demon Gate in Vharakesh</td>
<td><a href="res/showcase/hesper-hellforge.webp"><img src="res/showcase/hesper-hellforge.webp" alt="Two winged demon statues and a Brimstone Trooper in a hall of the Hellforge"></a><br>A Brimstone Trooper in the Hellforge</td>
</tr>
</table>

<details>
<summary>More of Hesper</summary>

<table>
<tr>
<td width="50%"><a href="res/showcase/hesper-storm-spire.webp"><img src="res/showcase/hesper-storm-spire.webp" alt="Two armoured Kreegan beside a glowing green doorway in the Storm Spire"></a><br>The Storm Spire</td>
<td width="50%"><a href="res/showcase/hesper-hellwyrm-roost.webp"><img src="res/showcase/hesper-hellwyrm-roost.webp" alt="A lava-filled arch between great bone tusks at Hellwyrm Roost"></a><br>The way into Hellwyrm Roost</td>
</tr>
<tr>
<td><a href="res/showcase/hesper-gullet.webp"><img src="res/showcase/hesper-gullet.webp" alt="A ribbed bone archway leading into the Gullet"></a><br>The mouth of the Gullet</td>
<td><a href="res/showcase/hesper-gullet-hall.webp"><img src="res/showcase/hesper-gullet-hall.webp" alt="Two winged demon statues guarding a hall inside the Gullet"></a><br>Inside the Gullet</td>
</tr>
</table>

</details>

### Might and Magic IX (in progress)

<table>
<tr>
<td width="50%"><a href="res/showcase/mm9-thjorgard.webp"><img src="res/showcase/mm9-thjorgard.webp" alt="Cobbled plaza in front of the Thjorgard town hall"></a><br>Thjorgard</td>
<td width="50%"><a href="res/showcase/mm9-drangheim-inn.webp"><img src="res/showcase/mm9-drangheim-inn.webp" alt="Innkeeper behind the bar of the Drangheim inn"></a><br>The inn at Drangheim</td>
</tr>
</table>

### Combat

<table>
<tr>
<td width="50%"><a href="res/showcase/combat-dragon.webp"><img src="res/showcase/combat-dragon.webp" alt="A Fireball bursting next to a flying red dragon, with a wyrm on the ground"></a><br>Red dragon and wyrm in Dragonsand</td>
<td width="50%"><a href="res/showcase/combat-titans.webp"><img src="res/showcase/combat-titans.webp" alt="Meteors falling around two Titans in front of a stone arch"></a><br>Meteor Shower on two Titans in the Bracada Desert</td>
</tr>
<tr>
<td><a href="res/showcase/combat-goblins.webp"><img src="res/showcase/combat-goblins.webp" alt="Lightning Bolt hitting goblins and a goblin shaman, with health bars and damage numbers"></a><br>Lightning Bolt through a goblin pack</td>
<td><a href="res/showcase/combat-mm9-skeletons.webp"><img src="res/showcase/combat-mm9-skeletons.webp" alt="Skeleton Warriors hit by a Fireball in a Thjorgard street"></a><br>Skeleton Warriors in Thjorgard (MM9)</td>
</tr>
</table>

### Interface

<table>
<tr>
<td width="50%"><a href="res/showcase/ui-inventory.webp"><img src="res/showcase/ui-inventory.webp" alt="Inventory and paperdoll of an Arch Mage"></a><br>Inventory</td>
<td width="50%"><a href="res/showcase/ui-spellbook.webp"><img src="res/showcase/ui-spellbook.webp" alt="The Fire Magic page of the spellbook"></a><br>Spellbook</td>
</tr>
<tr>
<td><a href="res/showcase/ui-battle-orders.webp"><img src="res/showcase/ui-battle-orders.webp" alt="Battle Orders window with an Incinerate order and its conditions"></a><br>Battle orders</td>
<td><a href="res/showcase/menu-continents.webp"><img src="res/showcase/menu-continents.webp" alt="Enroth, Antagarich, Jadame and Chedian as starting continents"></a><br>Choosing the starting continent</td>
</tr>
</table>

<details>
<summary>More interface screenshots</summary>

<table>
<tr>
<td width="50%"><a href="res/showcase/menu-party-creation.webp"><img src="res/showcase/menu-party-creation.webp" alt="Party creation screen with attributes, skills and the paperdoll"></a><br>Party creation</td>
<td width="50%"><a href="res/showcase/menu-main.webp"><img src="res/showcase/menu-main.webp" alt="Main menu"></a><br>Main menu</td>
</tr>
<tr>
<td><a href="res/showcase/ui-quick-reference.webp"><img src="res/showcase/ui-quick-reference.webp" alt="Quick reference with the party's level, HP, SP, attack and skills"></a><br>Quick reference</td>
<td><a href="res/showcase/ui-scrolls.webp"><img src="res/showcase/ui-scrolls.webp" alt="Scroll list opened from the bottom bar"></a><br>Scrolls carried by the party</td>
</tr>
<tr>
<td><a href="res/showcase/ui-rest.webp"><img src="res/showcase/ui-rest.webp" alt="Rest screen with the hourglass"></a><br>Resting</td>
<td><a href="res/showcase/ui-dialogue.webp"><img src="res/showcase/ui-dialogue.webp" alt="Conversation with S'ton at the start of Might and Magic VIII"></a><br>Dialogue</td>
</tr>
</table>

</details>

### Android

<details>
<summary>Android screenshots</summary>

<table>
<tr>
<td width="50%"><a href="res/showcase/android-gameplay.webp"><img src="res/showcase/android-gameplay.webp" alt="Android gameplay in New Sorpigal with touch controls"></a><br>Touch controls</td>
<td width="50%"><a href="res/showcase/android-shop.webp"><img src="res/showcase/android-shop.webp" alt="Touch targeting and the shop interaction button"></a><br>Shop interaction</td>
</tr>
<tr>
<td><a href="res/showcase/android-npc.webp"><img src="res/showcase/android-npc.webp" alt="NPC target highlight and the conversation button"></a><br>NPC interaction</td>
<td></td>
</tr>
</table>

</details>

## Assets

Development assets are loaded from:

```text
assets_dev/
```

The default development layout is:

```text
assets_dev/
  engine/             shared tables, scripts and presentation
  worlds/mm6/         world-local maps and presentation
  worlds/mm7/
  worlds/mm8/
  worlds/mm9/
  worlds/xeen/
  worlds/hesper/
```

Runtime packages can be distributed as ZIP archives under:

```text
assets/
```

The engine keeps practical original asset formats such as TXT gameplay tables, BMP-style
art assets, WAV sound effects, MP3/FLAC music, and OGV video. Legacy archive and video
container formats are replaced for runtime use.

Runtime assets and the prebuilt Android sprite profile are stored directly
in Git, so a normal clone can build and launch against `assets_dev` and CI can package
Android without texture encoding or Git LFS. The lossless sprite inputs, creature
master bank, original extractions and editor assets are optional local authoring
data. See [asset storage and optional review tools](tools/ASSET_STORAGE.md).
The original MM9 game extraction (`mm9/`) used by the import tools is local and not part of the checkout.

## Building

The engine uses C++20, SDL3, bgfx, PhysicsFS, FFmpeg, and Lua. Gameplay tables
use tab-separated text, and scene and UI layouts use YAML.

Native macOS and iPhone/iPad builds (Metal renderer, `.app` bundles, the touch
interface on iOS): see [Building for macOS and iOS](docs/BUILDING-APPLE.md).

Requirements:

- CMake 3.22 or newer
- C++20 compiler
- Git and Python 3.11 or newer
- standard native build tools for your platform

CMake fetches and builds the project dependencies, including Lua 5.4. A separate
system Lua development package is not required.

Configure and build:

```sh
cmake -S . -B build
cmake --build build --target openyamm -j25
```

Run:

```sh
./build/game/openyamm
```

Build tests:

```sh
cmake --build build --target openyamm_unit_tests -j25
./build/tests/openyamm_unit_tests
```

Map Studio, the map editor (`openyamm-studio/`), builds in its own tree; see its
[README](openyamm-studio/README.md):

```sh
openyamm-studio/build.sh
```

## Visual Checks

For repeatable visual checks, see [Desktop runs and native screenshot tours](tools/RUN_GAME.md).
The game can save PNGs directly through bgfx, including the HUD, on Wayland or X11. Use the debug
console command `screenshot [name]`, launch-time capture settings, or a YAML tour to capture several
camera poses in one run. Ready-to-run MM6/MM7/MM8 water viewpoints are in
[`tools/screenshot_tours/`](tools/screenshot_tours/).

## Releases and Updates

Releases are built, checked, signed and published by the
[Packages](https://github.com/pjasicek/openyamm/actions/workflows/packages.yml) workflow when a `vX.Y` tag is pushed
(after an approval), to `https://jasicek.net/openyamm/` and GitHub Releases; see [Releases](packaging/RELEASE.md) and
[Incremental updates](packaging/UPDATER_PLAN.md). Every push to `main` builds and checks the same packages without publishing.

Players download a small package: `OpenYAMM-X.Y-windows-x64.zip`, `OpenYAMM-X.Y-linux-x64.tar.gz` (any distribution
with glibc 2.35 or newer; everything else is linked into the game) or the Android APK. The first start downloads the
game content, and the game updates itself afterwards, downloading only the content packs that changed.

On Windows and Linux, saves, `settings.ini` and `openyamm.log` live in the extracted folder next to the game, and
updates never touch them; on Android they live in the app's external storage. `settings.ini` holds only the values a
player changed; every other setting follows the game's defaults, including defaults a later release changes. The Load
screen imports saves from another installation folder and opens the data folder. Each run rewrites `openyamm.log` with
everything the game prints, so a failed start or a crash can be diagnosed without a console; headless commands keep
no log file.

## Modding

Content mods add maps, quests, items, NPCs, monsters, recruitable characters, music, placed sounds and loading pictures
without replacing any game file. The game's Mods screen
manages the mods you have installed; the reviewed mods are listed at https://mods.jasicek.net/ (an in-game browser
comes later). To make one, point your agent, or yourself, at [docs/modding/README.md](docs/modding/README.md):
it covers the layout, Map Studio, art, testing, release and submission. The example mod, Bloodmoon Isle, is in
`examples/mods/bloodmoon_isle/` and in its own repository,
[openyamm-mod-bloodmoon-isle](https://github.com/pjasicek/openyamm-mod-bloodmoon-isle), a template for yours.
Mods are submitted to the registry at [openyamm-mods](https://github.com/pjasicek/openyamm-mods).

## Useful CMake Options

```text
OPENYAMM_BUILD_TOOLS=ON       Build asset and data tooling
OPENYAMM_BUILD_TESTS=ON       Build unit tests
OPENYAMM_DEV_ASSETS_DIR=...   Override the development asset directory
OPENYAMM_USE_SYSTEM_SDL3=ON   Use an installed SDL3 package
```

## Repository Layout

```text
engine/              shared runtime systems
game/                game application and gameplay systems
core/                code the game shares with Map Studio (map formats, scenes, collision, map builds)
openyamm-studio/     Map Studio, the map editor and mod tool (oymap)
tools/               asset cooking, review apps and development tools (tools/mm_export: MM file exporters)
tests/               unit tests, scenarios and fuzzers
examples/            the example content mod (examples/mods/bloodmoon_isle)
docs/                design notes, guides, plans and reverse-engineering notes (docs/README.md)
assets_dev/          development asset root
assets_cooked/       prebuilt Android GPU textures and packages
assets_source/       authoring sources: model GLBs, terrain materials (a submodule)
level_generation/    generation projects: their docs and scripts are tracked, models and images stay local
android/, packaging/ the Android app, release packaging and the self-updater
cmake/, third_party/ build helpers and vendored libraries
res/                 README screenshots
```

## License

OpenYAMM's original source code, build scripts, tests, and documentation are licensed under the
**GNU General Public License, version 3 or later** (`GPL-3.0-or-later`), unless otherwise stated.
Copyright (C) 2026 Petr Jasicek (pjasicek).

See [LICENSE](LICENSE) for the full license and [COPYRIGHT](COPYRIGHT) for the attribution and scope.
Distributors must preserve the applicable copyright notices and make the corresponding source available
as required by the GPL. OpenYAMM is provided without warranty.

Third-party dependencies retain their own licenses. Original Might and Magic assets, imported game data,
and their converted or restored versions are not covered by the OpenYAMM code license; their distribution
requires the appropriate rights from their respective rights holders.

## Credits

OpenYAMM builds on years of work and research from the Might and Magic community,
with thanks due to:

- the OpenEnroth development team
- Rodril and all MMMerge contributors

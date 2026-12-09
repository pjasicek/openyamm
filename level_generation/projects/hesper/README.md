# Hesper in OpenYAMM Studio

Starport Reach and Starport Terminal (D01) are the first playable maps of the expedition. The party lands beside its intact starship. Follow the apron lights and freight gantries to the hazard-striped hatch between the guns, then cycle the pressure door inside. Six optional field caches sit around the basin. Both the baggage hall and the drone bay lead to the gun gallery. The baggage hall holds a freight chest. Attack the power cabinet in the capacitor well, then return through the apron hatch. The outdoor turrets disappear when the battery loses power.

| Studio project | Runtime map | Map row | Editable sources |
| --- | --- | --- | --- |
| [Starport Reach](starport_reach/) | `hex_reach.odm` | 12501 | [Layout and terrain](starport_reach/sketch.yml), [approach](starport_reach/plan.yml), [round-trip playtest](starport_reach/playtest.yml) |
| [Starport Terminal](starport_terminal/) | `hex_term.blv` | 12502 | [Rooms](starport_terminal/rooms.yml), [actors, loot and target](starport_terminal/objects.yml), [events](starport_terminal/wiring.yml), [objective playtest](starport_terminal/playtest.yml) |

The landing-gun objective enters the journal on arrival (120000). Breaking the feed closes it, records completion (120001), awards 100,000 XP to each party member and adds the Foundry and Seedship objectives (120002–120003). Those two destinations belong to later maps. Ship AI currently delivers this through journal notes and a status message.

[Outdoor reference study and placement guide](starport_reach/OUTDOOR_STUDY.md) covers shipped encounter densities, the seven sites, Hesper’s original materials and sky, and how to dress the next three regions.

## Post-campaign balance

Starport Reach assumes the party has finished one continent. The Seeker Drone matches the Lincoln Assassin Droid at 1,080 HP and 100 AC. A pair of 1,600-HP Ward Turrets covers the entrance. Each is worth 12,000 kill XP if fought directly. Taking out the feed pays the full objective reward even if the party ran past both guns. The Drudge Brute gives the squad a melee threat with 1,100 HP. The freight chest uses treasure tier 6, the map treasure tier of both the Lincoln and the Hive.

The first objective pays the same nominal 100,000 XP as restoring an Oracle memory module in MM6. Use 200,000 XP apiece for the proposed Foundry and Seedship objectives, 300,000 for the Gatekeeper, and 500,000 for the planet clear. These are fixed, one-time awards per member. Either branch can come first. The finale benchmark is MM7’s 500,000-XP Xenofex hand-in. [Oracle memory module](../../../assets_dev/worlds/mm6/events/maps/oracle.lua#L66) · [Xenofex reward](../../../assets_dev/engine/events/Global.lua#L9963)

## Build and play

From the repository root, with the local October art stage at `output/hesper_stage/assets_editor_dev/worlds/hesper` and the Studio and game binaries built, run:

```sh
python3 level_generation/projects/hesper/build.py --playtest
```

The build validates both projects, compiles the maps and installs them in `output/hesper_expedition/root/worlds/hesper`. It imports the selected art, Hesper’s painted terrain, plants, sky and two music tracks from the stage. Studio takes the ship geometry from MM7’s Shoals. The build cooks its hull lights from the local MM7 source textures in `assets_source` and merges Hesper’s sky and materials into private registries under the output root. Map geometry, placements, events and quest text come from this workspace. Each map keeps its own Studio ID lock. Use `--studio <oymap path>` to select another current Studio build.

To walk the route with a private save, run:

```sh
tools/heavy.sh 6 ./tools/run_game.sh --isolated hesper --visible --world hesper --map hex_reach.odm --assets output/hesper_expedition/root --seconds 0
```

To edit either project in Studio with its Hesper assets, run:

```sh
openyamm-studio/build-xeen/oymap studio --roots level_generation/projects/hesper \
  --assets output/hesper_expedition/root --mount output/hesper_expedition/studio_mount \
  --port 8774 --discovery output/hesper_expedition/studio_host.json
```

Open the local pairing link printed by Studio and select either map. [Expedition designs and audit](expedition/viewer.html) cover the proposed four regions and their dungeons. The earlier `hesper_*/` projects and stage retain the abandoned campaign.

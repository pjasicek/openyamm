# OpenYAMM documentation

Design notes, guides and plans for the engine, its worlds and its tools. Agents start at [AGENTS.md](../AGENTS.md),
whose topic index points at the guide for each area.

## Start here

- Building: [the main README](../README.md#building), [macOS and iOS](BUILDING-APPLE.md),
  [Windows distribution build](windows_distribution_build.md); code style: [STYLE_GUIDE.md](STYLE_GUIDE.md)
- Making a content mod: [modding guide](modding/README.md)
- Releases and the self-updater: [packaging/RELEASE.md](../packaging/RELEASE.md)
- Translations: [LOCALIZATION.md](LOCALIZATION.md)
- Map Studio, the map editor: [map_studio/](map_studio/README.md)

## Layout

| Folder | Contents |
|---|---|
| top level | One document per engine or gameplay system (HUD rendering, game modes, quest markers, mist, saved map states, ...) |
| [agents/](agents/) | Working rules for AI agents: asset generation, game runs, playthroughs, the UI design baseline |
| [modding/](modding/README.md) | The modding guide for content mods |
| [plans/](plans/) | Implementation plans and hand-offs, current and finished |
| [map_studio/](map_studio/README.md) | Map Studio's plan, procedures and calibration rounds |
| [mm9_rework/](mm9_rework/README.md), [mm9/](mm9/) | Might and Magic IX rebuilt on the engine |
| [maw/](maw/HANDOFF.md) | The MAW ruleset |
| [xeen/](xeen/AGENT_GUIDE.md) | World of Xeen |
| [hesper/](hesper/README.md), [lomm/](lomm/README.md), [hotn/](hotn/README.md), [kreegan/](kreegan/README.md) | Other worlds and content packs |
| [solo_action/](solo_action/README.md) | Solo action mode |
| [vanilla/](vanilla/README.md) | Investigation of a vanilla MM6–MM8 ruleset |
| [reverse_engineering/](reverse_engineering/RIZIN_GUIDE.md) | Notes on the original MM6–MM8 executables (Rizin projects) and MM9's effects |
| [discord_triage/](discord_triage/README.md) | Bug reports and requests from Discord |

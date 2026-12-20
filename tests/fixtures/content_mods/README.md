# Content mod fixtures (mod.yml format 2)

Mods folders for the unit tests of [content mods](../../../devdocs/plans/MODDING_IMPLEMENTATION.md). Each folder
below is a `mods` folder: one folder per mod and, where a test needs it, an `enabled.yml`.

- `design/`: the author examples of [the content design](../../../devdocs/plans/CONTENT_MODS.md), copied as they
  stand there: `saltwatch` (the manifest, its items, quest, topic, map patch and script) and `saltwatch_cs` (a
  translation add-on). The envelope of both must parse in every build; their tables become playable as their
  descriptors land.
- `first_change/`: the first change of the plan. `fc_cellar` adds a `map_stats` row and patches New Sorpigal's
  name; `fc_lantern` patches New Sorpigal's encounter chance. Both orders compose to one result.

Tests copy a folder before they change it. Keep these files as the tests read them: a released example is a
regression fixture.

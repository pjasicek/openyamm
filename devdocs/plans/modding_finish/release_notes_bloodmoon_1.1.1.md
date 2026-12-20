What 1.1.1 adds to the example:

- Android: the mod's art is cooked for Android too (`cooked/android/`): the ghouls, the altar, the ruined arch, the
  blade on the ground, Ysolde's face (one face atlas) and the loading picture. Desktop builds still read `assets/`.
- Music of its own: the isle has its own track (`tables/music.yml`, `assets/music/`).
- A loading picture of its own for Bloodmoon Isle and the House of the Blood Moon.
- Placed and ambient sounds: shore waves round the isle, a hum in the dungeon's ossuary, and the same hum at the
  Blood Moon altar on Evenmorn Island.
- The dungeon gains its continent row (Antagarich, as the isle's): both new maps name their continent, and a party
  defeated on either wakes on MM7's death map.
- A walkable ruined arch on the old pilgrims' road west of Evenmorn's Temple of the Moon: the party walks through it
  and up onto its threshold, and its pillars and fallen stone block the way (a decoration with its own collision
  mesh).
- The blood-stained altar on the isle asks each adventurer whether to offer blood to the Blood Moon; whoever says yes
  is marked once, for +5 Might (`evt.AskQuestion` and a player bit).
- The oarsman's line greets every landing on the isle (by boat, by the brazier's rowboat or out of the dungeon), not
  a loaded save (`scripts/isle.lua`, `map_enter`'s cause).
- Sister Vela has a woman's portrait (she had a man's).
- Baked lighting: the isle's outdoor bake (sun, sky, decoration shadows and its torches' lamps) and the dungeon's bake.
- `mod.yml` names the mod Lua API its scripts need (`lua_api`), so a game without those features refuses the mod
  before it starts instead of a script failing in play.

Saves made with 1.1.0 or older need that version (the game's Load screen can restore it).

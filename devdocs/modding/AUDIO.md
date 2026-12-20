# Music and sounds for a content mod

A content mod plays its own music on its own maps and places sounds of its own (or of the game) on maps: placed
("ambient") sounds in its Map Studio projects, and `ambient_sound` additions on shipped maps. It never replaces a
track or a clip the game ships. The format in full: [Named mods](../NAMED_MODS.md), "Content mods", bullets **Sounds**
and **Music and loading pictures**. The example mod uses each of them: `examples/mods/bloodmoon_isle/` (its
`source/make_audio.py` synthesises the track, the shore waves and the hum).

## Sounds (clips)

A clip is `assets/audio/<mod>_<name>.wav` (16-bit PCM like the game's: 22050 Hz mono is what MM6-MM8 ship), with a
row in the mod's `sounds` table:

```yaml
# tables/sounds.yml, declared in mod.yml as {table: sounds, append: tables/sounds.yml}
- {number: 38002, name: bloodmoon_isle_surf, positional: 3D}
```

The number lies in the mod's `idRanges sounds`, from 30000 up; the name starts with `<mod>_` and no sound of the game
or another mod has it. Monsters name it in `actor_sounds` or their descriptors, scripts play it by number with
`evt.PlaySound(<number>)` (the [mod Lua API](../plans/MOD_LUA_API.md) has no call by name), and maps place it by name
(below). A WAV is at most 256 MiB like any
mod file; its reader is bounds-checked and fuzzed (`openyamm_fuzz_wav`).

## Placed sounds on the mod's own maps (Map Studio)

Map Studio's `sounds` list places a looping or repeating sound at a point: `objects.yml` indoors (with a `room`),
`sketch.yml` outdoors ([devdocs/AMBIENT_SOUNDS.md](../AMBIENT_SOUNDS.md) has every field):

```yaml
sounds:
  - {id: sound:surf_north, at: [64, 43], sound: bloodmoon_isle_surf, radius: 4000, inner_radius: 1500, volume: 0.6}
  - {id: sound:hum, room: room:well, at: [0, 352], sound: bloodmoon_isle_moon_hum, radius: 1100, volume: 0.45}
```

`sound` names a clip of the game (a file under `worlds/<world>/audio` or `engine/audio`, `.wav` optional) or one of
the mod's own. The build finds the mod's names in the mount's `sounds` table, so stage the mod first and pass the
mount to the outdoor validate and build as well as the indoor ones (the scaffold's and the example's `pack.sh` do:
`oymap mod stage`, then `--mount <out>/mount`). Without the mount the build refuses a mod clip as unknown.

## Placed sounds on a shipped map (`ambient_sound`)

An operations file (`maps/<stem>.yml`, [MAPS.md](MAPS.md#adding-to-a-shipped-map)) adds a sound to a shipped map,
indoors or outdoors:

```yaml
- id: altar_hum
  add: ambient_sound
  sound: bloodmoon_isle_moon_hum   # the mod's own clip, a required mod's, or the game's ("lt waves loop")
  at: [9240, -7780]                # outdoors [x, y] is 64 over the ground; indoors give z
  radius: 1600                     # 64-16384: heard within it
  inner_radius: 400                # optional, under radius: full volume within it
  volume: 0.5                      # optional, 0-1 (default 1)
  loop: true                       # optional (default true); false: once each time the party comes within reach
  wait: [4, 12]                    # optional: a loop plays once, then waits this many seconds (0-3600) before the next
  day_only: true                   # optional, or night_only (not both)
```

It comes after the map's own sounds (keys from 70000 up). A sound is not part of the map's saved state
([SAVED_MAP_STATE_IDENTITY.md](../SAVED_MAP_STATE_IDENTITY.md)): adding, changing or removing one keeps a save of the
map valid, and saves made before the mod are not reset. A mod's clip there must be its own or a required mod's.

## Music

A mod ships tracks as MP3 files directly in `assets/music/` (no subfolders), at most 24 MiB each. The game's music is
MP3 too, decoded by the same FFmpeg build on desktop and Android; a mod's track is read only by FFmpeg's MP3 demuxer
and decoder (`MusicContainer::Mp3`), so a file of another format inside is refused when it plays, never probed.
Other formats (OGG, FLAC, WAV) are not mod music. Each track gets a number in the mod's `idRanges music` (100000 to
999999: above every track the game ships):

```yaml
# mod.yml
idRanges:
  music: {begin: 100011, end: 100019}
tables:
  - {table: music, append: tables/music.yml}
# tables/music.yml
- {number: 100011, name: bloodmoon_isle_moonrise, description: "Moonrise over the isle"}
```

`name` starts with `<mod>_` and names `assets/music/<name>.mp3`. The mod's own maps play it through `music_track` in
their `map_stats` row: in a Map Studio project, `map_stats: {music: 100011}` in `project.yml`, which `oymap mod pack`
writes into `tables/maps.yml`. Another mod's new map may play it when its mod requires the track's mod. A mod track
plays only on new maps: a shipped map keeps the game's music (a patch of its `music_track` may name another track of
the game). `oymap mod check` and the game refuse a map that names a track no mod holds, a mod track on a shipped map,
or a track of a mod its own mod does not require.

Make the MP3 with any tool whose output you may share: `ffmpeg -i track.wav -c:a libmp3lame -b:a 128k -ar 44100
assets/music/<mod>_<name>.mp3`. Loops: the game repeats a map's track by the world's and the player's music settings,
so end the track where it can start again.

## Checks

- `oymap mod check <mod folder> --assets assets_dev`: every row of `sounds` by the game's own rule
  (`contentModSoundProblem`: range, from 30000, the `<mod>_` name, `positional`, its clip `assets/audio/<name>.wav` in
  the mod and no clip of that name in the game), every row of `music` (range, name, file, MP3 signature, size), each
  map's `music_track`, each `ambient_sound`'s clip; a warning for an MP3 in `assets/music/` that no row names. The
  check reads that a WAV is there; whether it decodes is the game's reader's (hear it in a window run, below).
- In play: a scenario's `assert: {music_track: N}` and `assert: {music_file: "@mods/<id>/assets/music/<name>.mp3"}`
  on the mod's map (`tests/scenarios/mods/bloodmoon_isle.yml`). Headless scenarios play no sound: hear the placed
  sounds in a window run with `OPENYAMM_AUDIO_TRACE=1` ([Desktop game runs](../../tools/RUN_GAME.md)), whose log
  shows each `play` of a placed sound and the `music-start` of the track with its file.

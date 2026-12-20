# Original MM8 map music: once per map entry

Investigated 2026-12-08 with Rizin disassembly, for GitHub issue 110 ("The background music is looping").

**MM8 plays a map's music once, when the map loads, and then stays silent until the next map load.** The music is a
CD audio track. The game asks the drive to play from that track's start to its end and never asks again: no timer,
frame step or end-of-track check restarts it. Entering another map or loading a save plays that map's track from its
start.

GrayFace's patches keep this by default: `MusicLoopsCount=1` in the shipped `mm8.ini` ("Set to 0 to play location
music in an infinite loop"), the same option in the MM6 and MM7 patches, and MMerge's `mm8.ini` also sets 1. OpenYAMM
follows the originals for MM6-MM8 (`music: repeat: false` in their `world.yml`); the Audio setting Map music
(`[audio] map_music`: `world`, `once`, `repeat`) overrides it. MM9 keeps its own rule (the song again after 10 s,
`docs/mm9_rework/MM9_AMBIENT_AUDIO_RE.md`).

## Binary evidence

Target: `mm8_orig/MM8-Rel.exe`, the executable verified against the supplied GOG installer. Preferred image base
`0x400000`.

```text
SHA-256: 5326d56459ca74126447bcfd07a8cc85a419663e2281500f0f043f13ffe77a0b
```

Names are research labels, not recovered symbols. See the [annotations](mm8_rel_5326d564_music.rz).

| VA | Observation |
| --- | --- |
| `0x4ea3a4` | Import slot of `AIL_redbook_play` (Miles `audio.dll`). The executable reads it at three call sites only: `0x4aa77c`, `0x4bf9e7`, `0x4625e5`. |
| `0x4aa701` | Play a track (method of the audio object at `0xfeb258`, track as its argument). It returns at once with `-nosound` or the music volume at 0. Otherwise it sets the CD volume, calls `AIL_redbook_stop`, reads the track's start and end with `AIL_redbook_track_info` and calls `AIL_redbook_play(start + 1, end)`: one track, which ends by itself. |
| `0x4aa782`-`0x4aa79a` | Stores the track's length in 1/128 s ticks at `+0x2d8` of the audio object. Nothing found reads it back (its other reference, `0x4a9d82`, clears it in the constructor). |
| `0x4ac503` | Play the current map's music: looks the map file name (`0x6f389c`) up in the map stats (`0x5e6d18`), reads its track byte (entry `+0x40`, 0x44-byte entries) and calls `0x4aa701`. |
| `0x45fe51` | The map loader calls `0x4ac503` after loading a map (new game, save load). |
| `0x45ff20` | Map transitions (`0x45fecc`, called from `0x4312c8` and `0x464225`) end with a jump to `0x4ac503`. |
| `0x496212` | The credits screen (`credits.txt`, `mm6title.pcx`) plays track 15 through `0x4aa701`. |
| `0x4bf9e7`, `0x4625e5` | The main menu (`mm6title.pcx`) plays track 14 directly with `AIL_redbook_play`. |

`0x4aa701` has no other caller, and `0x4ac503` has only the two callers above, so a finished map track stays silent
until a map loads again.

## Reproduce

```bash
rizin -q -e scr.color=0 -c "aaa; /r 0x4aa701; /r fcn.004ac503; pD 0xa0 @ 0x4aa701" docs/reverse_engineering/mm8_orig/MM8-Rel.exe
rizin -q -e scr.color=0 -c "/x a4a34e00" docs/reverse_engineering/mm8_orig/MM8-Rel.exe
```

The second command finds every read of the `AIL_redbook_play` import slot.

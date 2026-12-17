# Arcane guild interiors

The house pictures of the Arcane guilds, one per world, made 2026-12-08:

1. `extract_refs.sh`: reference frames from each world's own guild videos (`refs/`: MM6 `elemall`/`elemfire`, MM7
   `light`/`water`/`fire guild`, MM8 Ravenshore's spell shop `rsplshp`; `refs/probe.txt` their size and length).
2. `run_codex.sh` + `CODEX_BRIEF.md`: one Codex image generation per world with those frames as style references
   (`raw/arc6int.png`, `arc7int.png`, `arc8int.png`). MM6's shows its seated master, as the MM6 guild videos do; MM7
   and MM8 show the room (the proprietor portrait is drawn separately there).
3. `encode.sh`: 460 x 344 Theora house videos, 15 fps, 4 s, a gentle brightness pulse that loops, a silent Vorbis
   track (`out/<name>.ogv`, and the 460 x 344 still `out/<name>.png`).

Installed as `assets_dev/worlds/<world>/videos/Houses/<name>.ogv` by phase 5 of the
[Arcane implementation](../../../../devdocs/plans/ARCANE_IMPLEMENTATION.md).

## Animating a still house picture

The Oracle is an eight-second experiment with local motion. The portrait and camera stay still. The flames bend,
incense rises and the light inside the glass changes. [oracle.mjs](oracle.mjs) renders the frames. FFmpeg reads the
painting, scales the finished frames and encodes the loop. The original guild interiors above still use `encode.sh`
and its whole-picture brightness pulse. The Oracle exports are local previews and have no house binding.

### Tools and source

- Tested with Node.js 24.21.0 (built-in modules only), FFmpeg 8.0.1 and ffprobe. Use Bash for the commands below.
  FFmpeg needs `libtheora` and `libvorbis` for OGV, plus `libwebp_anim` for the optional browser preview.
- Keep the original 1448 × 1086 painting at `raw/oracle.png` beside the script. Git ignores both `raw/` and
  `out/`. Back up the painting separately. Its SHA-256 is
  `21bea56429bf25e8dcbc6d91a0e24ee950ef014b8a44e35a9f7193b4d1c382a6`.

### Reproduce the loop

Run from the repository root. Start with the larger OGV to inspect detail. The commands write to a fresh directory
and refuse to overwrite files. Node sends raw RGB pixels to stdout, so keep the pipe to FFmpeg.

```bash
set -o pipefail
D="$PWD/level_generation/projects/arcane_guilds/interiors"
OUT="$(mktemp -d)"
echo "$OUT"
ffmpeg -hide_banner -encoders | grep -E 'libtheora|libvorbis|libwebp_anim'
ffprobe -v error -show_entries stream=width,height "$D/raw/oracle.png"

node "$D/oracle.mjs" | ffmpeg -v error -n -f rawvideo -pix_fmt rgb24 -s 1448x1086 -r 30 -i - \
    -f lavfi -t 8 -i anullsrc=channel_layout=stereo:sample_rate=22050 \
    -vf scale=920:688:flags=lanczos,format=yuv420p -c:v libtheora -q:v 9 \
    -c:a libvorbis -q:a 2 -shortest "$OUT/oracle_920x688_30fps.ogv"

ffprobe -v error -count_frames \
    -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_frames:format=duration,size \
    -of compact "$OUT/oracle_920x688_30fps.ogv"
```

For the smaller OGV, change the output scale and filename in the encode and probe commands. For 15 fps, use
`-vf fps=15,scale=460:344:flags=lanczos,format=yuv420p`. Keep the input at 30 fps in every case so the timing stays
at eight seconds. The silent stereo track matches the existing house files.

For a looping browser preview at the painting's native size, use the same shell and run this command.

```bash
node "$D/oracle.mjs" | ffmpeg -v error -n -f rawvideo -pix_fmt rgb24 -s 1448x1086 -r 30 -i - \
    -c:v libwebp_anim -quality 94 -compression_level 3 -loop 0 "$OUT/oracle.webp"
```

These sizes were measured in `out/`. Other paintings will compress differently depending on detail and motion.

| File | Pixels | FPS | Frames | MiB |
|---|---|---:|---:|---:|
| `oracle.ogv` | 460 × 344 | 15 | 120 | 0.73 |
| `oracle_30fps.ogv` | 460 × 344 | 30 | 240 | 1.34 |
| `oracle_920x688_30fps.ogv` | 920 × 688 | 30 | 240 | 4.26 |
| `oracle.webp` | 1448 × 1086 | 30 | 240 | 15.75 |

### Adapt the technique to another painting

Copy the renderer under the new scene name. Set `source`, `width`, `height` and FFmpeg's input `-s` to match the
original painting. Measure positions in source pixels from the top left, with y increasing downwards. The masks,
colours and light positions below are specific to this composition. Keep only the effects the new scene needs.
Keep sample positions inside the image, including a one-pixel margin on the right and bottom for the four
neighbouring pixels that `sample` blends.

1. **Prepare the background once.** Keep `raw` untouched. In `plate`, remove the bright parts that will move.
   Each call to `render` resets `pixels` from this plate so light and motion never accumulate across frames.
2. **Anchor flames at their wicks.** Each `wicks` entry is `[x, y, flame height]`. Feather in nearby background
   samples over the painted tips. Choose the sampling side and bounds for each wick to avoid adjacent wax and
   book edges. In `candles`, a shared draft and separate phases vary lean, length and intensity. Draw a narrow
   bright core and a wider warm halo. Match the nearby reflected light to the same flicker.
3. **Isolate smoke by colour and position.** Here the blue excess over red within soft bounds estimates the
   violet smoke. Subtract that contribution from the plate. In `incense`, sample the extracted `vapor` at moving
   offsets that grow with distance above the censer mouth near (1249, 668). Add fading strands from the mouth.
   If the window moves, narrow the extraction area or adjust the background colour threshold.
4. **Keep the glass fixed.** In `orb`, rotate and rescale samples of the painted cloud around (1112, 741).
   Vary the angle with radius. Fade the effect out between radii 59 and 85 and mask the top and bottom.
   Exclude the stand from the sampled pixels too, or its gold trim will swirl through the cloud.
5. **Connect light to the scene.** `light` adds a soft elliptical glow. Its `bounce` parameter lets bright surfaces
   catch more light. Use the orb pulse on the desk and sleeve, and `glint` for brief highlights on gems.
6. **Close the loop.** Use `t = 2π × frame / frames` with integer cycle counts and fixed phase offsets. The renderer
   checks that frame 240 matches frame 0 within one level per colour channel, then emits frames 0 through 239.
   If changing the duration, update `frames` and the silent track's `-t` together at the chosen input frame rate.

### Review

Check the probe for Theora, Vorbis, eight seconds and the video frame count above. Watch several repeats at the
target size. Check the shortest flames for ghost tips, the smoke for moving stonework, the orb for a rotating rim
and the face for flicker. Review the transition from the last frame to the first. The renderer's wrap check covers
the raw frames only. Game playback and installation are separate checks.

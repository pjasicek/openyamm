# MM6's half-orc woman (girlg, character 91)

A seventh MM6 woman and the first half-orc in MM6 style: the dark leather doll and the photographic face of `girlb`
(from the branch `mm6-doll-heads`, before the MM6 outfits), green skin, amber eyes, pointed ears, and the hair of MM7's
green woman `7pc20`: a fringe of separate strands and long thin braids. No tusks; her upper canines are pointed and show
when she opens her mouth. `girlb` herself is unchanged.

| What | Name |
| --- | --- |
| Character row | 91 in `character_data.txt`: doll type 1, race 8 (half-orc), voice 58 (`7pc20`), no world (Custom) |
| Portraits | `girlg01`–`girlg56`, atlas `faces_girlg` (desktop and Android) |
| Paperdoll | `grlgbod`, `grlglhd`, `grlglhu`, `grlglho`, `grlgrhb`, `grlgrhd`, `grlgrhu` |
| Guild picture | `npc1589` |

## Files

- `source/` (not in git, as most pictures here): `girlb_layers/`, girlb's leather doll from the branch `mm6-doll-heads`,
  and the finished `portrait_master.png`.
- `women.py`, `prompts/woman_*.txt`: hair and ears of six candidates, painted by Qwen (`qwen_edit.py`, ComfyUI on port
  8188) over photographs of the elf's seeds in the game's framing (`base_in.py`). Woman 2 was chosen.
- `face_on.py`: girlb's photographic face set into them pixel by pixel. `green.py`: skin, eyes, lips and brows of a
  half-orc by numbers. `master.py`: the chosen woman in the game's framing (708 × 948, six times a frame) with a clean
  parting → `source/portrait_master.png`.
- `doll_green.py`: girlb's layers with green skin; the outfit is cut out by hand. `doll_head.py`,
  `prompts/doll_neck.txt`, `on_doll.sh`: the portrait as the doll's head; Qwen (seed 2, denoise 0.9) joins hair, neck
  and shoulders. `on_doll.sh` lays it on at 108 % (`../mm6_doll_heads_20261219/head_size.py`, 2026-12-29): from crown
  to chin it had 70 pixels, the other MM6 women have 74 to 82.
- `expressions.py`: every frame in words, and which frames are put together by numbers. `portrait_paint.py`: Qwen
  paints the frames from the master. `teeth.py`: the upper teeth of mouths that open only a little. `brow.py`: frame
  52 and raised brows. `skin_tone.py`: the master's green and the light of her irises in every frame. `eyes.py`: the
  master looking up, right and left, and an even white in all eyes. `tilt.py`: the head tilted back or forward.
  `portrait_frames.py`: paintings → 118 × 158 frames in the originals' oval, the drift of each painting taken back.
- `overview.py`: all frames with what the game shows them for and the face she makes (`FACES`).
- `helms.py`: the doll under every helm. `contact.py`, `review.py`, `doll_look.py`, `ingame.py`: sheets to look at.
- `install.py`: copies layers and frames, makes the guild picture and inserts the character row.
- `dolls/girlg/` (in git, added with `git add -f`): the chosen paintings for a later resolution, `qwen_doll_head.png`
  (960 × 1320) and `qwen_portrait_master.png` (708 × 948), her teeth (`qwen_teeth.png`, `qwen_teeth_open.png`, see
  the notes) and `comparison.png` (`compare.py`: MM7's `7pc20`, MMMerge's `girlb`, the half-orc).

## Steps

```
python base_in.py && python women.py                            # then prompts/woman_*.txt with qwen_edit.py
python face_on.py && python master.py                           # -> source/portrait_master.png
python doll_green.py work/doll/middle
python doll_head.py in work/doll/middle work/doll_head_in.png   # then prompts/doll_neck.txt with qwen_edit.py, seed 2
bash on_doll.sh 2                                               # -> work/doll/s2, copied to work/doll/final
python portrait_paint.py work/p                                 # about 25 s a frame
python teeth.py work/p                                          # frames 08, 21, 22 and 23
python brow.py work/p                                           # frame 52
python portrait_frames.py source/portrait_master.png work/p frames
python install.py doll portraits
python tools/cook_ui_textures.py                                # from the repo root; and again with --profile android
level_generation/ui/mm6_doll_heads_20261219/all_poses.sh 91 out.png       # five weapon poses in the game
```

## Notes

- Asked for an orc, Qwen paints computer game figures with tusks that point downwards, and brows like blades. Asked only
  to join the picture it changes the fringe. So face, colours and parting are made by numbers and only hair, neck and
  expressions are painted.
- Ears and braids stand outside girlb's outline, which `check_doll.py` reports as "outside" and which is wanted.
- All 40 helms and 54 armours sit right without offset rows.
- Teeth: every painting had its own, and words do not cure that ("a little longer" became fangs). A picture does: Qwen
  gets a mouth with the right teeth as image 2 (`TEETH`). `dolls/girlg/qwen_teeth_open.png`, a former painting of
  02, is the model for all open mouths, the mouth of 54 for the clenched teeth of 02 and 45 (`MODEL`).
- Where the mouth opens only a little, Qwen shrank the outer incisors and set the canines a fifth closer (89 to 93 of
  the 708 pixels from tip to tip instead of 113), or left them out. There `teeth.py` sets in the upper row of
  `dolls/girlg/qwen_teeth.png`, an early painting of 07 (`MOUTHS`; `mouth_grid.py` helps to read off the outline).
- Canines: they are what the eye goes to first, so every difference shows. The upper ones stand 14 to 19 of the 708
  pixels below the incisors, the lower ones 13 to 15 above their neighbours: pointed and plain to see, but shorter than
  the upper ones. Squeezed to 8 by numbers they were lost in the row, and the dark around them showed the edit.
- Turned head (25 to 29): the eyes went along with the head and looked past the viewer. A second edit of the mirrored
  painting (`prompts/gaze.txt`) turns only the eyes back.
- Irises of lowered or raised eyes were painted as glowing lamps; `skin_tone.py` holds them at the master's brightness,
  `IRIS` puts those of frame 20 into the shadow of the lids.
- A colour or a "dark gap" named in the words is painted as a thing of its own (a black drop on the lip, clown's
  cheeks).
- Seeds: 06, 24, 35, 37, 42, 43, 46 and 56 `--seed 2`, 07 and 50 `--seed 4`, 41
  `--seed 5`, all others seed 1.
- Raised eyebrows came out twice as thick and black, whatever the words said, and of 52 (one eyebrow raised) every seed
  drew a frown. `brow.py` draws up her own brows: on one side in 14 and 52, on both in 05, 10 and 34 (`WIDE`).
- Seen from below or above she became another woman: a short band of hair for a fringe, no braid around the head,
  round ears; or a hooked nose. So `tilt.py` tilts the head of a finished frame by a coarse depth map (30 to 33,
  `TILTED`), by eight to twelve degrees; from 15 on she looks squashed. 55 and 56 look straight ahead, 38 is
  painted from the master and 39 from 38.
- Sad mouths came out tearful in every seed, so 42 has the calm mouth of frame 01 (`CALM`).
- Every face goes by what the game shows it for ([portrait frames](../../../docs/modding/PORTRAIT_FRAMES.md)), not by
  the original frames, whose cursed one laughs. "Almost dead" in the words painted cuts and tears all over the face
  (49); with the teeth model she snarled instead of being startled, so 35 has a small open mouth without teeth.
- Drunk (06): girla's photographic frame shows a mad stare, but MM6's women smile tipsily there.
- Skin: single parts (chin, a cheek) turned a colder green than the neck. `same_place()` gives them the master's hue
  at the same place; not in 06, 08 and 09 (`SICK`). For 35 and 37-39 frame 01 is first laid on its side the same way.
- Blood on green skin was painted copper like a piercing; "dark crimson red, matt and opaque" is red.
- Cut-out: shine in black hair and the shaded inside of an ear are as grey as the backdrop. `portrait_frames.py`
  estimates the backdrop over the whole picture instead of taking one grey, and never cuts green skin.
- Frame 8 (poisoned) is a stronger green than her own skin (`TINT`), frame 12 (stone) is frame 01 in grey with a grain.
- Eyes: Qwen turned the outer eye further than the inner one (a squint), tore the eyes open to look up and drew black
  wings on the lids. So 17 to 19 are frame 01 with both irises moved by the same distance (`GAZE`), and 15, 16, 21 to
  24 and 40 are frame 01 with only the mouth and chin of their painting (`MOUTH`). The shaded outer corner of the
  white was a dark spot in the game; `clear_white()` lightens it in every frame.
- Computed: 13 (blink) is frame 01 with only the eyes of its painting, 04 (asleep) that head laid on its side, 11 that
  one with girla's bruises, 36 frame 10 sinking out of the picture.

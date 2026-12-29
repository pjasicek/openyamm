# MM6's elf girl (girlf, character 90)

A sixth MM6 woman and the first elf in MM6 clothing: the paperdoll of `girla` (red velvet suit, golden headband) with
a photographic face after MM7's brown-haired elf (`pc31`), blonde, with light blue eyes, long pointed ears and no
earrings. Chosen on 2026-12-28 from ten seeds with different faces (seed 8). `girla` herself is unchanged.

| What | Name |
| --- | --- |
| Character row | 90 in `character_data.txt`: doll type 1, race 7 (elf), voice 54 (as MM7's human woman `7pc08`), no world (picker: Custom) |
| Portraits | `girlf01`–`girlf56`, atlas `faces_girlf` (desktop and Android) |
| Paperdoll | `grlfbod`, `grlflhd`, `grlflhu`, `grlflho`, `grlfrhb`, `grlfrhd`, `grlfrhu` |
| Guild picture | `npc1588` |

## Files

- `source/` (not in git, as most pictures here): the chosen seed (`portrait_s8.png`, `doll_s8.png`), and from the branch
  `mm6-doll-heads` girla's photographic doll layers and her 56 photographic frames, and `girlb02.png`, girlb's frame 02.
- `master_in.py`, `prompts/crown.md`: the seed's portrait in the game's framing (708 × 948, six times a frame), its
  crown completed by Qwen → `work/master.png`.
- `expressions.py`: every frame in words, and the marks (eyes and mouth) that lay a head on a tilted frame.
- `portrait_paint.py`: Qwen paints the frames from the master (`qwen_edit.py`, ComfyUI on port 8188). POSED frames that
  build on another one (4 on 13; 32, 38, 55 on `BACK`, her head thrown back; 39 on 38) need that one first.
- `portrait_frames.py`: paintings → 118 × 158 frames in the originals' oval; the drift of each painting is taken back
  from the hair, headband and ears, so the head stands still between frames.
- `doll_front_in.py`, `prompts/doll_front.md`, `doll_front.py`: the doll's head looking straight ahead. The portrait
  master is set on the first doll painting's shoulders, Qwen (seed 3) joins hair and neck, and the painting is laid on
  girla's body layer. The light on the temple gets the cheek's tone: at doll size it was a grey line. Before that
  `../mm6_doll_heads_20261219/head_size.py` makes the head 108 % (2026-12-29): from crown to chin it had 69 pixels, the
  other MM6 women have 74 to 82, and under broad plate armour it looked too small.
- `helms.py`: the doll under every helm. `contact.py`: contact sheets.
- `install.py`: copies layers and frames, makes the guild picture and inserts the character row.
- `dolls/girlf/` (in git, added with `git add -f`): the chosen Qwen paintings as they came, for a later resolution:
  `qwen_doll_head_front.png` (960 × 1320, the doll's head), `qwen_doll_head.png` (the first one, turned a little, now
  only the shoulders under it) and `qwen_portrait_master.png` (708 × 948); and `comparison.png` (MM7's elf `pc31`,
  MMMerge's `girla`, the elf).

## Steps

```
python master_in.py                                             # then prompts/crown.md with qwen_edit.py
python doll_front_in.py source/doll_front_in.png                # then prompts/doll_front.md with qwen_edit.py, seed 3
python ../mm6_doll_heads_20261219/head_size.py dolls/girlf/qwen_doll_head_front.png source/doll_front_108.png 1.08 \
    --eyes 483,465.75 --chin 766.8 --base 936
python doll_front.py source/doll_front_108.png dolls/grlfbod.png
python portrait_paint.py work/p                                 # about 25 s a frame
python portrait_frames.py work/master.png work/p frames
python install.py doll portraits
python tools/cook_ui_textures.py                                # from the repo root; and again with --profile android
level_generation/ui/mm6_doll_heads_20261219/all_poses.sh 90 out.png       # five weapon poses in the game
```

## Notes

- Only the body layer is new; the arms are girla's. The ear tips stand up to eight pixels outside girla's outline, which
  `check_doll.py` reports as "outside" and which is wanted.
- All helms sit right without rows in `complex_item_picture_offsets.txt`: the eyes are where the first `girla` had
  them, and the head was scaled about them.
- A second picture beside the master brings its own woman along: 31, 33 and 35 painted over girla's frames lost the elf's
  face, an ear or the long hair. Every frame is an edit of the master or of a finished frame; another angle of view is
  asked for as the camera's place (`TILT`).
- Only for an expression a second picture helps (`MODEL`): 02 has the grimace of girlb's photographic frame, 49 the cry
  of MM7's `9pc60`, with "only her expression, not her face" in the words. "Wounded" or "almost dead" painted cuts all
  over the face, and a cry for help came with tears that were white dots in the game ("her cheeks are dry").
- `HOME` in `expressions.py` gives the turned and tilted heads their size and place, so no ear tip leaves the oval.
- Frame 8 (poisoned): Qwen leaves the ears rosy; `portrait_frames.py` gives them the green of the face and weakens it.
- Frame 12 (stone) is frame 01 in grey with a grain of its own. Taking the grain from girla's stone frame showed her
  earrings; painted by Qwen the hair stayed hair and the skin got holes.
- Frames 21, 22, 35, 42 and 46 are painted with `--seed 2`, 54 with `--seed 3`, all others with seed 1.
- Frames 11 (girla's bruises on frame 4) and 36 (frame 10 sinking out of the picture) are computed.
- Frames 13 (blink) and 17 (look up) are frame 01 with only the eyes of their painting (`EYES`): Qwen had moved the
  mouth and chin of the blink down by 1.25 and 1.75 pixels, so the face grew longer with every blink.

# Dungeon door glyph (lane MK, Hesper, 2026-11-27)

The marker of a known map entrance (`game/ui/GameplayMapEntrances.h`): `map-entrance` on the minimap (10 logical px)
and the journal map (12 logical px), `map-entrance-hover` while a journal pin is hovered or selected. Engine-wide art in
`assets_dev/engine/icons_x2/` (x2 tier, 24x24), drawn for any world whose world.yml contributes `map_entrances`.

- `gen.py gen`: one Codex image generation (`refs/`: the journal map design and the map pins), prompt in `state.json`,
  raw result `raw/door_v1.png`.
- `gen.py finish`: magenta key, crop, premultiplied downsample; `finished/` holds the 1:1 masters and
  `review_sheet.png`, `install/icons_x2/` the two installed files.

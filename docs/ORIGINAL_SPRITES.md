# Original monster sprites

An optional look: the MM6–MM8 monsters drawn from their original 2D bitmaps instead of the 3D models. Settings → Video →
Creatures → "Original monster sprites", `[video] original_monster_sprites`:

| Value | Look |
|---|---|
| `off` (default) | the 3D models |
| `x1` | the games' own bitmaps, pixel for pixel |
| `x2` | the same frames at twice the resolution, with finer detail |

## What it covers

- The monsters listed in `assets_dev/engine/original_sprites/index.yml`: every MM6, MM7 and MM8 monster whose every
  action the bitmaps hold. All others (MM9, Xeen, Hesper, pets, mods, later creatures) stay 3D in both looks.
- Only the drawing changes. The 3D binding still times the attacks and gives the aim heights, so
  combat, saves and co-op are the same, and two players of one game may use different looks
  (`ActorModelManifest::drawsOriginalSprite` is the one place that decides).
- Only on the maps of a world whose `world.yml` says `originalMonsterSprites: true` (MM6, MM7, MM8). MM9, Xeen and
  Hesper stay all 3D, also the MM6–MM8 people and guards that Xeen borrows.
- Not in a game with a scenario (Rise of Baa): its monsters stand on the MM6–MM8 maps and exist as models only, so such
  a game is all 3D (`GameApplication::applyOriginalMonsterSprites` holds both rules).
- One look is loaded at a time. With sprites, a listed monster's model is opened for its header alone (clip lengths and
  body height, which time the attacks); its meshes, textures and attachments are not loaded. With 3D no atlas is read.
- The choice works while the game runs (`GameApplication::applyOriginalMonsterSprites`; console `render original_sprites
  off|x1|x2`). `SpriteAtlasCache::showOriginalSprites` releases the other set's atlases at once and the views look their
  textures up again. Models that were already loaded stay in memory until the next map.
- A sprite has no sockets or materials: no casting glow at the hand, no burning body, no held item. Missiles start at the
  body.

## Files

`assets_dev/engine/original_sprites/atlases/<family>/` (`x1`, 141 MiB) and `assets_dev/engine/original_sprites_x2/atlases/
<family>/` (`x2`, 440 MiB) hold one atlas per creature family, shared by its tiers. Both sets have the same families,
frames, palettes and logical canvas, so they share `index.yml` and the frame tables; a unit test compares them.

- `manifest.json`: sprite atlas schema 2, `recolor_model: indexed_palette_v1`, `texture_profile: indexed`.
- `runtime/page-N.oyatlas`: the bitmaps' own 8-bit palette indices, trimmed and packed, R8 on the GPU and Zstandard on
  disk. `x1` is lossless; one level, the same file on every platform.
- `atlas/pal<ID>.rgba8`: the 256 colours of a palette, one per tier.

`fs_sprite_indexed` and `fs_sprite_indexed_outline` (`game/shaders/sprite_indexed.sh`) look the colour up. Indices cannot
be filtered or have mipmaps, so the shader averages colours over the screen pixel after the lookup; with texture
filtering off it takes one sample.

MM6's frame tables name their atlases already (`atlas:mm6_goblin/...`). MM7 and MM8 tables keep the native bitmap names;
`useOriginalSpriteAtlases` (`game/render/OriginalSprites.cpp`) points them at the atlases when a map loads.

## Rebuilding

The bitmaps come from the archived native sprites in `assets_legacy/`, never from restored x2 frames.

```sh
cmake --build build --target openyamm_sprite_atlas_cook -j16
python3 tools/cook_original_sprites.py          # writes assets_dev/engine/original_sprites
python3 tools/cook_original_sprites.py --check  # compares every pixel and colour with the bitmaps
```

Run it after changing a frame table, a monster's palette or the descriptors of MM6–MM8 monsters. The unit tests
(`*original sprite*`) fail when a table asks for a frame or palette the atlases do not hold.

## The 2× set

[The structural 2× method](../level_generation/creatures/sprite_x2_structural/README.md) builds it, with every frame in its
native place. Its README says how to install a rebuilt family. A creature added to `x1` needs its `x2` atlas too.

## Releases

Both folders are ordinary content of the engine package on every platform (`tools/packaging/packs.yml`, 3 and 8 packs),
the same files on desktop and Android. The user chose this on 2026-12-25 over an optional download, "for now".

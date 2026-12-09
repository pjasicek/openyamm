#!/usr/bin/env bash
# C-23, the Seedlight: copy mm8's mm8_m528.glb ("Will ' O Wisp A") as Kore's own file and give it the palette's
# `seedlights` skins and glows (no credits). The source is an effect body with no skins and no mask: two unlit, blended
# materials, the WispSmoke ring and the WispLight atlas (sparks, cores, flash glows). new_mask.py adds a working skin
# with an empty mask, add_region.py makes channel 0 (mote) the whole wisp, reskin.py keys it with --no-normalise (the
# sparks keep their designed brightness and take the key's hue; normalising lit the smoke into a bright olive cloud,
# work/try_wisp.png, 2026-12-05), and emission.py makes the WispLight atlas glow in each skin's palette glow, through
# its own brightness (scripts/glow_mask.py), so it blooms.
# Re-runnable: level_generation/creatures/kr_seedlight_claude/scripts/build.sh
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/kr_seedlight_claude
S=level_generation/creatures/kr_shared
X=level_generation/creatures/xeen_tiers_claude
python3 $S/copy_body.py --project $P --world mm8 --glb mm8_m528.glb \
    --expect-clips Standing,Walking,Attack,Hit,Death,Dead --expect-nodes Socket_Core
python3 $X/new_mask.py $P/source/mm8_m528.glb $P/work/masked.glb src
python3 $X/add_region.py $P/work/masked.glb $P/work/region_1.glb $P/scripts/mote_region.json --mask-preview $P/work/mask_1
python3 $S/reskin.py $P/work/region_1.glb $P/work/tiers.glb --family seedlights --from src --map mote=0 --drop-source \
    --no-normalise
python3 $P/scripts/glow_mask.py $P/source/mm8_m528.glb WispLight $P/work/glow_mask.png
# Each skin's glow from palette.yml (linear RGB); the first is also the default for the unreferenced source material.
mapfile -t COLORS < <(python3 -c "
import sys; sys.path.insert(0, '$S'); import palette as P
skins = list(P.load()['families']['seedlights']['skins'])
rgb = lambda s: ','.join(f'{c:.4f}' for c in P.glow('seedlights', s))
print('--color'); print(rgb(skins[0]))
for s in skins:
    print('--color'); print(f'{s}={rgb(s)}')")
python3 level_generation/creatures/claude_shared/emission.py $P/work/tiers.glb $P/export/kr_seedlight.glb \
    --material WispLight --mask $P/work/glow_mask.png --strength 0.8 "${COLORS[@]}"
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $P/export/kr_seedlight.glb
# monsters.yml's C rows (Corona Seedlight, Harvest Corona) carry size 1.2 and the build applies it.
python3 $S/copy_binding.py --project $P --world mm8 --source "Will ' O Wisp A" --model kr_seedlight.glb \
    --factor 1.0 --line "C-23, the Seedlight" \
    "KR Seedlight A=kr_seedlight_a" "KR Seedlight B=kr_seedlight_b" "KR Seedlight C=kr_seedlight_c" \
    "KR Seedlight II A=kr_seedlight_amber" "KR Seedlight II B=kr_seedlight_amber" "KR Seedlight II C=kr_seedlight_amber"
python3 $X/preview_tiers.py $P/export/kr_seedlight.glb $P/work/skins.png kr_seedlight_a kr_seedlight_b kr_seedlight_c \
    kr_seedlight_amber --size 260 --mesh 4 --mask
python3 $P/scripts/texture_preview.py $P/work/skins_textures.png $P/export/kr_seedlight.glb

#!/usr/bin/env bash
set -euo pipefail
p="$(realpath "$(dirname "$0")/..")"
w="$p/work"
r="$p/review/s3"
magick "$w"/check_full_{0,1,2,3}.png +append "$r/checker.png"
magick "$w"/check_{bands,skirt}.png +append "$r/checker_brocade.png"
for mode in clay check; do
    magick montage -tile 2x2 -geometry +0+0 "$w/${mode}"_{front,side,open,fist}.png "$r/${mode}_close.png"
done
magick montage -tile 5x2 -geometry 226x306+2+2 "$p"/requests/views/*.png "$r/flat_views.png"

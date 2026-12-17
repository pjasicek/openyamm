#!/usr/bin/env bash
# Run in output/xeen_loops after extracting xeenrenderscenes.rar there.
# Pass gallery stems to update individual clips, or omit them to render the full set.
set -euo pipefail
here=$(dirname "$(realpath "$0")")
mkdir -p site
clips=()
for source in xeenrenderscenes/*.png; do
    name=$(basename "$source" .png)
    name=${name//-/_}
    name=${name/temple*/temple}
    clips+=("site/$name.ogv")
    if (( $# )) && [[ " $* " != *" $name "* ]]; then continue; fi
    size=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$source")
    case "$size" in
        1448x1086) scale=920:688 ;;
        1710x920) scale=1280:688 ;;
        1494x1052) scale=978:688 ;;
        *) echo "Unexpected size $size for $name" >&2; exit 1 ;;
    esac
    echo "$name $size"
    ffmpeg -y -v error -i "$source" -c:v libwebp -quality 94 "site/$name.webp"
    ffmpeg -y -v error -i "$source" -vf scale=432:-2:flags=lanczos -c:v libwebp -quality 90 "site/$name-small.webp"
    if [[ "$name" == mageguild_cloudside ]]; then
        mkdir -p oracle/raw
        cp "$here/../../arcane_guilds/interiors/oracle.mjs" oracle/
        cp "$source" oracle/raw/oracle.png
        renderer=(node oracle/oracle.mjs)
    else
        renderer=(node "$here/animate.mjs" "$source" "$name" "$size")
    fi
    "${renderer[@]}" | ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s "$size" -r 30 -i - \
        -f lavfi -t 8 -i anullsrc=channel_layout=stereo:sample_rate=22050 \
        -map 0:v -c:v libx264 -threads 5 -preset fast -crf 15 -g 240 -pix_fmt yuv420p -movflags +faststart \
        "site/$name.mp4" -map 0:v -map 1:a -vf "scale=$scale:flags=lanczos,format=yuv420p" \
        -c:v libtheora -q:v 9 -c:a libvorbis -q:a 2 -shortest "site/$name.ogv"
done
if (( ${#clips[@]} != 11 )); then echo "Expected all eleven paintings" >&2; exit 1; fi
cp "$here/index.html" site/
zip -q -0 -j -FS -MM site/xeen-scenes.zip "${clips[@]}"

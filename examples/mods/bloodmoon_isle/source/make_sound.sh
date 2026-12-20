#!/usr/bin/env bash
# The Blood Moon Ghoul's idle howl: the game's MM7 ghoul alert (assets_dev/engine/audio/goulaware.wav)
# a fifth lower and slower, with a cave-like echo tail, written as the mod's own clip
# mods/bloodmoon_isle/assets/audio/bloodmoon_isle_ghoul_howl.wav (16-bit PCM, 22050 Hz, mono, as the game's clips).
# The sounds table row 38001 names it (tables/sounds.yml); the Ghouls' descriptors name it in aware_sound, which the
# game plays while a ghoul idles (its fidget sound).
#
#   bash make_sound.sh [<out.wav>]
#
# Needs ffmpeg. The filters: asetrate plays the 22050 Hz clip at 2/3 of its rate (lower and longer), aresample brings
# it back to 22050 Hz, aecho adds two quiet reflections (90 and 210 ms), apad leaves room for them and the last
# volume and alimiter keep the peak below full scale.
set -euo pipefail

source_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
core="${OPENYAMM:-}"
if [[ -z "$core" ]]; then
    for candidate in "$source_dir/../../../.." "$source_dir/../../openyamm"; do
        if [[ -f "$candidate/tools/install_model.py" ]]; then
            core="$(cd "$candidate" && pwd)"
            break
        fi
    done
fi
if [[ -z "$core" ]]; then
    echo "make_sound.sh: cannot find the OpenYAMM checkout: set OPENYAMM=<core>" >&2
    exit 1
fi

out="${1:-$source_dir/../mods/bloodmoon_isle/assets/audio/bloodmoon_isle_ghoul_howl.wav}"
mkdir -p "$(dirname "$out")"
filters="asetrate=14700,aresample=22050,apad=pad_dur=0.4"
filters+=",aecho=0.8:0.75:90|210:0.32|0.18,volume=1.4,alimiter=limit=0.9"
ffmpeg -hide_banner -loglevel error -y -i "$core/assets_dev/engine/audio/goulaware.wav" -af "$filters" \
    -ac 1 -ar 22050 -c:a pcm_s16le -map_metadata -1 -fflags +bitexact -flags:a +bitexact "$out"
echo "wrote $out"

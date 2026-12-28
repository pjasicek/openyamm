#!/usr/bin/env bash
# film_old.sh <clip,clip> <step> <views> <out> [glb] [club]: films a candidate with the severed arm in the fist (leadf_film.py), for the clip review
D="$(cd "$(dirname "$0")" && pwd)"; P="$D/../.."; B=$P/work/before_claude
exec /snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$P/../opus_wave/leadf_film.py" -- "${5:-$B/mm7_m438.glb}" "$P/work/film/$4" "$1" "$2" "$3" "${6:-$B/mm7_m438_forearm_astra.glb}" Sword

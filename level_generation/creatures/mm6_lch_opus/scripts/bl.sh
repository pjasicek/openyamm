#!/usr/bin/env bash
# bl.sh <cap GB> <script.py> [args]: one Blender script of this project, on the second machine when its slot is free (exit 75: busy), else in a heavy slot here
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; c=$1; s=$2; shift 2; F='^(Fra:|Saved:|Time:|$|Blender )|INFO|DEBUG|ALSA'
o=$("$P/../opus_wave/server_blender.sh" mm6_lch_opus -- --python "$P/scripts/$s" -- "$@" 2>&1); r=$?
if [ $r -ne 75 ]; then grep -v -E "$F" <<< "$o"; exit $r; fi
"$P/../opus_wave/heavy3.sh" "$c" /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$P/scripts/$s" -- "$@" 2>&1 | grep -v -E "$F"

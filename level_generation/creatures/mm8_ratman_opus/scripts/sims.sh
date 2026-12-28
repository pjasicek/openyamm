#!/usr/bin/env bash
# sims.sh <garment> <tag> key=value...: one cloth run on the bench server or here
set -u; S="$(cd "$(dirname "$0")" && pwd)"; W="$S/../work"; g=$1; t=$2; shift 2
exec bash "$S/../../opus_wave/wave_heavy.sh" h 6 /snap/bin/blender -b --python "$S/cloth_sim.py" -- "$g" "$W/$t.npz" "$@"

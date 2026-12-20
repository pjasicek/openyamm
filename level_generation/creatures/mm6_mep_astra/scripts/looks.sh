#!/bin/bash
set -eu
s="$(dirname "$(realpath "$0")")"
bash "$s/rebuild.sh" py look -12 40_16 45_20 60_35
worker=contact bash "$s/rebuild.sh" blender skin 1 Look40_16 Look45_20 Look60_35

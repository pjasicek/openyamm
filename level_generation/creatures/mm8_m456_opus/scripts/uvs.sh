#!/usr/bin/env bash
# uvs.sh: UVs of the three sets from $WORKDIR/frozen, then their geometry goes into the freeze (once).
P=$(dirname "$(dirname "$(realpath "$0")")"); D=$P/scripts; K=$P/${WORKDIR:-work}; set -e
bash $P/../opus_wave/heavy3.sh 12 env N=5 W=600 TH=6 LIMIT=3000 bash $D/steps.sh "uv.py Body $1 | uv.py Head $1 | uv.py Sword $1"
for s in Body Head Sword; do [[ -e $K/frozen/geo_$s.npz ]] || cp "$K/geo_$s.npz" "$K/frozen/geo_$s.npz"; done; ls -la "$K/frozen"

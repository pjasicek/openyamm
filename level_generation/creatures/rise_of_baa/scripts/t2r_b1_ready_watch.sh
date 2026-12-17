#!/usr/bin/env bash
# T -> R phase, lane B1: print one READY line per family when its prep has written the uploads Meshy needs
# (texturing/uv_rob1_body_upload.glb, and with "head" also texturing/uv_head1_body_upload.glb and the head AO),
# with the layout numbers from the prep queue's texture-quality lines. Exits when all families are ready (6 h limit).
# Usage: t2r_b1_ready_watch.sh "<family[:head]> ..."     e.g. "ghoul:head harpy:head storm_elemental"
set -uo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
pending=$1
for i in $(seq 1 1440); do
    left=""
    for spec in $pending; do
        f=${spec%%:*}; P=$C/rob_${f}_claude; ok=1
        [ -f "$P/texturing/uv_rob1_body_upload.glb" ] || ok=0
        if [ "$spec" != "$f" ]; then
            [ -f "$P/texturing/uv_head1_body_upload.glb" ] && [ -f "$P/textures/tp_head_ao_1k.png" ] || ok=0
        fi
        if [ $ok = 1 ]; then
            echo "READY $f $(date +%H:%M:%S)"
            python3 "$P/scripts/layout_check.py" "$P/work/uv_rob1.npz" 2>&1 | tail -1 | sed "s/^/  body /"
            [ -f "$P/work/uv_head1.npz" ] && python3 "$P/scripts/layout_check.py" "$P/work/uv_head1.npz" 2>&1 | tail -1 | sed "s/^/  head /"
        else
            left="$left $spec"
        fi
    done
    pending=$left
    [ -z "${pending// /}" ] && exit 0
    sleep 15
done
echo "TIMEOUT waiting for:$pending"

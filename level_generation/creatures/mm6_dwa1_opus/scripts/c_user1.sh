#!/usr/bin/env bash
# c_user1.sh <before|after> [attack arm death]: film strips of the right arm for the review of 25 December -> review/user1/. tview.py poses the axe from CLIPS, so the clips must be those of the GLB.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_dwa1_opus; W=$P/../opus_wave; O=$P/review/user1; mkdir -p $O; t=$1; shift; export TMPDIR=$P/work/tmp
[[ $t == before ]] && G=$P/work/before_user1/mm6_dwa1.glb C=work/before_user1/clips.npz || G=$P/export/mm6_dwa1.glb C=${CL:-work/clips.npz}
run() { local px=$1 out=$2; shift 2; local A=(--background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/tview.py -- $G $out a "$@"); local i
 for i in 1 2 3 4 5 6; do bash $W/on_server.sh env CLIPS=$C PX=$px /snap/bin/blender "${A[@]}" > $out.log 2>&1; grep -h "VIEW\|Error" $out.log && return; grep -q busy $out.log || { tail -3 $out.log; return; }; sleep 25; done; echo "server busy: $out"; }
for k in "$@"; do case $k in
 attack) for v in front:0:3:-.12,-.25,1.02 side:-90:3:-.12,-.30,1.02; do IFS=: read n az el at <<< $v; run 520 $O/attack_${n}_$t.png $(for f in $(seq 12 23); do echo Attack:$f:$az:$el:$at:1.35; done); done;;
 sweep) for v in front:0:3:-.12,-.1,.98 side:-90:3:-.12,-.1,.98; do IFS=: read n az el at <<< $v; run 420 $O/sweep_${n}_$t.png $(for f in 1 2 3 4 5 6 7 8 9 10 11 12; do echo Attack:$f:$az:$el:$at:1.5; done); done;;
 death) for v in front:0:8:-.05,-.35,.60 side:-90:8:-.05,-.35,.60; do IFS=: read n az el at <<< $v; run 420 $O/death_${n}_$t.png $(for f in $(seq 11 22); do echo Death:$f:$az:$el:$at:1.7; done); done;;
esac; done
$P/../claude_shared/gltf_venv/bin/python -B - $O $t "$@" <<'E2'
import sys
from pathlib import Path
from PIL import Image, ImageDraw
O, t, *ks = sys.argv[1:]; F = dict(attack=range(12, 24), sweep=range(1, 13), death=range(11, 23))
for k in ks:                                               # twelve frames in two rows, with the time
    for v in ('front', 'side'):
        f = Path(O) / f'{k}_{v}_{t}.png'
        if not f.exists(): continue
        m = Image.open(f).convert('RGB'); h = m.height
        if m.width != 12 * h: continue
        o = Image.new('RGB', (6 * h, 2 * h)); d = ImageDraw.Draw(o)
        for i, q in enumerate(F[k]): o.paste(m.crop((i * h, 0, i * h + h, h)), (i % 6 * h, i // 6 * h)); d.text((i % 6 * h + 8, i // 6 * h + 8), f'{t} {q / 30:.3f} s', fill=(255, 255, 0), font_size=22)
        o.save(f)
E2

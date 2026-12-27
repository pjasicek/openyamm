# c_stop.sh [clips|weights]: everything of STOP A from the shape on, in order, one state for all pictures and numbers (about 20 minutes). Log: work/tmp/stop.txt. Stops at the first step that fails.
set -o pipefail; D=$(dirname $(readlink -f $0)); P=$D/..; W=$P/../opus_wave; T=$P/work/tmp; GP=$P/../claude_shared/gltf_venv/bin/python
die() { echo "STOPPED at: $1"; exit 1; }
if [ "$1" = "" ]; then $W/heavy3.sh 6 bash $D/c_low.sh all > $T/low.txt 2>&1 || die model; grep -E "LOW 1|turned quads|CAGE" $T/low.txt | cut -c1-120; fi
if [ "$1" = weights ]; then $W/heavy3.sh 6 $GP $D/tunic_weights.py || die weights; else $W/heavy3.sh 6 bash -c "source $D/env.sh; B rig_mesh.py | grep -E 'RIG|rror'; bash $D/c_clips.sh full > $T/cl1.txt; $GP $D/tunic_weights.py; bash $D/c_clips.sh full > $T/cl2.txt; $GP $D/tunic_weights.py" || die clips      # the last pass: shares on the final poses; the clips do not depend on them
grep -E "rror" $T/cl1.txt $T/cl2.txt && die "clip errors"; grep -E "MERGED|beard" $T/cl2.txt
fi
python3 $D/winding.py || die "a part is inside out"
bash $D/c_export.sh || die export
echo "== stretch"; python3 $D/stretch.py | grep -v '^ ' | cut -c1-420; python3 $D/knee.py
bash $D/run.sh c_gate.sh > $T/gate.txt || die gate; grep -v LOOK $T/gate.txt | cut -c1-250; echo "== look corners with the axe or an arm in something:"; grep -E "LOOK.*(axe|arm|hand)" $T/gate.txt
bash $D/run.sh c_glb.sh > $T/glb.txt || die glb; grep -v '^SEE  ' $T/glb.txt
$W/heavy3.sh 8 python3 $P/../claude_shared/postprocess/gait_gate.py --world mm6 --model mm6_dwa1.glb --candidate $P/work/clay.glb --set walking=Walk2 --set run=Run2 --set sprint=Sprint > $T/stride.txt; echo "stride gate $?"; tail -2 $T/stride.txt
for s in c_view.sh c_film.sh c_front.sh c_sheet.sh c_pair.sh c_strips.sh c_cull.sh c_glbcull.sh c_detail.sh; do bash $D/run.sh $s || die $s; done; python3 $D/sheet.py; echo STOP-A-DONE

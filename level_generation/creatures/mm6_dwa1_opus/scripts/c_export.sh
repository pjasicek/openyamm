# c_export.sh: writes work/clay.glb. On this PC through heavy3.sh, not on the server; the gates of c_glb.sh refuse an older file
D=$(dirname $(readlink -f $0)); $D/../../opus_wave/heavy3.sh 4 $D/../../claude_shared/gltf_venv/bin/python $D/export_clay.py; r=$?; [ $r = 0 ] || echo "EXPORT FAILED $r"; exit $r

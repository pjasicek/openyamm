#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp      # /tmp is at its quota
# motion.sh: clips, clay GLB, pose strips, gate on the real meshes, films of the hands, openings test (after rig_mesh.py)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; R=$P/review; S=$R/strips; mkdir -p $S; PY=$P/../claude_shared/gltf_venv/bin/python; export OPENBLAS_NUM_THREADS=1
CL() { "$P/../opus_wave/on_server.sh" "$PY" -W ignore $P/scripts/clips.py > "$1" 2>&1; c=$?; [[ $c == 75 ]] && { $PY -W ignore $P/scripts/clips.py > "$1" 2>&1; c=$?; }; return $c; }      # the second machine first
CL $P/work/logs/clips.log || { tail -5 $P/work/logs/clips.log; exit 1; }
$PY -W ignore $P/scripts/export_clay.py > $P/work/logs/export_clay.log 2>&1; B=${B:-$(sed -n 's/.*peak frame \([0-9]*\).*/\1/p' $P/work/logs/clips.log)}
LIMIT=900 TAIL=60 $P/scripts/b.sh "seq.py strip.py $S/attack.png Attack:front:12 Attack:right:12 + strip.py $S/kick.png Kick:front:12 Kick:right:12 + strip.py $S/hit.png Hit:front:10 Hit:right:10 + strip.py $S/stand.png Standing:front:4 Standing:tq:4 Standing:left:4 + strip.py $S/walk.png Walking:front:10 Walking:right:10 + strip.py $S/jog.png Jog:front:10 Jog:right:10 + strip.py $S/fidget.png Fidget:front:12 Fidget:right:12 + strip.py $S/death.png Death:front:12 Death:right:12" \
 "hand_gate.py" "see_through.py $P/work/clay.glb" "seq.py film.py $S/traj.png traj Attack $B + film.py $S/attack_handR.png hand Attack R 0,6,12,16,19,22,$((B-2)),$((B-1)),$B,$((B+1)),$((B+2)),$((B+5)),40,46 + film.py $S/attack_handL.png hand Attack L 12 + film.py $S/fidget_handL.png hand Fidget L 12 + film.py $S/kick_handR.png hand Kick R 12"

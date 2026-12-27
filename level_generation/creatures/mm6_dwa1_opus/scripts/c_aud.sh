source $(dirname $0)/env.sh; GP=$P/../claude_shared/gltf_venv/bin/python
[ "$1" = all ] && { B body.py | grep -E "haft|thumb|finger ang"; B cloth.py | tail -2 | cut -c1-200; B parts.py | tail -2| cut -c1-200;  B head.py | tail -2| cut -c1-200; B high.py|tail -1; B low.py | grep LOW; B rig_mesh.py; }
$GP $P/scripts/donor.py | grep clips; AUDITION=1 FAST=1 $GP $P/scripts/clips.py | tail -5 | cut -c1-200
B strip.py $P/review/aud_attack.png clip=work/fast.npz Kchop:tq:10 Kchop:left:10 chop:tq:10 chop:left:10; B strip.py $P/review/aud_death.png clip=work/fast.npz Kfall1:tq:10 Kfall1:left:10 fall1:tq:10; B strip.py $P/review/aud_rest.png clip=work/fast.npz stand:tq:3 Kidle:tq:10 flinch:tq:10 Kflinch:tq:10 Kflinch2:tq:10; exit 0

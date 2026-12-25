#!/usr/bin/env bash
# codex_all.sh <set ...>: codex_repaint.sh for each set as soon as all its renders exist (the shared Codex slots limit them)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus; V=$P/work/frozen/views
one() { l=$(python3 - $1 <<'X'
print(dict(braid='right',blouse='right',skin='right',sash='right',arml='little',armr='little').get(__import__('sys').argv[1],'right'))
X
); for i in $(seq 200); do [[ -s $V/$1_$l.png && -s $V/views_$1.json ]] && { sleep 4; bash $P/scripts/codex_repaint.sh $1; return; }; sleep 5; done; echo "no renders for $1"; }
for s in "$@"; do one $s & done; wait

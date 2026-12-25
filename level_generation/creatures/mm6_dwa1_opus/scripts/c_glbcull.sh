source $(dirname $0)/env.sh; TAIL=20 B glbcull.py $P/work/clay.glb $P/review/b_cull_glb.png | grep -E "CULL|rror"; exit 0      # the exported file with back faces hidden, on magenta: every hole shows

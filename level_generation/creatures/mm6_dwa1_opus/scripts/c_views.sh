source $(dirname $0)/env.sh      # c_views.sh [set ...]: the renders for the painter, three sets at once
L=${*:-tunic leather arms legs face beard hair helmet}; for s in $L; do TH=6 B repaint_views.py $s | grep -E "SET|rror|line" & while [ $(jobs -rp | wc -l) -ge 3 ]; do wait -n; done; done; wait; exit 0

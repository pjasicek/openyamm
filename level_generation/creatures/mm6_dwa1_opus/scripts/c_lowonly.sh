source $(dirname $0)/env.sh; B low.py | cut -c1-900; for s in "$@"; do bash $P/scripts/$s; done; exit 0      # c_lowonly.sh [picture chains]: the game mesh alone, then pictures

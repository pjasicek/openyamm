source $(dirname $0)/env.sh; B head.py | cut -c1-300 && B high.py && bash $P/scripts/c_beard.sh && bash $P/scripts/c_yoke.sh      # c_head.sh: from the head on, with pictures of beard and yoke; low.py last
B low.py | cut -c1-900; bash $P/scripts/c_beard.sh; bash $P/scripts/c_yoke.sh; exit 0

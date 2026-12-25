source $(dirname $0)/env.sh; while read l; do B $l < /dev/null | grep -i error; done < $P/work/tmp/strips.txt; exit 0      # strips listed in work/tmp/strips.txt

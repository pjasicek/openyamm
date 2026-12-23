# head.py alone and three close views of the detailed head -> review/head_high.png
source $(dirname $0)/env.sh; B head.py; S $P/work/head.blend $P/review/head_high.png views=front,left,back zoom=head res=900

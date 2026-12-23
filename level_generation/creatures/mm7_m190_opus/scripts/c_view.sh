# c_view.sh name "zoom=h,w,c" specs...: one strip of close pictures
source $(dirname $0)/env.sh; n=$1; shift; B strip.py $P/review/$n.png "$@"

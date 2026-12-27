source $(dirname $0)/env.sh      # c_axeview.sh: the render of the axe for the painter
B axe_view_paint.py | grep -iE "rror|Saved"; exit 0

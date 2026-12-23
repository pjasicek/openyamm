#!/bin/bash
# girlc's left arm (right on the picture): skin, cuff and glove of arm_dress.py (after curve_girlc.sh)
"${PY:-python}" arm_dress.py 43 $1 --skin 268 --joint 296 --own 308 \
  --cuff-A 257.5,311.5,282.5,315.5,10 --old-A 311,327 --wrist-A 378 \
  --cuff-B 258,306.5,285,305.5,10 --old-B 304,319 --wrist-B 384

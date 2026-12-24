#!/bin/bash
# game mesh, quiver, rig and the stand again after a change of the forms; then two quick looks
cd "$(dirname "$0")/.."; ./py garments.py > work/logs/garments.log 2>&1 || tail -3 work/logs/garments.log; ./py headgear.py > work/logs/headgear.log 2>&1 || tail -3 work/logs/headgear.log
./py low.py > work/logs/low.log 2>&1; grep "LOW\|Error" work/logs/low.log | cut -c1-560; ./py quiver.py > /dev/null; ./py rig_mesh.py; ./py stand.py | grep -v pelvis

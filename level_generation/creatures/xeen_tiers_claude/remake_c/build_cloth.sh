#!/usr/bin/env bash
# The cloth capes (polish pass): xeen_dwa1_cloaked.glb and xeen_ske_a.glb from the installed bodies, then the helm's
# corpse correction on the skeleton; the gates after. Scratch in output/xr-rebind-c.
set -e
cd "$(dirname "$0")"
mkdir -p ../../../../output/xr-rebind-c
A=../../../../assets_source
python3 cloth_cape.py cloth_dwa.json --report cloth_dwa_report.json
python3 cloth_cape.py cloth_ske.json --report cloth_ske_report.json
python3 helm_rest.py export/xeen_ske_a.glb ../../../../output/xr-rebind-c/ske_a_helm.glb export/xeen_ske_helm.glb
mv ../../../../output/xr-rebind-c/ske_a_helm.glb export/xeen_ske_a.glb
python3 cloth_clearance.py export/xeen_dwa1_cloaked.glb --attach $A/worlds/mm6/models/mm6_dwa1_axe.glb@Axe > cloth_dwa_clearance.txt
python3 cloth_clearance.py export/xeen_ske_a.glb --attach export/xeen_ske_helm.glb@mixamorig:Head \
    --attach export/xeen_ske_shield.glb@mixamorig:LeftForeArm --attach $A/worlds/mm6/models/mm6_ske_sword.glb@Sword \
    > cloth_ske_clearance.txt
for f in xeen_dwa1_cloaked xeen_ske_a; do
    python3 seam_check.py export/$f.glb > ${f}_keys.txt
    python3 fine_floor.py export/$f.glb Death Dead >> ${f}_keys.txt
done

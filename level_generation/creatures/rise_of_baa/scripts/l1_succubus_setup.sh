#!/bin/bash
# Lane L1 batch 3: set up the Succubus project (V of the witch, N4): lease, progress file, TIERS.md, raw folder.
set -u
REPO=/home/pjasicek/github/OpenYAMM
P=$REPO/level_generation/creatures/rob_succubus_claude
mkdir -p $P/references_hd/raw $P/references_hd/work
python3 $REPO/tools/creature_workspace.py claim --project $P --identity engine:rob_succubus --owner rob_L1 \
    | tee $P/references_hd/work/lease_claim.txt | tail -n 3
if [ ! -f $P/creature_3d_progress.json ]; then
    printf '{\n  "project": "rob_succubus_claude",\n  "kind": "V of rob_witch (N4): the witch mesh plus horns",\n  "references_hd": {}\n}\n' \
        > $P/creature_3d_progress.json
fi
cat > $P/references_hd/TIERS.md <<'EOF'
# rob_succubus tiers (lane L1, 2026-12-10)

- A: Succubus (777), Maestro `xm1222`, folder `references_hd/`

One monster, one sprite set `xm1222`: one master set. A V of the witch (N4): the witch's mesh (built from
`rob_witch_claude/references_hd/` tier A masters) plus a pair of large black lyre-shaped horns drawn in place on the
head. Maestro's feathered collar is painted onto the pauldrons, the cape's black-to-blood-red colours onto the skirt
panels, and the bodice stays a full black lace bodice (Maestro's top leaves the midriff bare): differences from
Maestro on this mesh. Her hair keeps the witch's long wavy outline, painted black (Maestro's is an updo). The staff is
a prop.

Read from `rise_of_baa/work_l1/b3/succubus.png` (Maestro's xm1222 over the witch's xm1220).
EOF
echo "setup done"

#!/bin/bash
# Lane L1, 2026-12-11: set up the Archdevil and Executioner projects (V of the Baa devil, briefs from L2): lease,
# progress file, raw folders, TIERS.md.
set -u
REPO=/home/pjasicek/github/OpenYAMM
for f in archdevil executioner; do
    P=$REPO/level_generation/creatures/rob_${f}_claude
    mkdir -p $P/references_hd/raw $P/references_hd/work
    if [ ! -s $P/references_hd/work/lease_token.txt ]; then
        python3 $REPO/tools/creature_workspace.py claim --project $P --identity engine:rob_$f --owner rob_L1 \
            > $P/references_hd/work/lease_claim.json
        python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['token'])" $P/references_hd/work/lease_claim.json \
            > $P/references_hd/work/lease_token.txt
    fi
    if [ ! -f $P/creature_3d_progress.json ]; then
        printf '{\n  "project": "rob_%s_claude",\n  "kind": "V of rob_devil (L2 part brief)",\n  "references_hd": {}\n}\n' $f \
            > $P/creature_3d_progress.json
    fi
    echo "$f: lease $(cat $P/references_hd/work/lease_token.txt)"
done
mkdir -p $REPO/level_generation/creatures/rob_executioner_claude/references_hd/prop_scythe/raw
cat > $REPO/level_generation/creatures/rob_archdevil_claude/references_hd/TIERS.md <<'EOF'
# rob_archdevil tiers (lane L1, 2026-12-11)

- A: Archdevil (672, "Arch A", boss), Maestro `xm1430`, folder `references_hd/`

One tier, no B/C masters (L2's BRIEF.md). A V of the Baa devil: the devil's body, stance and open hands (not
Maestro's crossed arms), with ram horns, black swept-back hair and goatee, flame-marked yellow eyes, layered black
pauldrons, a black cuirass with red sigils, chain bracers, a long black tabard front and back, hip tassets, black
leggings and flame-filigree shin greaves over chained calves. No whip. The head turnaround follows after the body
masters pass review.
EOF
cat > $REPO/level_generation/creatures/rob_executioner_claude/references_hd/TIERS.md <<'EOF'
# rob_executioner tiers (lane L1, 2026-12-11)

- A: Archdevil A/B/C (667-669, 671), Maestro `xm1024`, folder `references_hd/`

One palette and one tint for every row: one master set; B and C become colour ramps (L2's BRIEF.md). A V of the Baa
devil: the devil's body standing on both feet (Maestro's floats with a raised knee), deep maroon skin, open-twist
ivory horns, burning eyes, a black scale vest with gold skull and pentagram, spiked shoulder caps, wristbands,
pteruges over a scale underskirt and olive-gold skull greaves. The scythe is a prop: `prop_scythe/`.
EOF

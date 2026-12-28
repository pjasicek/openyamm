#!/usr/bin/env bash
# codex_repaint.sh <set ...> : paint the four renders of each set (references_repaint_claude/CODEX_BRIEF.md); the shared Codex slots limit them
R=/home/pjasicek/github/OpenYAMM; D=level_generation/creatures/mm7_m470_astra; P=$R/$D; L=$P/work/claude/logs; export TMPDIR=$P/work/claude/tmp
one() { s=$1; I=(); for v in front left back right; do I+=(-i $P/work/claude/repaint/${s}_$v.png); done
    case $s in face|scalp|mane|chest|arms|hands|thumbs|feet) I+=(-i $P/work/claude/design_skin.png);; *) I+=(-i $P/work/claude/design_suit.png);; esac
    for x in ${REF:-}; do I+=(-i $P/references_repaint_claude/$x.png); done
    $R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1700 codex exec "Follow the brief in $D/references_repaint_claude/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order front, left, back, right, then the design image. ${EXTRA:-} Produce the four images with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
        -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $L/codex_$s.md "${I[@]}" < /dev/null > $L/codex_$s.log 2>&1
    echo "== codex $s -> $?"; ls $P/references_repaint_claude/${s}_*.png; }
for s in "$@"; do one $s & sleep 2; done; wait

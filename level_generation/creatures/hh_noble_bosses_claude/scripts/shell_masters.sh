#!/usr/bin/env bash
# Codex shell masters for one boss (inputs: five guides, s01 style, the boss concept). Usage: shell_masters.sh <boss>
cd /home/pjasicek/github/OpenYAMM
b=$1; P=level_generation/creatures/hh_noble_bosses_claude/references_hd/$b; G=$P/guides
until [ -f $G/mesh_tq.png ]; do sleep 20; done; sleep 5
level_generation/creatures/claude_shared/codex_slot.sh codex exec -s workspace-write -C $PWD --skip-git-repo-check \
  -i $G/mesh_front.png -i $G/mesh_left.png -i $G/mesh_back.png -i $G/mesh_right.png -i $G/mesh_tq.png \
  -i level_generation/projects/hesper_hive/concept/art/raw/s01_creatures.png -i design/kreegan_world/concepts/monsters/boss_$b.png \
  > $P/codex_run.log 2>&1 <<< "Follow the brief in $P/CODEX_BRIEF.md exactly. The attached images are its inputs 1-7 in order. Produce the images with your built-in image generation tool and save them as specified."
echo "SHELL_MASTERS $b $?"

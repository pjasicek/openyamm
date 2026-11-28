#!/bin/bash
# The Hesper certificate's Codex session (BRIEF.md), one worker, two candidates, through the shared Codex slots.
cd /home/pjasicek/github/OpenYAMM
H=level_generation/projects/hesper_hive/art/ui/certificate
echo "Follow the brief $H/BRIEF.md exactly. The attached images are its inputs, in this order: guide.png, refs/6winbg.png, refs/7winbg.png, refs/xeen_cert.png, refs/o06_cleansed.png. Produce the images with your built-in image generation tool and save them as specified. Do not edit, move or delete any other file." | \
level_generation/creatures/claude_shared/codex_slot.sh codex exec -s workspace-write -C /home/pjasicek/github/OpenYAMM --skip-git-repo-check \
  --add-dir /home/pjasicek/.codex/generated_images \
  -i $H/guide.png -i $H/refs/6winbg.png -i $H/refs/7winbg.png -i $H/refs/xeen_cert.png -i $H/refs/o06_cleansed.png \
  > $H/raw/hesper_cert_codex_run.log 2>&1
echo "exit $?" >> $H/raw/hesper_cert_codex_run.log

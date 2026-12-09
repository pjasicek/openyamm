#!/bin/bash
# The Kore certificate's Codex session (BRIEF.md), one worker, two candidates, through the shared Codex slots
# (copied from Hesper's art/ui/certificate/run_codex.sh, pointed at Kore).
cd /home/pjasicek/github/OpenYAMM
C=level_generation/projects/web_world2/kore/art/ui/certificate
echo "Follow the brief $C/BRIEF.md exactly. The attached images are its inputs, in this order: guide.png, refs/6winbg.png, refs/7winbg.png, refs/xeen_cert.png, refs/hhwinbg.png, refs/s04_night_garden.png. Produce the images with your built-in image generation tool and save them as specified. Do not edit, move or delete any other file." | \
level_generation/creatures/claude_shared/codex_slot.sh codex exec -s workspace-write -C /home/pjasicek/github/OpenYAMM --skip-git-repo-check \
  --add-dir /home/pjasicek/.codex/generated_images \
  -i $C/guide.png -i $C/refs/6winbg.png -i $C/refs/7winbg.png -i $C/refs/xeen_cert.png -i $C/refs/hhwinbg.png \
  -i $C/refs/s04_night_garden.png \
  > $C/raw/kore_cert_codex_run.log 2>&1
echo "exit $?" >> $C/raw/kore_cert_codex_run.log

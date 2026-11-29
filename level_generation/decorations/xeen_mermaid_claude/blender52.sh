#!/usr/bin/env bash
# Blender 5.2 (the snap's kept revision): MPFB2 is installed as an extension for 5.2 only (~/.config/blender/5.2).
# One Blender at a time with lane S's other jobs (xeen_tiers_claude/bin/.blender.lock).
exec flock /home/pjasicek/github/OpenYAMM/level_generation/creatures/xeen_tiers_claude/bin/.blender.lock \
    /snap/blender/7803/blender "$@"

#!/usr/bin/env bash
# Copies into the study folder what the viewer shows beside its own captures: the installed sounds (Thunder Bolt's
# two, Frenzy's and Whirlwind's supplied files), the Runes page art, the hammer model's renders and the supplied
# sounds' spectra.
set -euo pipefail
ROOT=/home/pjasicek/github/OpenYAMM
STUDY=$ROOT/level_generation/ui/jarl_thunder_bolt_20261211
AUDIO=$ROOT/assets_dev/engine/audio/advanced_classes
mkdir -p "$STUDY/audio" "$STUDY/previews"
cp "$AUDIO/runes_thunder_bolt_launch.wav" "$AUDIO/runes_thunder_bolt_impact.wav" "$AUDIO/fury_frenzy_cast.wav" \
    "$AUDIO/fury_whirlwind_spin.wav" "$STUDY/audio/"
# Six passes of the installed Whirlwind loop back to back: the seam as the game plays it.
ffmpeg -v error -y -stream_loop 5 -i "$AUDIO/fury_whirlwind_spin.wav" -c copy "$STUDY/audio/whirlwind_loop_x6.wav"
cp "$ROOT/level_generation/ui/fury_runes_pages_20261211/previews/runes_thunder_bolt_page.png" \
    "$STUDY/previews/art_runes_page.png"
for name in side three_quarter top head_on; do
    cp "$ROOT/level_generation/props/projectiles_claude/review/hammer/$name.png" "$STUDY/previews/hammer_$name.png"
done
cp "$ROOT/level_generation/sounds/advanced_classes_20261211/review/supplied_spectra.png" \
    "$STUDY/previews/sound_supplied_spectra.png"
ls -R "$STUDY/audio" "$STUDY/previews"

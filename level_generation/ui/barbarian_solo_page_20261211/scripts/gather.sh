#!/usr/bin/env bash
# Copies into the study folder what the viewer shows beside its own captures: the two installed sounds, the page art,
# effect and spin clip previews, and the view-model work's first-person spin captures.
set -euo pipefail
ROOT=/home/pjasicek/github/OpenYAMM
STUDY=$ROOT/level_generation/ui/barbarian_solo_page_20261211
mkdir -p "$STUDY/audio" "$STUDY/previews" "$STUDY/captures/first_person"
cp "$ROOT/assets_dev/engine/audio/advanced_classes/fury_terrify_cast.wav" \
    "$ROOT/assets_dev/engine/audio/advanced_classes/fury_whirlwind_spin.wav" "$STUDY/audio/"
cp "$ROOT/level_generation/ui/fury_runes_pages_20261211/previews/fury_solo_page.png" "$STUDY/previews/art_fury_solo_page.png"
for name in terrify_behind terrify_top_scale1 whirlwind_behind whirlwind_eye whirlwind_top; do
    cp "$ROOT/level_generation/ui/advanced_classes_effects_20261211/previews/$name.png" "$STUDY/previews/fx_$name.png"
done
for name in dual twohand twohandaxe; do
    cp "$ROOT/level_generation/props/items_claude/whirlwind_20261211/preview/final/$name.png" "$STUDY/previews/spin_$name.png"
done
for resolution in 1920x1080 1440x1080; do
    source_dir=$ROOT/level_generation/props/items_claude/whirlwind_20261211/captures/$resolution
    if [ -d "$source_dir" ]; then
        mkdir -p "$STUDY/captures/first_person/$resolution"
        cp "$source_dir"/*.png "$STUDY/captures/first_person/$resolution/"
        # A live cast on the fixed 60 fps step (stills every 1/20 s, the press at f008): the first spin and the
        # start of the second.
        for set in dual twohand; do
            for frame in f007 f008 f010 f011 f012 f013 f015 f017 f019 f021; do
                if [ -f "$source_dir/video_$set/$frame.png" ]; then
                    cp "$source_dir/video_$set/$frame.png" "$STUDY/captures/first_person/$resolution/live_${set}_$frame.png"
                fi
            done
        done
    fi
done
ls -R "$STUDY/audio" "$STUDY/previews" "$STUDY/captures/first_person"
